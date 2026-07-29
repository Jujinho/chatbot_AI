import uuid
from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import StreamingResponse

from app.api.deps import ChatServiceDep, CurrentUserDep
from app.models.chat import Conversation, ConversationCreate
from app.payload.response.chat import ChatMessagePublic, ChatResponse
from app.workflow.utils import process_file

router = APIRouter()


@router.post("/new")
def create_conversation(
    chat_service: ChatServiceDep,
    current_user: CurrentUserDep,
    data: ConversationCreate,
):
    return chat_service.create_conversation(current_user.id, data.title)


@router.post("", response_model=ChatMessagePublic)
async def chat(  # noqa: F811
    chat_service: ChatServiceDep,
    current_user: CurrentUserDep,
    content: Annotated[str, Form()],
    files: Annotated[list[UploadFile], File()] | None = None,
):
    documents = []
    if files:
        for file in files:
            documents.extend(await process_file(file))
    return chat_service.chat(
        current_user.id, current_user.student_id, content, None, documents
    )


@router.post("/stream")
async def stream_chat(  # noqa: F811
    chat_service: ChatServiceDep,
    current_user: CurrentUserDep,
    content: Annotated[str, Form()],
    files: Annotated[list[UploadFile], File()] = None,
):
    documents = []
    if files:
        for file in files:
            documents.extend(await process_file(file))
    return StreamingResponse(
        chat_service.stream_chat(
            current_user.id, current_user.student_id, content, None, documents
        ),
        media_type="text/event-stream",
    )


@router.post("/stream/{thread_id}")
async def stream_chat(  # noqa: F811
    chat_service: ChatServiceDep,
    current_user: CurrentUserDep,
    thread_id: uuid.UUID,
    content: Annotated[str, Form()],
    files: Annotated[list[UploadFile], File()] = None,
):
    documents = []
    if files:
        for file in files:
            documents.extend(await process_file(file))
    return StreamingResponse(
        chat_service.stream_chat(
            current_user.id, current_user.student_id, content, thread_id, documents
        ),
        media_type="text/event-stream",
    )


@router.post("/{thread_id}", response_model=ChatMessagePublic)
async def chat(  # noqa: F811
    chat_service: ChatServiceDep,
    current_user: CurrentUserDep,
    content: Annotated[str, Form()],
    thread_id: uuid.UUID,
    files: Annotated[list[UploadFile], File()] = None,
):
    documents = []
    if files:
        for file in files:
            print(file)
            documents.extend(await process_file(file))
    print(documents)
    return chat_service.chat(
        current_user.id, current_user.student_id, content, thread_id, documents
    )


@router.get("/{thread_id}", response_model=ChatResponse)
def get_messages(
    thread_id: uuid.UUID,
    chat_service: ChatServiceDep,
    current_user: CurrentUserDep,
):
    return chat_service.get_messages(
        current_user.id, current_user.student_id, thread_id
    )


@router.get("", response_model=list[Conversation])
def get_conversations(
    chat_service: ChatServiceDep,
    current_user: CurrentUserDep,
):
    return chat_service.get_conversations_by_user_id(current_user.id)


@router.post("/{thread_id}/archive")
def archive_conversation(
    thread_id: uuid.UUID,
    chat_service: ChatServiceDep,
    current_user: CurrentUserDep,
):
    return chat_service.archive_conversation(thread_id, current_user.id)
