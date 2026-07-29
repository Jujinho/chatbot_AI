from unittest.mock import Mock

import pytest


def test_basic_setup():
    """Basic test to verify pytest is working"""
    assert True


def test_mock_basic():
    """Test that mocking works correctly"""
    mock_obj = Mock()
    mock_obj.some_method.return_value = "test"

    result = mock_obj.some_method()
    assert result == "test"
    mock_obj.some_method.assert_called_once()


@pytest.fixture
def sample_user_data():
    """Sample user data for testing"""
    return {
        "email": "test@example.com",
        "full_name": "Test User",
        "is_active": True,
        "is_superuser": False,
    }


def test_user_data_fixture(sample_user_data):
    """Test that fixtures work correctly"""
    assert sample_user_data["email"] == "test@example.com"
    assert sample_user_data["full_name"] == "Test User"
    assert sample_user_data["is_active"] is True
    assert sample_user_data["is_superuser"] is False
