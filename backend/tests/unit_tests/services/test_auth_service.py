import uuid
from datetime import timedelta
from unittest.mock import MagicMock, patch

import pytest
from fastapi import Response

from app.core.constants import UserRole
from app.errors.exceptions import ConflictError, UnauthorizedError, ValidationError
from app.models.user import User
from app.payload.request.user import UserCreate
from app.payload.response.shared import Message
from app.payload.response.user import UserPublic
from app.security.schemas import Token, TokenPayload
from app.services.auth_service import AuthService


class TestAuthService:
    @pytest.fixture
    def mock_user_repo(self):
        return MagicMock()

    @pytest.fixture
    def mock_profile_repo(self):
        return MagicMock()

    @pytest.fixture
    def auth_service(self, mock_user_repo, mock_profile_repo):
        return AuthService(mock_user_repo, mock_profile_repo)

    @pytest.fixture(autouse=True)
    def cleanup_mocks(self):
        """Clean up mocks after each test method"""
        yield
        # Reset all mock call counts and side effects
        # This ensures mocks don't carry state between tests

    def setup_method(self):
        """Setup method called before each test method"""
        # Initialize any test-specific state here
        pass

    def teardown_method(self):
        """Teardown method called after each test method"""
        # Clean up any test-specific state here
        pass

    @pytest.fixture
    def sample_user(self):
        return User(
            id=uuid.uuid4(),
            email="test@rmit.edu.vn",
            full_name="Test User",
            hashed_password="hashed_password_123",
            is_active=True,
            is_superuser=False,
            role=UserRole.STUDENT,
            chat_history_consent=True,
        )

    @pytest.fixture
    def sample_user_create(self):
        return UserCreate(
            email="test@rmit.edu.vn",
            full_name="Test User",
            password="password123",
            role=UserRole.STUDENT,
        )

    def test_verify_email_valid_rmit_email(self, auth_service, mock_user_repo):
        """Test email verification with valid RMIT email"""
        mock_user_repo.find_by_email.return_value = None

        result = auth_service._verify_email("test@rmit.edu.vn")

        assert result == "test@rmit.edu.vn"
        mock_user_repo.find_by_email.assert_called_once_with("test@rmit.edu.vn")

    def test_verify_email_invalid_domain(self, auth_service):
        """Test email verification with invalid domain"""
        with pytest.raises(ValidationError) as exc_info:
            auth_service._verify_email("test@gmail.com")

        assert "Invalid email. Please use your RMIT email" in str(exc_info.value)
        assert exc_info.value.target == "user.email"

    def test_verify_email_already_exists(
        self, auth_service, mock_user_repo, sample_user
    ):
        """Test email verification when email already exists"""
        mock_user_repo.find_by_email.return_value = sample_user

        with pytest.raises(ConflictError) as exc_info:
            auth_service._verify_email("test@rmit.edu.vn")

        assert "User with this email already exists" in str(exc_info.value)
        assert exc_info.value.target == "user.email"

    def test_verify_role_valid_student(self, auth_service):
        """Test role verification with valid student role"""
        result = auth_service._verify_role(UserRole.STUDENT)
        assert result == UserRole.STUDENT

    def test_verify_role_invalid_role(self, auth_service):
        """Test role verification with invalid role"""
        with pytest.raises(ValidationError) as exc_info:
            auth_service._verify_role(UserRole.ADMIN)

        assert "Only students can register" in str(exc_info.value)
        assert exc_info.value.target == "user.role"

    @patch("app.services.auth_service.jwt_utils.decode_token")
    def test_get_current_user_success(self, mock_decode_token, auth_service):
        """Test getting current user with valid token"""
        user_id = uuid.uuid4()
        mock_payload = TokenPayload(
            sub=str(user_id),
            email="test@rmit.edu.vn",
            student_id="s1234567",
            role=UserRole.STUDENT,
            chat_history_consent=True,
        )
        mock_decode_token.return_value = mock_payload

        result = auth_service.get_current_user("valid_token")

        assert isinstance(result, UserPublic)
        assert result.id == user_id
        assert result.email == "test@rmit.edu.vn"
        mock_decode_token.assert_called_once_with("valid_token", "HS256")

    @patch("app.services.auth_service.pwd_utils.verify_password")
    def test_authenticate_user_success(
        self, mock_verify_password, auth_service, sample_user
    ):
        """Test successful user authentication"""
        mock_verify_password.return_value = True
        auth_service.user_repo.find_by_email.return_value = sample_user

        result = auth_service.authenticate_user("test@rmit.edu.vn", "password123")

        assert result == sample_user
        auth_service.user_repo.find_by_email.assert_called_once_with("test@rmit.edu.vn")
        mock_verify_password.assert_called_once_with(
            "password123", sample_user.hashed_password
        )

    def test_authenticate_user_not_found(self, auth_service):
        """Test authentication when user not found"""
        auth_service.user_repo.find_by_email.return_value = None

        with pytest.raises(UnauthorizedError) as exc_info:
            auth_service.authenticate_user("nonexistent@rmit.edu.vn", "password123")

        assert "Invalid credentials" in str(exc_info.value)

    @patch("app.services.auth_service.pwd_utils.verify_password")
    def test_authenticate_user_wrong_password(
        self, mock_verify_password, auth_service, sample_user
    ):
        """Test authentication with wrong password"""
        mock_verify_password.return_value = False
        auth_service.user_repo.find_by_email.return_value = sample_user

        with pytest.raises(UnauthorizedError) as exc_info:
            auth_service.authenticate_user("test@rmit.edu.vn", "wrong_password")

        assert "Invalid credentials" in str(exc_info.value)

    @patch("app.services.auth_service.pwd_utils.verify_password")
    def test_authenticate_user_inactive(
        self, mock_verify_password, auth_service, sample_user
    ):
        """Test authentication with inactive user"""
        mock_verify_password.return_value = True
        sample_user.is_active = False
        auth_service.user_repo.find_by_email.return_value = sample_user

        with pytest.raises(UnauthorizedError) as exc_info:
            auth_service.authenticate_user("test@rmit.edu.vn", "password123")

        assert "User is not active" in str(exc_info.value)

    @patch("app.services.auth_service.jwt_utils.create_token")
    @patch("app.services.auth_service.settings")
    def test_create_access_token_success(
        self, mock_settings, mock_create_token, auth_service, sample_user
    ):
        """Test successful access token creation"""
        mock_settings.ACCESS_TOKEN_EXPIRE_MINUTES = 60
        mock_create_token.return_value = "jwt_token_123"
        auth_service.profile_repo.find_by_email.return_value = None

        result = auth_service.create_access_token(sample_user)

        assert result == "jwt_token_123"
        mock_create_token.assert_called_once()

        # Verify the payload passed to create_token
        call_args = mock_create_token.call_args
        payload = call_args[0][0]
        expires_delta = call_args[0][1]

        assert isinstance(payload, TokenPayload)
        assert payload.sub == str(sample_user.id)
        assert payload.email == sample_user.email
        assert payload.role == sample_user.role
        assert payload.chat_history_consent == sample_user.chat_history_consent
        assert expires_delta == timedelta(minutes=60)

    @patch("app.services.auth_service.pwd_utils.get_password_hash")
    def test_login_success(self, mock_get_password_hash, auth_service, sample_user):
        """Test successful login"""
        mock_get_password_hash.return_value = "hashed_password"
        auth_service.authenticate_user = MagicMock(return_value=sample_user)
        auth_service.create_access_token = MagicMock(return_value="jwt_token")

        response = Response()
        result = auth_service.login(response, "test@rmit.edu.vn", "password123")

        assert isinstance(result, Message)
        assert result.message == "Login successful"
        auth_service.authenticate_user.assert_called_once_with(
            "test@rmit.edu.vn", "password123"
        )
        auth_service.create_access_token.assert_called_once_with(sample_user)

    def test_login_for_access_token_success(self, auth_service, sample_user):
        """Test successful login for access token"""
        auth_service.authenticate_user = MagicMock(return_value=sample_user)
        auth_service.create_access_token = MagicMock(return_value="jwt_token")

        result = auth_service.login_for_access_token("test@rmit.edu.vn", "password123")

        assert isinstance(result, Token)
        assert result.access_token == "jwt_token"
        assert result.token_type == "bearer"

    def test_logout_success(self, auth_service):
        """Test successful logout"""
        response = Response()
        result = auth_service.logout(response)

        assert isinstance(result, Message)
        assert result.message == "Logout successful"

    @patch("app.services.auth_service.pwd_utils.get_password_hash")
    def test_register_success(
        self, mock_get_password_hash, auth_service, sample_user_create, sample_user
    ):
        """Test successful user registration"""
        mock_get_password_hash.return_value = "hashed_password"
        auth_service._verify_email = MagicMock(return_value="test@rmit.edu.vn")
        auth_service._verify_role = MagicMock(return_value=UserRole.STUDENT)
        auth_service.user_repo.save.return_value = sample_user

        result = auth_service.register(sample_user_create)

        assert isinstance(result, UserPublic)
        auth_service._verify_email.assert_called_once_with("test@rmit.edu.vn")
        auth_service._verify_role.assert_called_once_with(UserRole.STUDENT)
        auth_service.user_repo.save.assert_called_once()

    def test_register_with_existing_user(self, auth_service, sample_user_create):
        """Test registration with existing user"""
        auth_service._verify_email = MagicMock(
            side_effect=ConflictError("User already exists")
        )

        with pytest.raises(ConflictError):
            auth_service.register(sample_user_create)

    def test_register_with_invalid_email(self, auth_service, sample_user_create):
        """Test registration with invalid email"""
        auth_service._verify_email = MagicMock(
            side_effect=ValidationError("Invalid email")
        )

        with pytest.raises(ValidationError):
            auth_service.register(sample_user_create)

    def test_register_with_invalid_role(self, auth_service, sample_user_create):
        """Test registration with invalid role"""
        auth_service._verify_email = MagicMock(return_value="test@rmit.edu.vn")
        auth_service._verify_role = MagicMock(
            side_effect=ValidationError("Invalid role")
        )

        with pytest.raises(ValidationError):
            auth_service.register(sample_user_create)
