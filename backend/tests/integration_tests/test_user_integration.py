"""
Sample integration test demonstrating proper cleanup patterns.
"""

import uuid
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlmodel import select

from app.api.main import api_router
from app.core.constants import UserRole
from app.models.user import User
from tests.integration_tests.conftest import IntegrationTestBase


class TestUserIntegration(IntegrationTestBase):
    """Integration tests for user management with proper cleanup"""

    @pytest.fixture
    def app(self):
        """Create FastAPI app for integration testing"""
        from fastapi import FastAPI

        app = FastAPI()
        app.include_router(api_router, prefix="/api/v1")
        return app

    @pytest.fixture
    def client(self, app, test_session):
        """Create test client with database override"""
        from app.api.deps import get_db

        # Override the database dependency to use test session
        app.dependency_overrides[get_db] = lambda: test_session

        client = TestClient(app)
        yield client

        # Clean up overrides
        app.dependency_overrides.clear()

    def setup_method(self):
        """Setup method called before each test"""
        super().setup_method()
        # Initialize any test-specific state here

    def teardown_method(self):
        """Teardown method called after each test"""
        super().teardown_method()
        # Clean up any test-specific state here

    def test_user_registration_integration(self, client, test_session):
        """Test user registration with database integration"""
        # This test demonstrates proper cleanup using the test_session fixture
        # which automatically rolls back all database changes

        user_data = {
            "email": "integration@rmit.edu.vn",
            "name": "Integration Test User",
            "password": "password123",
            "role": UserRole.STUDENT.value,
        }

        response = client.post("/api/v1/auth/register", data=user_data)

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == user_data["email"]
        assert data["name"] == user_data["name"]

        # Verify user was created in database
        user = test_session.exec(
            select(User).where(User.email == user_data["email"])
        ).first()
        assert user is not None
        assert user.email == user_data["email"]

        # Database cleanup happens automatically via test_session fixture

    def test_user_login_integration(self, client, test_session):
        """Test user login with database integration"""
        # Create a user first
        user = User(
            id=uuid.uuid4(),
            email="login@rmit.edu.vn",
            name="Login Test User",
            hashed_password="$2b$12$test_hash",  # Mock hash
            is_active=True,
            role=UserRole.STUDENT,
            chat_history_consent=True,
        )
        test_session.add(user)
        test_session.commit()

        # Test login
        login_data = {
            "username": "login@rmit.edu.vn",
            "password": "password123",
        }

        with patch("app.services.auth_service.AuthService.login") as mock_login:
            mock_login.return_value = {"message": "Login successful"}

            response = client.post("/api/v1/auth/login", data=login_data)

            assert response.status_code == 200
            data = response.json()
            assert data["message"] == "Login successful"

        # Database cleanup happens automatically via test_session fixture

    def test_multiple_users_isolation(self, client, test_session):
        """Test that multiple users don't interfere with each other"""
        # Create multiple users
        users_data = [
            {
                "email": f"user{i}@rmit.edu.vn",
                "name": f"User {i}",
                "password": "password123",
                "role": UserRole.STUDENT.value,
            }
            for i in range(3)
        ]

        created_users = []
        for user_data in users_data:
            response = client.post("/api/v1/auth/register", data=user_data)
            assert response.status_code == 200
            created_users.append(response.json())

        # Verify all users exist independently
        for user_data in users_data:
            user = test_session.exec(
                select(User).where(User.email == user_data["email"])
            ).first()
            assert user is not None
            assert user.email == user_data["email"]

        # Database cleanup happens automatically via test_session fixture
