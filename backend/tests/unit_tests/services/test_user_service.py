import uuid
from unittest.mock import MagicMock, patch

import pytest

from app.errors.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models.pagination import Page, Pageable
from app.models.user import User
from app.payload.request.user import UserCreate, UserUpdate
from app.payload.response.user import UserPublic
from app.services.user_service import UserService


class TestUserService:
    @pytest.fixture
    def mock_user_repo(self):
        return MagicMock()

    @pytest.fixture
    def user_service(self, mock_user_repo):
        return UserService(mock_user_repo)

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
            name="Test User",
            hashed_password="hashed_password_123",
            is_active=True,
            is_superuser=False,
        )

    @pytest.fixture
    def sample_user_create(self):
        return UserCreate(
            email="test@rmit.edu.vn",
            name="Test User",
            password="password123",
        )

    @pytest.fixture
    def sample_user_update(self):
        return UserUpdate(
            name="Updated User",
            is_active=False,
        )

    @pytest.fixture
    def sample_pageable(self):
        return Pageable(page_number=0, page_size=10)

    @pytest.fixture
    def sample_page(self, sample_user):
        return Page(
            content=[sample_user],
            total_pages=1,
            total_elements=1,
            page_number=0,
            page_size=10,
            is_last=True,
        )

    def test_to_public_with_valid_user(self, user_service, sample_user):
        """Test converting user to public format"""
        result = user_service._to_public(sample_user)

        assert isinstance(result, UserPublic)
        assert result.id == sample_user.id
        assert result.email == sample_user.email
        assert result.name == sample_user.name

    def test_to_public_with_none_user(self, user_service):
        """Test converting None user raises NotFoundError"""
        with pytest.raises(NotFoundError) as exc_info:
            user_service._to_public(None)

        assert "User not found" in str(exc_info.value)

    def test_to_public_page(self, user_service, sample_page):
        """Test converting page of users to public format"""
        result = user_service._to_public_page(sample_page)

        assert isinstance(result, Page)
        assert len(result.content) == 1
        assert isinstance(result.content[0], UserPublic)
        assert result.total_pages == sample_page.total_pages
        assert result.total_elements == sample_page.total_elements

    def test_get_all_users_success(
        self, user_service, mock_user_repo, sample_pageable, sample_page
    ):
        """Test getting all users successfully"""
        mock_user_repo.find_all.return_value = sample_page

        result = user_service.get_all_users(sample_pageable)

        assert isinstance(result, Page)
        assert len(result.content) == 1
        assert isinstance(result.content[0], UserPublic)
        mock_user_repo.find_all.assert_called_once_with(sample_pageable)

    def test_get_all_active_users_success(
        self, user_service, mock_user_repo, sample_pageable, sample_page
    ):
        """Test getting all active users successfully"""
        mock_user_repo.find_all_active_users.return_value = sample_page

        result = user_service.get_all_active_users(sample_pageable)

        assert isinstance(result, Page)
        assert len(result.content) == 1
        assert isinstance(result.content[0], UserPublic)
        mock_user_repo.find_all_active_users.assert_called_once_with(sample_pageable)

    def test_get_user_by_id_success(self, user_service, mock_user_repo, sample_user):
        """Test getting user by ID successfully"""
        mock_user_repo.find_by_id.return_value = sample_user

        result = user_service.get_user_by_id(sample_user.id)

        assert isinstance(result, UserPublic)
        assert result.id == sample_user.id
        assert result.email == sample_user.email
        mock_user_repo.find_by_id.assert_called_once_with(sample_user.id)

    def test_get_user_by_id_not_found(self, user_service, mock_user_repo):
        """Test getting user by ID when user not found"""
        user_id = uuid.uuid4()
        mock_user_repo.find_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            user_service.get_user_by_id(user_id)

        assert "User not found" in str(exc_info.value)
        mock_user_repo.find_by_id.assert_called_once_with(user_id)

    def test_get_user_by_email_success(self, user_service, mock_user_repo, sample_user):
        """Test getting user by email successfully"""
        mock_user_repo.find_by_email.return_value = sample_user

        result = user_service.get_user_by_email(sample_user.email)

        assert isinstance(result, UserPublic)
        assert result.id == sample_user.id
        assert result.email == sample_user.email
        mock_user_repo.find_by_email.assert_called_once_with(sample_user.email)

    def test_get_user_by_email_not_found(self, user_service, mock_user_repo):
        """Test getting user by email when user not found"""
        email = "nonexistent@rmit.edu.vn"
        mock_user_repo.find_by_email.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            user_service.get_user_by_email(email)

        assert "User not found" in str(exc_info.value)
        mock_user_repo.find_by_email.assert_called_once_with(email)

    @patch("app.services.user_service.password.get_password_hash")
    def test_create_user_success(
        self,
        mock_get_password_hash,
        user_service,
        mock_user_repo,
        sample_user_create,
        sample_user,
    ):
        """Test creating user successfully"""
        mock_get_password_hash.return_value = "hashed_password"
        mock_user_repo.find_by_email.return_value = None
        mock_user_repo.save.return_value = sample_user

        result = user_service.create_user(sample_user_create)

        assert isinstance(result, UserPublic)
        assert result.id == sample_user.id
        assert result.email == sample_user.email
        mock_user_repo.find_by_email.assert_called_once_with(sample_user_create.email)
        mock_user_repo.save.assert_called_once()
        mock_get_password_hash.assert_called_once_with(sample_user_create.password)

    def test_create_user_email_exists(
        self, user_service, mock_user_repo, sample_user_create, sample_user
    ):
        """Test creating user when email already exists"""
        mock_user_repo.find_by_email.return_value = sample_user

        with pytest.raises(ConflictError) as exc_info:
            user_service.create_user(sample_user_create)

        assert "User with this email already exists" in str(exc_info.value)
        mock_user_repo.find_by_email.assert_called_once_with(sample_user_create.email)

    @patch("app.services.user_service.password.verify_password")
    @patch("app.services.user_service.password.get_password_hash")
    def test_update_password_success(
        self,
        mock_get_password_hash,
        mock_verify_password,
        user_service,
        mock_user_repo,
        sample_user,
    ):
        """Test updating password successfully"""
        mock_verify_password.return_value = False  # Different password
        mock_get_password_hash.return_value = "new_hashed_password"
        mock_user_repo.find_by_id.return_value = sample_user
        mock_user_repo.save.return_value = sample_user

        user_service.update_password(sample_user.id, "new_password")

        mock_user_repo.find_by_id.assert_called_once_with(sample_user.id)
        mock_verify_password.assert_called_once_with(
            "new_password", "hashed_password_123"
        )
        mock_get_password_hash.assert_called_once_with("new_password")
        mock_user_repo.save.assert_called_once()

    def test_update_password_user_not_found(self, user_service, mock_user_repo):
        """Test updating password when user not found"""
        user_id = uuid.uuid4()
        mock_user_repo.find_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            user_service.update_password(user_id, "new_password")

        assert "User not found" in str(exc_info.value)
        mock_user_repo.find_by_id.assert_called_once_with(user_id)

    @patch("app.services.user_service.password.verify_password")
    def test_update_password_same_password(
        self, mock_verify_password, user_service, mock_user_repo, sample_user
    ):
        """Test updating password with same password"""
        mock_verify_password.return_value = True  # Same password
        mock_user_repo.find_by_id.return_value = sample_user

        with pytest.raises(BadRequestError) as exc_info:
            user_service.update_password(sample_user.id, "same_password")

        assert "New password is the same as the old password" in str(exc_info.value)
        mock_user_repo.find_by_id.assert_called_once_with(sample_user.id)
        mock_verify_password.assert_called_once_with(
            "same_password", sample_user.hashed_password
        )

    @patch("app.services.user_service.password.get_password_hash")
    def test_update_user_success(
        self,
        mock_get_password_hash,
        user_service,
        mock_user_repo,
        sample_user,
        sample_user_update,
    ):
        """Test updating user successfully"""
        mock_get_password_hash.return_value = "hashed_password"
        mock_user_repo.find_by_id.return_value = sample_user
        mock_user_repo.save.return_value = sample_user

        result = user_service.update_user(sample_user.id, sample_user_update)

        assert isinstance(result, UserPublic)
        assert result.id == sample_user.id
        mock_user_repo.find_by_id.assert_called_once_with(sample_user.id)
        mock_user_repo.save.assert_called_once()

    def test_update_user_not_found(
        self, user_service, mock_user_repo, sample_user_update
    ):
        """Test updating user when user not found"""
        user_id = uuid.uuid4()
        mock_user_repo.find_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            user_service.update_user(user_id, sample_user_update)

        assert "User not found" in str(exc_info.value)
        mock_user_repo.find_by_id.assert_called_once_with(user_id)

    @patch("app.services.user_service.password.get_password_hash")
    def test_update_user_with_password(
        self, mock_get_password_hash, user_service, mock_user_repo, sample_user
    ):
        """Test updating user with password"""
        mock_get_password_hash.return_value = "hashed_password"
        mock_user_repo.find_by_id.return_value = sample_user
        mock_user_repo.save.return_value = sample_user

        user_update = UserUpdate(password="new_password")
        result = user_service.update_user(sample_user.id, user_update)

        assert isinstance(result, UserPublic)
        mock_get_password_hash.assert_called_once_with("new_password")
        mock_user_repo.save.assert_called_once()

    def test_delete_user_success(self, user_service, mock_user_repo, sample_user):
        """Test deleting user successfully"""
        mock_user_repo.find_by_id.return_value = sample_user

        user_service.delete_user(sample_user.id)

        mock_user_repo.find_by_id.assert_called_once_with(sample_user.id)
        mock_user_repo.delete.assert_called_once_with(sample_user)

    def test_delete_user_not_found(self, user_service, mock_user_repo):
        """Test deleting user when user not found"""
        user_id = uuid.uuid4()
        mock_user_repo.find_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            user_service.delete_user(user_id)

        assert "User not found" in str(exc_info.value)
        mock_user_repo.find_by_id.assert_called_once_with(user_id)
