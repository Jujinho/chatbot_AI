import uuid
from unittest.mock import Mock

import pytest

from app.models.pagination import Pageable
from app.models.user import User
from app.payload.request.user import UserCreate
from app.repositories.user_repo import UserRepo
from app.security.password import get_password_hash


@pytest.fixture
def user_repo(mock_session):
    return UserRepo(mock_session)


@pytest.fixture(autouse=True)
def cleanup_test_data(mock_session):
    """Clean up test data after each test method"""
    yield
    # Reset mock session state
    mock_session.reset_mock()
    # Clear any cached data if needed


def setup_method():
    """Setup method called before each test method"""
    # Initialize any test-specific state here
    pass


def teardown_method():
    """Teardown method called after each test method"""
    # Clean up any test-specific state here
    pass


@pytest.fixture
def sample_user_data():
    """Sample user data for testing"""
    return {
        "id": uuid.uuid4(),
        "email": "test@example.com",
        "name": "Test User",
        "hashed_password": "hashed_password_123",
        "is_active": True,
        "role": "STUDENT",
        "chat_history_consent": False,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z",
    }


@pytest.fixture
def sample_user_create():
    """Sample UserCreate data for testing"""
    return UserCreate(
        email="test@example.com",
        password="password123",
        name="Test User",
        role="STUDENT",
        chat_history_consent=False,
    )


@pytest.fixture
def sample_user():
    """Sample user for testing"""
    return User(
        id=uuid.uuid4(),
        email="test@example.com",
        name="Test User",
        hashed_password="hashed_password_123",
        is_active=True,
        role="STUDENT",
        chat_history_consent=False,
    )


def test_fixture_user_repo(user_repo, mock_session):
    assert user_repo is not None
    assert isinstance(user_repo, UserRepo)
    assert user_repo.session is not None
    assert user_repo.session == mock_session


