import json
import uuid
from collections.abc import Generator
from datetime import datetime

from langchain.schema import Document
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from app.core.db import get_checkpointer
from app.errors.exceptions import ForbiddenError, NotFoundError
from app.models.chat import Conversation, ConversationStatus
from app.payload.response.chat import ChatMessagePublic, ChatResponse
from app.repositories import ConversationRepo
from app.utils import format_datetime
from app.workflow.graph import AgentState, create_workflow


class ChatService:
    def __init__(self, conversation_repo: ConversationRepo):
        self.conversation_repo = conversation_repo

    def process_config(
        self, user_id: uuid.UUID, student_id: str, thread_id: uuid.UUID | None = None
    ):
        """
        Process the config for the graph
        """
        return {
            "recurssion_limit": 10,
            "configurable": {
                "thread_id": str(thread_id),
                "user_id": str(user_id),
                "student_id": student_id,
            },
        }

    def process_initial_state(
        self, content: str, documents: list[Document] | None = None
    ):
        """
        Process the initial state for the graph
        """
        input_messages = [
            HumanMessage(
                content=content,
                response_metadata={"created_at": format_datetime(datetime.now())},
            )
        ]
        initial_state = AgentState(messages=input_messages, documents=documents)
        return initial_state

    def _to_message_public(
        self, message: BaseMessage, conversation: Conversation
    ) -> ChatMessagePublic:
        """
        Convert the message to the public message
        """
        role = "user" if isinstance(message, HumanMessage) else "assistant"
        created_at = message.response_metadata.get("created_at")
        if isinstance(created_at, str):
            created_at = format_datetime(created_at)
        return ChatMessagePublic(
            id=message.id,
            thread_id=conversation.id,
            content=message.content,
            role=role,
            created_at=created_at,
        )

    def create_conversation(
        self, user_id: uuid.UUID, title: str | None = None
    ) -> Conversation:
        """
        Create a new conversation
        """
        conversation = Conversation(user_id=user_id, created_by=user_id, title=title)
        self.conversation_repo.save(conversation)
        return conversation

    def archive_conversation(
        self, thread_id: uuid.UUID, user_id: uuid.UUID
    ) -> Conversation:
        """
        Archive a conversation
        """
        conversation = self.get_conversation_by_id(thread_id)
        if conversation.user_id != user_id:
            raise ForbiddenError("You are not allowed to archive this conversation")
        conversation.status = ConversationStatus.ARCHIVED
        self.conversation_repo.save(conversation)
        return conversation

    def get_conversation_by_id(self, thread_id: uuid.UUID) -> Conversation:
        """
        Get a conversation by id
        """
        conversation = self.conversation_repo.find_by_id(thread_id)
        if not conversation:
            raise NotFoundError("Conversation not found")
        return conversation

    def get_conversations_by_user_id(self, user_id: uuid.UUID) -> list[Conversation]:
        """
        Get all active conversations by user id
        """
        conversations = self.conversation_repo.find_active_by_user_id(user_id)
        return conversations

    def chat(
        self,
        user_id: uuid.UUID,
        student_id: str,
        content: str,
        thread_id: uuid.UUID | None = None,
        documents: list[Document] | None = None,
    ) -> ChatMessagePublic:
        """
        Chat with the user
        """
        # Create new conversation if thread_id is not provided
        if not thread_id:
            conversation = self.create_conversation(user_id)
        else:
            conversation = self.get_conversation_by_id(thread_id)

        # Invoke the graph
        with get_checkpointer() as checkpointer:
            graph = create_workflow().compile(checkpointer=checkpointer)
            initial_state = self.process_initial_state(content, documents)
            config = self.process_config(user_id, student_id, conversation.id)

            for chunk in graph.stream(
                initial_state, config=config, stream_mode="values"
            ):
                chunk["messages"][-1].pretty_print()

            # res = graph.invoke(initial_state, config=config)
            last_message = chunk["messages"][-1]
            message = self._to_message_public(last_message, conversation)
            return message

    def stream_chat(
        self,
        user_id: uuid.UUID,
        student_id: str,
        content: str,
        thread_id: uuid.UUID | None = None,
        documents: list[Document] | None = None,
    ) -> Generator[str]:
        """
        Stream chat with the user
        """
        try:
            # Create new conversation if thread_id is not provided
            if not thread_id:
                conversation = self.create_conversation(user_id)
            else:
                conversation = self.get_conversation_by_id(thread_id)
            # Preprocess the initial state
            initial_state = self.process_initial_state(content, documents)
            config = self.process_config(user_id, student_id, conversation.id)
            # Create the graph
            with get_checkpointer() as checkpointer:
                graph = create_workflow().compile(checkpointer=checkpointer)
                for msg, metadata in graph.stream(
                    initial_state, config=config, stream_mode="messages"
                ):
                    if (
                        msg.content
                        and isinstance(msg, AIMessage)
                        and metadata.get("langgraph_node")
                        in ["fallback", "consultant", "assistant"]
                    ):
                        print(msg.content, end="|", flush=True)
                        delta_stream = {"type": "delta", "content": msg.content}
                        yield f"data: {json.dumps(delta_stream)}\n\n"
                        # asyncio.sleep(0.01)
            end_stream = {
                "type": "end",
                "content": {"thread_id": str(conversation.id), "user_id": str(user_id)},
            }
            yield f"data: {json.dumps(end_stream)}\n\n"
        except Exception as e:
            error_stream = {"type": "error", "content": str(e)}
            yield f"data: {json.dumps(error_stream)}\n\n"

    def get_messages(
        self, user_id: uuid.UUID, student_id: str, thread_id: uuid.UUID
    ) -> ChatResponse:
        """
        Get messages from a conversation
        """
        conversation = self.get_conversation_by_id(thread_id)
        with get_checkpointer() as checkpointer:
            graph = create_workflow().compile(checkpointer=checkpointer)
            config = self.process_config(user_id, student_id, conversation.id)
            state_snapshot = graph.get_state(config)
            snapshot_messages: list[BaseMessage] = state_snapshot.values.get("messages")
            if not snapshot_messages or len(snapshot_messages) == 0:
                raise NotFoundError("No messages found")
            messages = []
            for message in snapshot_messages:
                if isinstance(message, AIMessage) and message.tool_calls:
                    continue
                if type(message) in [HumanMessage, AIMessage]:
                    messages.append(self._to_message_public(message, conversation))
            created_at = format_datetime(state_snapshot.created_at)
            return ChatResponse(
                messages=messages, thread_id=conversation.id, created_at=created_at
            )
