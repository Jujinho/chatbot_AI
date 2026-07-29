from fastapi import APIRouter
from app.workflow.constants import NonService
from app.schemas import QueryRequest, QueryResponse
from app.workflow.states import AgentState
from app.workflow.graph import create_workflow
from langchain_core.messages import HumanMessage
from fastapi.responses import StreamingResponse
import asyncio
from typing import Generator
import json
from app.core.db import get_checkpointer
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore
from app.core.db import get_store

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Query API is running"}


@router.post("/invoke", response_model=QueryResponse)
async def process_query_endpoint(request: QueryRequest):
    """Process a query through the LangGraph workflow"""
    user_id = request.user_id
    with get_checkpointer() as checkpointer:
        graph = create_workflow().compile(checkpointer=checkpointer)
        messages = [HumanMessage(content=request.content)]
        state = AgentState(messages=messages, intent=None, services=[])
        config = {"configurable": {"thread_id": request.session_id, "user_id": user_id}}
        response = graph.invoke(state, config=config)
        query_response = QueryResponse(
            message_id=str(response.get("messages")[-1].id),
            intent=response.get("intent"),
            services=response.get("services"),
            content=response.get("messages")[-1].content,
            session_id=str(request.session_id),
            user_id=str(user_id),
            usage_metadata=response.get("usage_metadata", {}),
        )
        return query_response


def extract_usage_metadata(usage_metadata_list: list) -> dict:
    """Extract usage metadata from the list of usage metadata"""
    usage_metadata = {}
    for usage in usage_metadata_list:
        for k, v in usage.items():
            if k not in usage_metadata:
                usage_metadata[k] = v
            else:
                usage_metadata[k] += v
    return usage_metadata


def stream_response(
    state: AgentState, config: dict, consent: bool
) -> Generator[str, None]:
    """Stream only the message content from the GENERATE_RESPONSE node"""
    try:
        with get_checkpointer() as checkpointer, get_store() as store:
            if not consent:
                checkpointer = MemorySaver()
                store = InMemoryStore()

            graph = create_workflow().compile(checkpointer=checkpointer, store=store)
            usage_metadata_list = []
            for msg, metadata in graph.stream(
                input=state, config=config, stream_mode="messages"
            ):
                if msg.usage_metadata:
                    usage_metadata_list.append(msg.usage_metadata)
                if (
                    msg.content
                    and metadata.get("langgraph_node") == NonService.GENERATE_RESPONSE
                ):
                    # Format as proper SSE data
                    print(msg.content, end="|", flush=True)
                    delta_stream = {"type": "delta", "content": msg.content}
                    yield f"data: {json.dumps(delta_stream)}\n\n"

            # Get the final state
            state_snapshot = graph.get_state(config)
            usage_metadata = extract_usage_metadata(usage_metadata_list)
            state_data = QueryResponse(
                message_id=str(
                    state_snapshot.config.get("configurable").get("checkpoint_id")
                ),
                intent=state_snapshot.values.get("intent"),
                services=state_snapshot.values.get("services"),
                content=state_snapshot.values.get("messages")[-1].content,
                usage_metadata=usage_metadata,
                session_id=str(
                    state_snapshot.config.get("configurable").get("thread_id")
                ),
                user_id=str(state_snapshot.metadata.get("user_id")),
            )
            end_stream = {"type": "end", "content": state_data.model_dump()}
            print(end_stream)
            yield f"data: {json.dumps(end_stream)}\n\n"
    except Exception as e:
        raise e


@router.post("/stream")
async def chat_stream(request: QueryRequest):
    """Stream chat responses using Server-Sent Events (SSE) - Message content only"""
    try:
        user_id = request.user_id
        messages = [HumanMessage(content=request.content)]
        state = AgentState(messages=messages, intent=None, services=[])
        config = {"configurable": {"thread_id": request.session_id, "user_id": user_id}}

        return StreamingResponse(
            stream_response(state, config, request.consent),
            media_type="text/event-stream",
        )
    except Exception as e:
        error_stream = {"type": "error", "content": str(e)}
        # Return error response
        return StreamingResponse(
            iter([f"data: {json.dumps(error_stream)}\n\n"]),
            media_type="text/event-stream",
            status_code=500,
        )


@router.get("/test-stream")
async def test_stream():
    """Test streaming endpoint without authentication"""

    async def test_stream_generator():
        messages = [
            "Hello! This is a test message.",
            " I'm streaming content in real-time.",
            " Each piece appears as it's generated.",
            " This simulates how your chatbot will work.",
            " Streaming complete!",
        ]

        state = {
            "messages": messages,
            "intent": "chitchat",
            "services": ["course_to_career"],
        }

        end_data = {"type": "end", "state": state}

        for message in state.get("messages"):
            yield f"data: {message}\n\n"
            await asyncio.sleep(0.5)  # Simulate processing time
        yield f"data: {json.dumps(end_data)}\n\n"

    return StreamingResponse(
        test_stream_generator(),
        media_type="text/event-stream",
    )
