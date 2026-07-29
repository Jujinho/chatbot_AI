import json
import os


def save_token_to_file(token):
    """Save token to a local file for persistence"""
    try:
        # Load existing data or create new
        token_data = {}
        if os.path.exists("auth_token.json"):
            with open("auth_token.json", "r") as f:
                token_data = json.load(f)

        # Update token
        token_data["token"] = token

        with open("auth_token.json", "w") as f:
            json.dump(token_data, f)
        return "Token saved successfully!"
    except Exception as e:
        return f"Error saving token: {str(e)}"


def get_stored_token():
    """Get stored authentication token from local file"""
    try:
        if os.path.exists("auth_token.json"):
            with open("auth_token.json", "r") as f:
                token_data = json.load(f)
                return token_data.get("token", "")
        return None
    except Exception:
        return None


def save_active_session_id(session_id):
    """Save active session ID to the same auth_token.json file"""
    try:
        # Load existing data or create new
        token_data = {}
        if os.path.exists("auth_token.json"):
            with open("auth_token.json", "r") as f:
                token_data = json.load(f)

        # Update active session ID
        token_data["active_session_id"] = session_id

        with open("auth_token.json", "w") as f:
            json.dump(token_data, f)
        return "Active session ID saved successfully!"
    except Exception as e:
        return f"Error saving active session ID: {str(e)}"


def get_active_session_id():
    """Get stored active session ID from local file"""
    try:
        if os.path.exists("auth_token.json"):
            with open("auth_token.json", "r") as f:
                token_data = json.load(f)
                return token_data.get("active_session_id", "")
        return None
    except Exception:
        return None


def clear_token():
    """Clear the stored token and session data"""
    try:
        if os.path.exists("auth_token.json"):
            os.remove("auth_token.json")
        return "Token and session data cleared successfully!"
    except Exception as e:
        return f"Error clearing token: {str(e)}"
