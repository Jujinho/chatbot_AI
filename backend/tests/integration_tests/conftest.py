"""
Integration test configuration and cleanup utilities.
"""

import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlmodel import Session, SQLModel

from app.core.config import settings


@pytest.fixture(scope="session")
def test_engine():
    """Create a test PostgreSQL database engine"""
    from urllib.parse import urlparse

    import psycopg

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
    except Exception as e:
        print(f"Warning: Could not create test database: {e}")
        # Fall back to using the main database for testing
        test_db_url = main_url

    engine = create_engine(test_db_url, echo=True)

    # Create all tables for testing
    SQLModel.metadata.create_all(engine)
    yield engine

    # Cleanup: drop all tables
    SQLModel.metadata.drop_all(engine)


@pytest.fixture
def test_session(test_engine):
    """Create a test database session with automatic cleanup"""
    # Start a transaction
    connection = test_engine.connect()
    transaction = connection.begin()

    # Create session bound to the transaction
    session = Session(bind=connection)

    try:
        yield session
    finally:
        # Rollback to clean up all data
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture(autouse=True)
def cleanup_integration_test_data():
    """Global cleanup for integration tests"""
    yield
    # Add any global cleanup logic here
    # This runs after each integration test


@contextmanager
def clean_test_environment():
    """Context manager for clean test environment"""
    # Setup
    original_env = os.environ.copy()
    os.environ["ENVIRONMENT"] = "test"
    os.environ["SECRET_KEY"] = "test-secret-key-for-integration-testing"

    try:
        yield
    finally:
        # Cleanup
        os.environ.clear()
        os.environ.update(original_env)


@pytest.fixture
def test_data_dir():
    """Provide a temporary directory for test data"""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


@pytest.fixture
def mock_external_services():
    """Mock external services for integration tests"""
    # This fixture can be used to mock external APIs, databases, etc.
    # that are not part of the core application being tested
    yield
    # Cleanup external service mocks


class IntegrationTestBase:
    """Base class for integration tests with common cleanup methods"""

    def setup_method(self):
        """Setup method called before each test"""
        pass

    def teardown_method(self):
        """Teardown method called after each test"""
        pass

    def cleanup_test_data(self, session: Session):
        """Clean up test data from database"""
        # Clear all tables in reverse order to handle foreign key constraints
        for table in reversed(SQLModel.metadata.sorted_tables):
            session.exec(f"DELETE FROM {table.name}")
        session.commit()

    def reset_test_state(self):
        """Reset any test state"""
        pass
