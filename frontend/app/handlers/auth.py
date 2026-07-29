from app.handlers.api import get_api_client


def login(email, password):
    try:
        client = get_api_client()
        form_data = {
            "username": email,
            "password": password,
        }
        response = client.post("/auth/token", data=form_data)
        res_json = response.json()
        # Return True if login successful (status code 200 or 201)
        if response.status_code in [200, 201]:
            return {"success": True, "message": res_json}
        else:
            error_message = res_json.get("error").get("message")
            return {"success": False, "message": error_message}
    except Exception as e:
        print(f"Login error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}


def register(email, password):
    try:
        client = get_api_client()
        data = {
            "email": email,
            "password": password,
        }
        response = client.post("/auth/register", data=data)
        print(f"Register response: {response.json()}")
        res_json = response.json()

        # Return success message or error
        if response.status_code in [200, 201]:
            return {
                "success": True,
                "message": res_json.get("message", "Registration successful"),
            }
        else:
            errors = res_json.get("detail", [])
            error_msg = ""
            for error in errors:
                error_msg += "- " + error.get("msg", "Unknown error") + "\n"
            return {"success": False, "message": error_msg}
    except Exception as e:
        print(f"Register error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}


def update_profile(profile_data):
    """Update user profile information"""
    try:
        client = get_api_client()
        response = client.put("/profiles/me", json=profile_data)
        print(f"Profile update response: {response.json()}")

        if response.status_code in [200, 201]:
            return {"success": True, "message": "Profile updated successfully"}
        else:
            return {
                "success": False,
                "message": response.json().get("detail", "Profile update failed"),
            }
    except Exception as e:
        print(f"Profile update error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}


def update_password(current_password, new_password):
    """Update user password"""
    try:
        client = get_api_client()
        data = {"current_password": current_password, "new_password": new_password}
        response = client.put("/auth/password", json=data)
        print(f"Password update response: {response.json()}")

        if response.status_code in [200, 201]:
            return {"success": True, "message": "Password updated successfully"}
        else:
            return {
                "success": False,
                "message": response.json().get("detail", "Password update failed"),
            }
    except Exception as e:
        print(f"Password update error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}


def logout():
    try:
        client = get_api_client()
        response = client.post("/auth/logout")
        return response.json()
    except Exception as e:
        print(f"Logout error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}


def get_user_info():
    try:
        client = get_api_client()
        response = client.get("/users/me")
        return response.json()
    except Exception as e:
        print(f"Get user info error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}


def get_profile():
    """Get user profile information"""
    try:
        client = get_api_client()
        response = client.get("/profiles/me")
        if response.status_code in [200, 201]:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "message": "Failed to fetch profile"}
    except Exception as e:
        print(f"Get profile error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}


def get_enrollments():
    """Get user enrollments"""
    try:
        client = get_api_client()
        response = client.get("/profiles/me/enrollments")
        if response.status_code in [200, 201]:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "message": "Failed to fetch enrollments"}
    except Exception as e:
        print(f"Get enrollments error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}


def update_bio(bio):
    """Update user bio"""
    try:
        client = get_api_client()
        data = {"bio": bio}
        response = client.put("/profiles/me", json=data)
        if response.status_code in [200, 201]:
            return {"success": True, "message": "Bio updated successfully"}
        else:
            return {"success": False, "message": "Failed to update bio"}
    except Exception as e:
        print(f"Update bio error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}


def update_psychometric_result(psychometric_result):
    """Update user psychometric result"""
    try:
        client = get_api_client()
        data = {"psychometric_result": psychometric_result}
        response = client.put("/profiles/me", json=data)
        if response.status_code in [200, 201]:
            return {
                "success": True,
                "message": "Psychometric result updated successfully",
            }
        else:
            return {"success": False, "message": "Failed to update psychometric result"}
    except Exception as e:
        print(f"Update psychometric result error: {e}")
        return {"success": False, "message": f"Error: {str(e)}"}
