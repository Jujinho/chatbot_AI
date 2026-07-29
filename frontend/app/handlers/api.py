from typing import Any, Dict, Generator
import httpx
from app.core.config import config
from app.handlers.token import get_stored_token


def get_api_client() -> httpx.Client:
    """Get HTTP client with authentication headers"""
    token = get_stored_token()

    headers = {
        # "Content-Type": "application/json",
        # "Accept": "application/json"
    }

    if token:
        # Ensure proper Bearer token format
        if not token.startswith("Bearer "):
            headers["Authorization"] = f"Bearer {token}"
        else:
            headers["Authorization"] = token

    return httpx.Client(base_url=config.BACKEND_URL, timeout=30.0, headers=headers)


def get_api_stream_client(
    body: Dict[Any, Any], timeout: int = 30.0
) -> Generator[httpx.Response, None, None]:
    try:
        with httpx.Client(timeout=timeout) as client:
            with client.stream(
                method="POST",
                url=f"{config.LLM_URL}/stream",
                json=body,
                headers={
                    "Accept": "text/event-stream",
                    "x-api-key": config.LLM_API_KEY,
                },
            ) as response:
                yield response
    except httpx.ConnectError:
        yield "Error: Could not connect to the AI service. Please check if it's running."
    except httpx.HTTPStatusError as e:
        yield f"HTTP Error: {e.response.status_code} - {e.response.text}"
    except Exception as e:
        yield f"Something went wrong: {str(e)}"
