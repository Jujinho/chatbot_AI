import uuid
from unittest.mock import MagicMock

import pytest
from sqlmodel import Session, SQLModel, create_engine

from app.models.user import User


@pytest.fixture(scope="session")
def engine():
    """
    Create a new PostgreSQL database engine for the test.
    """
    from urllib.parse import urlparse

    import psycopg

    from app.core.config import settings

    # Parse the main database URL
    main_url = str(settings.SQLALCHEMY_DATABASE_URI)
    parsed = urlparse(main_url)

    # Create test database URL
    test_db_url = main_url.replace(parsed.path, "/test_chatbot_db")

    # Create base URL for database creation (connect to postgres database)
    base_url = main_url.replace(parsed.path, "/postgres")

    try:
        # Connect to postgres database to create test database
        with psycopg.connect(base_url) as conn:
            conn.autocommit = True
            with conn.cursor() as cur:
                # Check if test database exists
                cur.execute(
                    "SELECT 1 FROM pg_database WHERE datname = 'test_chatbot_db'"
                )
                if not cur.fetchone():
                    # Create test database
                    cur.execute("CREATE DATABASE test_chatbot_db")
                    print("Created test database: test_chatbot_db")
                else:
                    print("Test database already exists: test_chatbot_db")
    except Exception as e:
        print(f"Warning: Could not create test database: {e}")
        # Fallback to main database for testing
        test_db_url = main_url

    engine = create_engine(test_db_url, echo=True)
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture
def session(engine):
    """
    Create a new database session for the test with automatic cleanup.
    """
    # Start a transaction
    connection = engine.connect()
    transaction = connection.begin()

    # Create session bound to the transaction
    session = Session(bind=connection)

    try:
        yield session
    finally:
        # Rollback the transaction to clean up all data
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def mock_session():
    return MagicMock(spec=Session)


@pytest.fixture
def mock_auth_service():
    """Mock auth service for testing"""
    return MagicMock()


@pytest.fixture
def mock_user_service():
    """Mock user service for testing"""
    return MagicMock()


@pytest.fixture
def mock_chat_service():
    """Mock chat service for testing"""
    return MagicMock()


@pytest.fixture
def mock_document_service():
    """Mock document service for testing"""
    from unittest.mock import AsyncMock, MagicMock

    mock_service = MagicMock()
    # Make async methods return coroutines
    mock_service.delete = AsyncMock()
    mock_service.upload = AsyncMock()
    mock_service.ingest = AsyncMock()
    mock_service.remove_index = AsyncMock()

    return mock_service


@pytest.fixture
def mock_user_repo():
    """Mock user repository for testing"""
    return MagicMock()


@pytest.fixture
def mock_profile_repo():
    """Mock profile repository for testing"""
    return MagicMock()


@pytest.fixture
def mock_conversation_repo():
    """Mock conversation repository for testing"""
    return MagicMock()


@pytest.fixture
def mock_document_repo():
    """Mock document repository for testing"""
    return MagicMock()


@pytest.fixture
def test_app():
    """Create FastAPI app for testing with dependency overrides"""
    from fastapi import FastAPI

    from app.api.main import api_router
    from app.errors.handlers import register_exception_handlers

    app = FastAPI()
    app.include_router(api_router, prefix="/api/v1")

    # Register error handlers for proper exception handling
    register_exception_handlers(app)

    return app


@pytest.fixture
def test_client(test_app):
    """Create test client with dependency overrides"""
    from fastapi.testclient import TestClient

    return TestClient(test_app)


@pytest.fixture
def client_with_mocks(
    test_client,
    mock_auth_service,
    mock_user_service,
    mock_chat_service,
    mock_document_service,
):
    """Test client with all service mocks configured"""
    from app.api.deps import (
        get_auth_service,
        get_chat_service,
        get_document_service,
        get_user_service,
    )

    # Set up dependency overrides
    test_client.app.dependency_overrides[get_auth_service] = lambda: mock_auth_service
    test_client.app.dependency_overrides[get_user_service] = lambda: mock_user_service
    test_client.app.dependency_overrides[get_chat_service] = lambda: mock_chat_service
    test_client.app.dependency_overrides[get_document_service] = (
        lambda: mock_document_service
    )

    yield test_client

    # Clean up overrides after test
    test_client.app.dependency_overrides.clear()


@pytest.fixture
def mock_admin_user():
    """Mock admin user for testing"""
    from app.core.constants import UserRole
    from app.payload.response.user import UserPublic

    return UserPublic(
        id=uuid.uuid4(),
        email="admin@rmit.edu.vn",
        name="Admin User",
        role=UserRole.ADMIN,
        is_active=True,
        chat_history_consent=True,
    )


@pytest.fixture
def client_with_admin_mocks(
    test_client,
    mock_auth_service,
    mock_user_service,
    mock_chat_service,
    mock_document_service,
    mock_admin_user,
):
    """Test client with all service mocks and admin authentication configured"""
    from app.api.deps import (
        get_auth_service,
        get_chat_service,
        get_current_admin,
        get_document_service,
        get_user_service,
    )

    # Set up dependency overrides
    test_client.app.dependency_overrides[get_auth_service] = lambda: mock_auth_service
    test_client.app.dependency_overrides[get_user_service] = lambda: mock_user_service
    test_client.app.dependency_overrides[get_chat_service] = lambda: mock_chat_service
    test_client.app.dependency_overrides[get_document_service] = (
        lambda: mock_document_service
    )
    test_client.app.dependency_overrides[get_current_admin] = lambda: mock_admin_user

    yield test_client

    # Clean up overrides after test
    test_client.app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def cleanup_after_test():
    """
    Global cleanup fixture that runs after each test.
    This ensures any global state is reset between tests.
    """
    yield
    # Add any global cleanup logic here if needed
    # For now, this is a placeholder for future cleanup needs


@pytest.fixture
def clean_database(session):
    """
    Fixture that ensures a clean database state for each test.
    """
    # Clear all tables
    for table in reversed(SQLModel.metadata.sorted_tables):
        session.exec(f"DELETE FROM {table.name}")
    session.commit()
    yield
    # Additional cleanup if needed


@pytest.fixture
def reset_mocks():
    """
    Fixture to reset all mocks between tests.
    """
    yield
    # Reset any global mocks if needed


@pytest.fixture
def sample_user():
    """
    Create a sample user for testing.
    """
    from app.core.constants import UserRole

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
def sample_users():
    """
    Create multiple sample users for pagination testing.
    """
    from app.core.constants import UserRole

    return [
        User(
            id=uuid.uuid4(),
            email="user1@rmit.edu.vn",
            name="User One",
            hashed_password="hashed_password_123",
            is_active=True,
            role=UserRole.STUDENT,
            chat_history_consent=True,
        ),
        User(
            id=uuid.uuid4(),
            email="user2@rmit.edu.vn",
            name="User Two",
            hashed_password="hashed_password_123",
            is_active=True,
            role=UserRole.STUDENT,
            chat_history_consent=True,
        ),
        User(
            id=uuid.uuid4(),
            email="user3@rmit.edu.vn",
            name="User Three",
            hashed_password="hashed_password_123",
            is_active=True,
            role=UserRole.STUDENT,
            chat_history_consent=True,
        ),
    ]
