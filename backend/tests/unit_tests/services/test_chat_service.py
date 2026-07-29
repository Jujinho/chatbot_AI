import json
import uuid
from collections.abc import Generator
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest
from langchain.schema import Document
from langchain_core.messages import AIMessage, HumanMessage

from app.errors.exceptions import ForbiddenError, NotFoundError
from app.models.chat import Conversation, ConversationStatus
from app.payload.response.chat import ChatMessagePublic, ChatResponse
from app.services.chat_service import ChatService


class TestChatService:
    @pytest.fixture
    def mock_conversation_repo(self):
        return MagicMock()

    @pytest.fixture
    def chat_service(self, mock_conversation_repo):
        return ChatService(mock_conversation_repo)

    @pytest.fixture(autouse=True)
    def cleanup_mocks(self):
        """Clean up mocks after each test method"""
        yield
        # Reset all mock call counts and side effects
        # This ensures mocks don't carry state between tests

    def setup_method(self):
        """Setup method called before each test method"""
        # Initialize any test-specific state here
        pass

    def teardown_method(self):
        """Teardown method called after each test method"""
        # Clean up any test-specific state here
        pass

    @pytest.fixture
    def sample_conversation(self):
        return Conversation(
            id=uuid.uuid4(),
            user_id=uuid.uuid4(),
            title="Test Conversation",
            status=ConversationStatus.ACTIVE,
            created_by=uuid.uuid4(),
        )

    @pytest.fixture
    def sample_user_id(self):
        return uuid.uuid4()

    @pytest.fixture
    def sample_student_id(self):
        return "s1234567"

    @pytest.fixture
    def sample_documents(self):
        return [
            Document(
                page_content="Test document content",
                metadata={"source": "test.pdf", "page": 1},
            )
        ]

    @pytest.fixture
    def sample_human_message(self):
        return HumanMessage(
            content="Hello, how can you help me?",
            id="msg_1",
            response_metadata={"created_at": datetime.now()},
        )

    @pytest.fixture
    def sample_ai_message(self):
        return AIMessage(
            content="I can help you with career guidance and course information.",
            id="msg_2",
            response_metadata={"created_at": datetime.now()},
        )

    def test_process_config(self, chat_service, sample_user_id, sample_student_id):
        """Test processing configuration for the graph"""
        thread_id = uuid.uuid4()

        result = chat_service.process_config(
            sample_user_id, sample_student_id, thread_id
        )

        assert result["recurssion_limit"] == 10
        assert result["configurable"]["thread_id"] == str(thread_id)
        assert result["configurable"]["user_id"] == str(sample_user_id)
        assert result["configurable"]["student_id"] == sample_student_id

    def test_process_config_no_thread_id(
        self, chat_service, sample_user_id, sample_student_id
    ):
        """Test processing configuration without thread_id"""
        result = chat_service.process_config(sample_user_id, sample_student_id, None)

        assert result["configurable"]["thread_id"] == "None"
        assert result["configurable"]["user_id"] == str(sample_user_id)
        assert result["configurable"]["student_id"] == sample_student_id

    def test_process_initial_state_with_documents(self, chat_service, sample_documents):
        """Test processing initial state with documents"""
        content = "Hello, I need help with my career."

        result = chat_service.process_initial_state(content, sample_documents)

        assert isinstance(result, dict)
        assert "messages" in result
        assert len(result["messages"]) == 1
        assert isinstance(result["messages"][0], HumanMessage)
        assert result["messages"][0].content == content
        assert result["documents"] == sample_documents

    def test_process_initial_state_without_documents(self, chat_service):
        """Test processing initial state without documents"""
        content = "Hello, I need help with my career."

        result = chat_service.process_initial_state(content, None)

        assert isinstance(result, dict)
        assert "messages" in result
        assert len(result["messages"]) == 1
        assert isinstance(result["messages"][0], HumanMessage)
        assert result["messages"][0].content == content
        assert result["documents"] is None

    def test_to_message_public_human_message(
        self, chat_service, sample_conversation, sample_human_message
    ):
        """Test converting human message to public format"""
        result = chat_service._to_message_public(
            sample_human_message, sample_conversation
        )

        assert isinstance(result, ChatMessagePublic)
        assert result.content == sample_human_message.content
        assert result.role == "user"
        assert result.thread_id == sample_conversation.id

    def test_to_message_public_ai_message(
        self, chat_service, sample_conversation, sample_ai_message
    ):
        """Test converting AI message to public format"""
        result = chat_service._to_message_public(sample_ai_message, sample_conversation)

        assert isinstance(result, ChatMessagePublic)
        assert result.content == sample_ai_message.content
        assert result.role == "assistant"
        assert result.thread_id == sample_conversation.id

    def test_create_conversation_success(
        self, chat_service, mock_conversation_repo, sample_user_id, sample_conversation
    ):
        """Test creating conversation successfully"""
        mock_conversation_repo.save.return_value = sample_conversation

        result = chat_service.create_conversation(sample_user_id, "Test Title")

        assert isinstance(result, Conversation)
        assert result.user_id == sample_user_id
        assert result.title == "Test Title"
        mock_conversation_repo.save.assert_called_once()

    def test_create_conversation_no_title(
        self, chat_service, mock_conversation_repo, sample_user_id, sample_conversation
    ):
        """Test creating conversation without title"""
        sample_conversation.title = None
        mock_conversation_repo.save.return_value = sample_conversation

        result = chat_service.create_conversation(sample_user_id, None)

        assert isinstance(result, Conversation)
        assert result.title is None
        mock_conversation_repo.save.assert_called_once()

    def test_archive_conversation_success(
        self, chat_service, mock_conversation_repo, sample_conversation
    ):
        """Test archiving conversation successfully"""
        mock_conversation_repo.find_by_id.return_value = sample_conversation
        mock_conversation_repo.save.return_value = sample_conversation

        result = chat_service.archive_conversation(
            sample_conversation.id, sample_conversation.user_id
        )

        assert isinstance(result, Conversation)
        assert result.status == ConversationStatus.ARCHIVED
        mock_conversation_repo.find_by_id.assert_called_once_with(
            sample_conversation.id
        )
        mock_conversation_repo.save.assert_called_once()

    def test_archive_conversation_forbidden(
        self, chat_service, mock_conversation_repo, sample_conversation
    ):
        """Test archiving conversation by different user"""
        different_user_id = uuid.uuid4()
        mock_conversation_repo.find_by_id.return_value = sample_conversation

        with pytest.raises(ForbiddenError) as exc_info:
            chat_service.archive_conversation(sample_conversation.id, different_user_id)

        assert "You are not allowed to archive this conversation" in str(exc_info.value)

    def test_get_conversation_by_id_success(
        self, chat_service, mock_conversation_repo, sample_conversation
    ):
        """Test getting conversation by ID successfully"""
        mock_conversation_repo.find_by_id.return_value = sample_conversation

        result = chat_service.get_conversation_by_id(sample_conversation.id)

        assert isinstance(result, Conversation)
        assert result.id == sample_conversation.id
        mock_conversation_repo.find_by_id.assert_called_once_with(
            sample_conversation.id
        )

    def test_get_conversation_by_id_not_found(
        self, chat_service, mock_conversation_repo
    ):
        """Test getting conversation by ID when not found"""
        conversation_id = uuid.uuid4()
        mock_conversation_repo.find_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            chat_service.get_conversation_by_id(conversation_id)

        assert "Conversation not found" in str(exc_info.value)
        mock_conversation_repo.find_by_id.assert_called_once_with(conversation_id)

    def test_get_conversations_by_user_id_success(
        self, chat_service, mock_conversation_repo, sample_conversation
    ):
        """Test getting conversations by user ID successfully"""
        mock_conversation_repo.find_active_by_user_id.return_value = [
            sample_conversation
        ]

        result = chat_service.get_conversations_by_user_id(sample_conversation.user_id)

        assert len(result) == 1
        assert isinstance(result[0], Conversation)
        assert result[0].id == sample_conversation.id
        mock_conversation_repo.find_active_by_user_id.assert_called_once_with(
            sample_conversation.user_id
        )

    @patch("app.services.chat_service.get_checkpointer")
    @patch("app.services.chat_service.create_workflow")
    def test_chat_success_with_existing_thread(
        self,
        mock_create_workflow,
        mock_get_checkpointer,
        chat_service,
        mock_conversation_repo,
        sample_conversation,
        sample_user_id,
        sample_student_id,
        sample_ai_message,
    ):
        """Test chat with existing thread successfully"""
        mock_conversation_repo.find_by_id.return_value = sample_conversation

        mock_checkpointer = MagicMock()
        mock_get_checkpointer.return_value.__enter__.return_value = mock_checkpointer

        mock_graph = MagicMock()
        mock_create_workflow.return_value.compile.return_value = mock_graph

        mock_chunk = {"messages": [sample_ai_message]}
        mock_graph.stream.return_value = [mock_chunk]

        result = chat_service.chat(
            sample_user_id, sample_student_id, "Hello", sample_conversation.id
        )

        assert isinstance(result, ChatMessagePublic)
        assert result.content == sample_ai_message.content
        assert result.role == "assistant"
        mock_conversation_repo.find_by_id.assert_called_once_with(
            sample_conversation.id
        )

    @patch("app.services.chat_service.get_checkpointer")
    @patch("app.services.chat_service.create_workflow")
    def test_chat_success_with_new_thread(
        self,
        mock_create_workflow,
        mock_get_checkpointer,
        chat_service,
        mock_conversation_repo,
        sample_conversation,
        sample_user_id,
        sample_student_id,
        sample_ai_message,
    ):
        """Test chat with new thread successfully"""
        mock_conversation_repo.save.return_value = sample_conversation

        mock_checkpointer = MagicMock()
        mock_get_checkpointer.return_value.__enter__.return_value = mock_checkpointer

        mock_graph = MagicMock()
        mock_create_workflow.return_value.compile.return_value = mock_graph

        mock_chunk = {"messages": [sample_ai_message]}
        mock_graph.stream.return_value = [mock_chunk]

        result = chat_service.chat(sample_user_id, sample_student_id, "Hello", None)

        assert isinstance(result, ChatMessagePublic)
        assert result.content == sample_ai_message.content
        assert result.role == "assistant"
        mock_conversation_repo.save.assert_called_once()

    @patch("app.services.chat_service.get_checkpointer")
    @patch("app.services.chat_service.create_workflow")
    def test_stream_chat_success(
        self,
        mock_create_workflow,
        mock_get_checkpointer,
        chat_service,
        mock_conversation_repo,
        sample_conversation,
        sample_user_id,
        sample_student_id,
    ):
        """Test streaming chat successfully"""
        mock_conversation_repo.save.return_value = sample_conversation

        mock_checkpointer = MagicMock()
        mock_get_checkpointer.return_value.__enter__.return_value = mock_checkpointer

        mock_graph = MagicMock()
        mock_create_workflow.return_value.compile.return_value = mock_graph

        mock_ai_message = AIMessage(content="Hello", response_metadata={})
        mock_graph.stream.return_value = [
            (mock_ai_message, {"langgraph_node": "assistant"})
        ]

        result = chat_service.stream_chat(
            sample_user_id, sample_student_id, "Hello", None
        )

        assert isinstance(result, Generator)

        # Consume the generator
        chunks = list(result)
        assert len(chunks) > 0

        # Check that we get proper streaming format
        delta_chunk = chunks[0]
        assert delta_chunk.startswith("data: ")

        # Parse the JSON
        json_data = json.loads(delta_chunk[6:])
        assert json_data["type"] == "delta"
        assert json_data["content"] == "Hello"

    @patch("app.services.chat_service.get_checkpointer")
    @patch("app.services.chat_service.create_workflow")
    def test_stream_chat_exception(
        self,
        mock_create_workflow,
        mock_get_checkpointer,
        chat_service,
        mock_conversation_repo,
        sample_conversation,
        sample_user_id,
        sample_student_id,
    ):
        """Test streaming chat with exception"""
        mock_conversation_repo.save.return_value = sample_conversation

        mock_checkpointer = MagicMock()
        mock_get_checkpointer.return_value.__enter__.return_value = mock_checkpointer

        mock_graph = MagicMock()
        mock_create_workflow.return_value.compile.return_value = mock_graph

        mock_graph.stream.side_effect = Exception("Test error")

        result = chat_service.stream_chat(
            sample_user_id, sample_student_id, "Hello", None
        )

        assert isinstance(result, Generator)

        # Consume the generator
        chunks = list(result)
        assert len(chunks) == 1

        # Check error format
        error_chunk = chunks[0]
        assert error_chunk.startswith("data: ")

        json_data = json.loads(error_chunk[6:])
        assert json_data["type"] == "error"
        assert "Test error" in json_data["content"]

    @patch("app.services.chat_service.get_checkpointer")
    @patch("app.services.chat_service.create_workflow")
    def test_get_messages_success(
        self,
        mock_create_workflow,
        mock_get_checkpointer,
        chat_service,
        mock_conversation_repo,
        sample_conversation,
        sample_user_id,
        sample_student_id,
        sample_human_message,
        sample_ai_message,
    ):
        """Test getting messages successfully"""
        mock_conversation_repo.find_by_id.return_value = sample_conversation

        mock_checkpointer = MagicMock()
        mock_get_checkpointer.return_value.__enter__.return_value = mock_checkpointer

        mock_graph = MagicMock()
        mock_create_workflow.return_value.compile.return_value = mock_graph

        mock_state_snapshot = MagicMock()
        mock_state_snapshot.values = {
            "messages": [sample_human_message, sample_ai_message]
        }
        mock_state_snapshot.created_at = datetime.now()
        mock_graph.get_state.return_value = mock_state_snapshot

        result = chat_service.get_messages(
            sample_user_id, sample_student_id, sample_conversation.id
        )

        assert isinstance(result, ChatResponse)
        assert len(result.messages) == 2
        assert result.thread_id == sample_conversation.id
        assert result.messages[0].role == "user"
        assert result.messages[1].role == "assistant"

    def test_get_messages_conversation_not_found(
        self, chat_service, mock_conversation_repo
    ):
        """Test getting messages when conversation not found"""
        conversation_id = uuid.uuid4()
        mock_conversation_repo.find_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            chat_service.get_messages(uuid.uuid4(), "s1234567", conversation_id)

        assert "Conversation not found" in str(exc_info.value)

    @patch("app.services.chat_service.get_checkpointer")
    @patch("app.services.chat_service.create_workflow")
    def test_get_messages_no_messages(
        self,
        mock_create_workflow,
        mock_get_checkpointer,
        chat_service,
        mock_conversation_repo,
        sample_conversation,
        sample_user_id,
        sample_student_id,
    ):
        """Test getting messages when no messages found"""
        mock_conversation_repo.find_by_id.return_value = sample_conversation

        mock_checkpointer = MagicMock()
        mock_get_checkpointer.return_value.__enter__.return_value = mock_checkpointer

        mock_graph = MagicMock()
        mock_create_workflow.return_value.compile.return_value = mock_graph

        mock_state_snapshot = MagicMock()
        mock_state_snapshot.values = {"messages": []}  # No messages
        mock_graph.get_state.return_value = mock_state_snapshot

        with pytest.raises(NotFoundError) as exc_info:
            chat_service.get_messages(
                sample_user_id, sample_student_id, sample_conversation.id
            )

        assert "No messages found" in str(exc_info.value)
