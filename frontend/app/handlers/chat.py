import asyncio
import json
from collections.abc import AsyncGenerator
import httpx
from app.core.config import config
from app.handlers.api import get_api_client
from app.handlers.token import get_stored_token, save_active_session_id


async def generate(message, history, session_id) -> AsyncGenerator[str, None]:
    """Generate chatbot response using streaming API"""
    token = get_stored_token()
    if not token:
        yield "Please login first to get your authentication token."
        return  # Properly exit the generator
    # Extract text content from message
    if isinstance(message, dict) and "text" in message:
        message_text = message["text"]
    elif isinstance(message, str):
        message_text = message
    else:
        yield "Invalid message format."
        return

    message_files = message.get("files", [])

    if session_id:
        data = {"content": message_text, "thread_id": session_id}
        url = f"{config.BACKEND_URL}/chat/stream/{session_id}"
    else:
        data = {"content": message_text}
        url = f"{config.BACKEND_URL}/chat/stream"

    try:
        files = []
        for file_path in message_files:
            file = open(file_path, "rb")
            file = (
                file_path.split("/")[-1],
                file,
                "multipart/form-data",
            )
            files.append(("files", file))
        with httpx.Client(timeout=120.0) as client:
            with client.stream(
                method="POST",
                url=url,
                data=data,
                files=files,
                headers={
                    "Accept": "text/event-stream",
                    "Authorization": f"Bearer {token}",
                },
            ) as response:
                final_response = ""
                for chunk in response.iter_lines():
                    if chunk.strip() and chunk.startswith("data: "):
                        try:
                            json_str = chunk[6:].strip()
                            res_json = json.loads(json_str)
                            if res_json.get("type") == "delta":
                                content = res_json.get("content", "")
                                if content:
                                    final_response += content
                                    await asyncio.sleep(0.05)
                                    yield final_response

                            if res_json.get("type") == "end":
                                content = res_json.get("content", "")
                                if content and isinstance(content, dict):
                                    thread_id = content.get("thread_id")
                                    if thread_id:
                                        # Save the thread_id as active_session_id
                                        save_active_session_id(thread_id)

                        except json.JSONDecodeError:
                            # Skip malformed JSON chunks
                            continue

                # Ensure we yield at least one response
                if not final_response:
                    yield "No response received from the AI service."

    except httpx.ConnectError:
        yield "Error: Could not connect to the AI service. Please check if it's running."
    except httpx.HTTPStatusError as e:
        yield f"HTTP Error: {e.response.status_code} - {e.response.text}"
    except Exception as e:
        yield f"Something went wrong: {str(e)}"

    # # Ensure the generator always yields something
    # if not final_response:
    #     yield "No response generated."


def get_active_session():
    """Get the active session ID from local storage"""
    from app.handlers.token import get_active_session_id

    return get_active_session_id()


def load_active_session():
    """Load the active session if it exists"""
    active_session_id = get_active_session()
    if not active_session_id:
        return [], "", "", "No active session found"

    session = get_session(active_session_id)
    if not session:
        return [], "", "", f"Active session {active_session_id} not found"

    messages = load_session_messages(active_session_id)
    title = session.get("title", f"Chat {active_session_id[:8]}")
    return messages, active_session_id, title, f"Loaded active session: {title}"


# API Handlers for Chat Sessions
def get_session(session_id):
    """Get a chat session by ID"""
    try:
        client = get_api_client()
        response = client.get(f"/chat/{session_id}")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching session: {e}")
        return None


def get_chat_sessions():
    """Get all chat sessions from the backend"""
    try:
        client = get_api_client()
        response = client.get("/chat")
        print(response.text)
        if response.status_code == 200:
            sessions = response.json()
            return sessions
        else:
            print(
                f"Error fetching sessions: {response.json()} [{response.status_code}]"
            )
            return []
    except Exception as e:
        print(f"Error fetching sessions: {e}")
        return []


def create_new_session(title):
    """Create a new chat session"""
    try:
        client = get_api_client()
        data = {"title": title}
        response = client.post("/chat/new", json=data)
        response.raise_for_status()
        if response.status_code in [200, 201]:
            session_data = response.json()
            return f"Session created: {session_data.get('title')}", session_data.get(
                "id", "123"
            )
        else:
            return (
                f"Error creating session: {response.status_code} - {response.text}",
                "123",
            )
    except Exception as e:
        return f"Error: {str(e)}", "123"


def update_session_title(session_id, title):
    """Update session title"""
    try:
        client = get_api_client()
        data = {"title": title}
        response = client.put(f"/chat/{session_id}", json=data)
        response.raise_for_status()
        if response.status_code == 200:
            return f"Session updated: {title}"
        else:
            print(f"Error updating session: {response.text}")
            return f"Error updating session: {response.text}"
    except Exception as e:
        return f"Error: {str(e)}"


def delete_session(session_id):
    """Delete a chat session"""
    try:
        client = get_api_client()
        response = client.delete(f"/chat/{session_id}")
        response.raise_for_status()
        if response.status_code == 200:
            return "Session deleted successfully"
        else:
            print(f"Error deleting session: {response.text}")
            return f"Error deleting session: {response.text}"
    except Exception as e:
        return f"Error: {str(e)}"


def archive_session(session_id):
    """Archive a chat session"""
    try:
        client = get_api_client()
        response = client.patch(f"/chat/{session_id}/archive")
        response.raise_for_status()
        return "Session archived successfully"
    except Exception as e:
        print(f"Error archiving session: {e}")
        return f"Error: {str(e)}"


def load_session_messages(session_id):
    """Load messages for a specific session"""
    try:
        client = get_api_client()
        response = client.get(f"/chat/{session_id}")
        response.raise_for_status()
        if response.status_code == 200:
            messages = response.json()
            save_active_session_id(session_id)
            return messages.get("messages")
        else:
            return []
    except Exception as e:
        print(f"Error loading messages: {e}")
        return []
