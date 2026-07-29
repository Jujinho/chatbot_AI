import uuid

import pytest

from app.core.constants import UserRole
from app.errors.exceptions import ConflictError, UnauthorizedError, ValidationError
from app.models.user import User
from app.payload.request.user import UserCreate
from app.payload.response.shared import Message
from app.payload.response.user import UserPublic
from app.security.schemas import Token


class TestAuthAPI:
    @pytest.fixture(autouse=True)
    def cleanup_test_data(self):
        """Clean up test data after each test method"""
        yield
        # Reset any global state or clear caches if needed
        # This runs after each test method in this class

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
            name="Test User",
            hashed_password="hashed_password_123",
            is_active=True,
            role=UserRole.STUDENT,
            chat_history_consent=True,
        )

    @pytest.fixture
    def sample_user_public(self, sample_user):
        return UserPublic.model_validate(sample_user)

    @pytest.fixture
    def sample_user_create(self):
        return UserCreate(
            email="test@rmit.edu.vn",
            name="Test User",
            password="password123",
            role=UserRole.STUDENT,
        )

    def test_register_success(
        self,
        client_with_mocks,
        mock_auth_service,
        sample_user_public,
        sample_user_create,
    ):
        """Test successful user registration"""
        mock_auth_service.register.return_value = sample_user_public

        response = client_with_mocks.post(
            "/api/v1/auth/register",
            data={
                "email": sample_user_create.email,
                "name": sample_user_create.name,
                "password": sample_user_create.password,
                "role": sample_user_create.role.value,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == sample_user_create.email
        assert data["name"] == sample_user_create.name
        assert data["role"] == sample_user_create.role.value
        mock_auth_service.register.assert_called_once()

    def test_register_invalid_email(
        self, client_with_mocks, mock_auth_service, sample_user_create
    ):
        """Test registration with invalid email"""
        mock_auth_service.register.side_effect = ValidationError(
            "Invalid email. Please use your RMIT email"
        )

        response = client_with_mocks.post(
            "/api/v1/auth/register",
            data={
                "email": "invalid@gmail.com",
                "name": sample_user_create.name,
                "password": sample_user_create.password,
                "role": sample_user_create.role.value,
            },
        )

        assert response.status_code == 422
        data = response.json()
        assert "Invalid email. Please use your RMIT email" in str(data)
        mock_auth_service.register.assert_called_once()

    def test_register_email_exists(
        self, client_with_mocks, mock_auth_service, sample_user_create
    ):
        """Test registration with existing email"""
        mock_auth_service.register.side_effect = ConflictError(
            "User already exists", target="user.email"
        )

        response = client_with_mocks.post(
            "/api/v1/auth/register",
            data={
                "email": sample_user_create.email,
                "name": sample_user_create.name,
                "password": sample_user_create.password,
                "role": sample_user_create.role.value,
            },
        )

        assert response.status_code == 409
        data = response.json()
        assert "User already exists" in str(data)
        mock_auth_service.register.assert_called_once()

    def test_login_success(self, client_with_mocks, mock_auth_service, sample_user):
        """Test successful login"""
        mock_message = Message(message="Login successful")
        mock_auth_service.login.return_value = mock_message

        response = client_with_mocks.post(
            "/api/v1/auth/login",
            data={
                "username": sample_user.email,
                "password": "password123",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Login successful"
        mock_auth_service.login.assert_called_once()

    def test_login_invalid_credentials(self, client_with_mocks, mock_auth_service):
        """Test login with invalid credentials"""
        mock_auth_service.login.side_effect = UnauthorizedError("Invalid credentials")

        response = client_with_mocks.post(
            "/api/v1/auth/login",
            data={
                "username": "test@rmit.edu.vn",
                "password": "wrong_password",
            },
        )

        assert response.status_code == 401
        data = response.json()
        assert "Invalid credentials" in str(data)
        mock_auth_service.login.assert_called_once()

    def test_login_for_access_token_success(
        self, client_with_mocks, mock_auth_service, sample_user
    ):
        """Test successful token generation"""
        mock_token = Token(access_token="test_token", token_type="bearer")
        mock_auth_service.login_for_access_token.return_value = mock_token

        response = client_with_mocks.post(
            "/api/v1/auth/token",
            data={
                "username": sample_user.email,
                "password": "password123",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["access_token"] == "test_token"
        assert data["token_type"] == "bearer"
        mock_auth_service.login_for_access_token.assert_called_once()

    def test_login_for_access_token_invalid_credentials(
        self, client_with_mocks, mock_auth_service
    ):
        """Test token generation with invalid credentials"""
        mock_auth_service.login_for_access_token.side_effect = UnauthorizedError(
            "Invalid credentials"
        )

        response = client_with_mocks.post(
            "/api/v1/auth/token",
            data={
                "username": "test@rmit.edu.vn",
                "password": "wrong_password",
            },
        )

        assert response.status_code == 401
        data = response.json()
        assert "Invalid credentials" in str(data)
        mock_auth_service.login_for_access_token.assert_called_once()

    def test_logout_success(self, client_with_mocks, mock_auth_service):
        """Test successful logout"""
        mock_auth_service.logout.return_value = Message(
            message="Successfully logged out"
        )

        response = client_with_mocks.post("/api/v1/auth/logout")

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Successfully logged out"
        mock_auth_service.logout.assert_called_once()

    def test_logout_with_cookie(self, client_with_mocks, mock_auth_service):
        """Test logout with cookie"""
        mock_auth_service.logout.return_value = Message(
            message="Successfully logged out"
        )

        response = client_with_mocks.post(
            "/api/v1/auth/logout", cookies={"access_token": "test_token"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Successfully logged out"
        mock_auth_service.logout.assert_called_once()

    def test_register_invalid_role(self, client_with_mocks, mock_auth_service):
        """Test registration with invalid role"""
        mock_auth_service.register.side_effect = ValidationError(
            "Only students can register"
        )

        response = client_with_mocks.post(
            "/api/v1/auth/register",
            data={
                "email": "test@rmit.edu.vn",
                "name": "Test User",
                "password": "password123",
                "role": "ADMIN",  # Invalid role
            },
        )

        assert response.status_code == 422
        data = response.json()
        assert "Only students can register" in str(data)
        mock_auth_service.register.assert_called_once()

    def test_login_inactive_user(self, client_with_mocks, mock_auth_service):
        """Test login with inactive user"""
        mock_auth_service.login.side_effect = UnauthorizedError("Invalid credentials")

        response = client_with_mocks.post(
            "/api/v1/auth/login",
            data={
                "username": "inactive@rmit.edu.vn",
                "password": "password123",
            },
        )

        assert response.status_code == 401
        data = response.json()
        assert "Invalid credentials" in str(data)
        mock_auth_service.login.assert_called_once()

    def test_login_empty_username(self, client_with_mocks, mock_auth_service):
        """Test login with empty username"""
        mock_auth_service.login.side_effect = UnauthorizedError("Invalid credentials")

        response = client_with_mocks.post(
            "/api/v1/auth/login",
            data={
                "username": "",
                "password": "password123",
            },
        )

        assert response.status_code == 401
        data = response.json()
        assert "Invalid credentials" in str(data)
        mock_auth_service.login.assert_called_once()

    def test_login_empty_password(self, client_with_mocks, mock_auth_service):
        """Test login with empty password"""
        mock_auth_service.login.side_effect = UnauthorizedError("Invalid credentials")

        response = client_with_mocks.post(
            "/api/v1/auth/login",
            data={
                "username": "test@rmit.edu.vn",
                "password": "",
            },
        )

        assert response.status_code == 401
        data = response.json()
        assert "Invalid credentials" in str(data)
        mock_auth_service.login.assert_called_once()