class TestUserRepository:
    """Test cases for user repository."""

    def test_init(self, mock_session):
        repo = UserRepo(mock_session)
        assert repo.session == mock_session

    def test_save_user_success(
        self, user_repo, mock_session, sample_user_create: UserCreate
    ):
        """Test that the save method returns the correct user."""
        # Arrange
        user = User.model_validate(
            sample_user_create,
            update={"hashed_password": get_password_hash(sample_user_create.password)},
        )

        # Configure the mock session methods
        mock_session.add.return_value = None
        mock_session.commit.return_value = None
        mock_session.refresh.return_value = None

        # Act
        result = user_repo.save(user)

        # Assert
        mock_session.add.assert_called_once_with(user)
        mock_session.commit.assert_called_once()
        mock_session.refresh.assert_called_once_with(user)
        assert result is not None
        assert result.id is not None
        assert result.email == user.email
        assert result.name == user.name
        assert result.is_active == user.is_active

    def test_save_user_failure(
        self, user_repo, mock_session, sample_user_create: UserCreate
    ):
        """Test user save failure."""
        # Arrange
        user = User.model_validate(
            sample_user_create,
            update={"hashed_password": get_password_hash(sample_user_create.password)},
        )
        mock_session.add.side_effect = ValueError("Mock error")

        # Act
        with pytest.raises(ValueError):
            user_repo.save(user)

        # Assert
        mock_session.add.assert_called_once_with(user)
        mock_session.commit.assert_not_called()
        mock_session.refresh.assert_not_called()

    def test_find_by_email_success(self, user_repo, mock_session, sample_user):
        """Test finding user by email successfully."""
        # Arrange
        mock_session.exec.return_value.first.return_value = sample_user

        # Act
        result = user_repo.find_by_email(sample_user.email)

        # Assert
        assert result == sample_user
        mock_session.exec.assert_called_once()

    def test_find_by_email_not_found(self, user_repo, mock_session):
        """Test finding user by email when user doesn't exist."""
        # Arrange
        mock_session.exec.return_value.first.return_value = None
        email = "nonexistent@test.com"

        # Act
        result = user_repo.find_by_email(email)

        # Assert
        assert result is None
        mock_session.exec.assert_called_once()

    def test_find_by_id_success(self, user_repo, mock_session, sample_user):
        """Test finding user by ID successfully."""
        # Arrange
        mock_session.get.return_value = sample_user

        # Act
        result = user_repo.find_by_id(sample_user.id)

        # Assert
        assert result == sample_user
        mock_session.get.assert_called_once_with(User, sample_user.id)

    def test_find_by_id_not_found(self, user_repo, mock_session):
        """Test finding user by ID when user doesn't exist."""
        # Arrange
        mock_session.get.return_value = None
        user_id = uuid.uuid4()

        # Act
        result = user_repo.find_by_id(user_id)

        # Assert
        assert result is None
        mock_session.get.assert_called_once_with(User, user_id)

    def test_find_all_users_success(self, user_repo, mock_session, sample_users):
        """Test finding all users successfully."""
        # Arrange
        pageable = Pageable(page=0, size=10, order_by="id", order_direction="asc")

        # Mock the count query
        mock_count_result = Mock()
        mock_count_result.first.return_value = len(sample_users)

        # Mock the content query
        mock_content_result = Mock()
        mock_content_result.all.return_value = sample_users

        # Configure mock to return different results for count vs content
        def mock_exec(query):
            if "count" in str(query):
                return mock_count_result
            else:
                return mock_content_result

        mock_session.exec.side_effect = mock_exec

        # Act
        result = user_repo.find_all(pageable)

        # Assert
        assert len(result.content) == len(sample_users)
        assert result.content == sample_users
        assert result.page_number == pageable.page
        assert result.page_size == pageable.size
        assert result.total_pages == 1
        assert result.total_elements == len(sample_users)
        assert result.is_last is True
        assert mock_session.exec.call_count == 2  # Once for count, once for content

    def test_find_all_users_empty(self, user_repo, mock_session):
        """Test finding all users when no users exist."""
        # Arrange
        pageable = Pageable(page=0, size=10, order_by="id", order_direction="asc")

        # Mock the count query
        mock_count_result = Mock()
        mock_count_result.first.return_value = 0

        # Mock the content query
        mock_content_result = Mock()
        mock_content_result.all.return_value = []

        # Configure mock to return different results for count vs content
        def mock_exec(query):
            if "count" in str(query):
                return mock_count_result
            else:
                return mock_content_result

        mock_session.exec.side_effect = mock_exec

        # Act
        result = user_repo.find_all(pageable)

        # Assert
        assert len(result.content) == 0
        assert result.page_number == 0
        assert result.page_size == 10
        assert result.total_pages == 0
        assert result.total_elements == 0
        assert result.is_last is True
        assert mock_session.exec.call_count == 2  # Once for count, once for content

    def test_delete_user_success(self, user_repo, mock_session, sample_user):
        """Test deleting user successfully."""
        # Arrange
        mock_session.get.return_value = sample_user
        mock_session.delete.return_value = None
        mock_session.commit.return_value = None

        # Act
        user_repo.delete_by_id(sample_user.id)

        # Assert
        mock_session.get.assert_called_once_with(User, sample_user.id)
        mock_session.delete.assert_called_once_with(sample_user)
        mock_session.commit.assert_called_once()

    def test_find_active_user_by_id_success(self, user_repo, mock_session, sample_user):
        """Test finding active user by ID successfully."""
        # Arrange
        sample_user.is_active = True
        mock_session.get.return_value = sample_user

        # Act
        result = user_repo.find_active_user_by_id(sample_user.id)

        # Assert
        assert result == sample_user
        mock_session.get.assert_called_once_with(User, sample_user.id)

    def test_find_active_user_by_id_inactive(
        self, user_repo, mock_session, sample_user
    ):
        """Test finding active user by ID when user is inactive."""
        # Arrange
        sample_user.is_active = False
        mock_session.get.return_value = sample_user

        # Act
        result = user_repo.find_active_user_by_id(sample_user.id)

        # Assert
        assert result is None
        mock_session.get.assert_called_once_with(User, sample_user.id)

    def test_find_active_user_by_email_success(
        self, user_repo, mock_session, sample_user
    ):
        """Test finding active user by email successfully."""
        # Arrange
        sample_user.is_active = True
        mock_session.exec.return_value.first.return_value = sample_user

        # Act
        result = user_repo.find_active_user_by_email(sample_user.email)

        # Assert
        assert result == sample_user
        mock_session.exec.assert_called_once()

    def test_find_active_user_by_email_inactive(
        self, user_repo, mock_session, sample_user
    ):
        """Test finding active user by email when user is inactive."""
        # Arrange
        sample_user.is_active = False
        mock_session.exec.return_value.first.return_value = sample_user

        # Act
        result = user_repo.find_active_user_by_email(sample_user.email)

        # Assert
        assert result is None
        mock_session.exec.assert_called_once()

    def test_find_all_active_users_success(self, user_repo, mock_session, sample_users):
        """Test finding all active users successfully."""
        # Arrange
        pageable = Pageable(page=0, size=10, order_by="id", order_direction="asc")

        # Mock the count query
        mock_count_result = Mock()
        mock_count_result.first.return_value = len(sample_users)

        # Mock the content query
        mock_content_result = Mock()
        mock_content_result.all.return_value = sample_users

        # Configure mock to return different results for count vs content
        def mock_exec(query):
            if "count" in str(query):
                return mock_count_result
            else:
                return mock_content_result

        mock_session.exec.side_effect = mock_exec

        # Act
        result = user_repo.find_all_active_users(pageable)

        # Assert
        assert len(result.content) == len(sample_users)
        assert result.content == sample_users
        assert result.page_number == pageable.page
        assert result.page_size == pageable.size
        assert result.total_pages == 1
        assert result.total_elements == len(sample_users)
        assert result.is_last is True
        assert mock_session.exec.call_count == 2  # Once for count, once for content
