import os
import uuid
import gradio as gr
import json
import httpx
from dotenv import load_dotenv

load_dotenv()

LLM_API_KEY = os.getenv("LLM_API_KEY")


def generate(message, history):
    print(message)
    data = {
        "content": message["text"],
        "context": "any",
        "user_id": "user_123",
        "session_id": "123",
    }
    final_response = ""
    # TODO: If history empty, create a new session_id
    if not history:
        data["session_id"] = str(uuid.uuid4())
    try:
        # Use httpx.Client for sync requests
        with httpx.Client(timeout=45.0) as client:
            with client.stream(
                method="POST",
                url="http://localhost:8001/api/v1/stream",
                json=data,
                headers={
                    "Accept": "text/event-stream",
                    "x-api-key": LLM_API_KEY,
                },
            ) as response:
                for chunk in response.iter_lines():
                    if chunk.strip() and chunk.startswith("data: "):
                        json_str = chunk[6:]
                        res_json = json.loads(json_str)
                        if res_json.get("type") == "delta":
                            content = res_json.get("content", "")
                            if content:
                                final_response += content
                                yield final_response
                        # elif res_json.get("type") == "end":
                        #     history.append({"role": "assistant", "content": final_response})

    except httpx.ConnectError:
        yield "Error: Could not connect to the AI service. Please check if it's running."
    except httpx.HTTPStatusError as e:
        yield f"HTTP Error: {e.response.status_code} - {e.response.text}"
    except Exception as e:
        yield f"Something went wrong: {str(e)}"


theme = gr.themes.Soft(
    primary_hue="blue",
    secondary_hue="red",
    neutral_hue="stone",
)
demo = gr.ChatInterface(
    generate,
    title="RMIT Career Centre Chatbot",
    editable=True,
    description="Ask me about appointments, workshops, or careers.\n\nWould you like me to review your CV? Reply **sure** and use the 📎 button to upload.",
    type="messages",
    theme=theme,
    multimodal=True,
    flagging_mode="manual",
)

if __name__ == "__main__":
    demo.launch()
