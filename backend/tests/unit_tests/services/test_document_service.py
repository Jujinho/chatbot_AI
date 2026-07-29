import uuid
from unittest.mock import ANY, AsyncMock, MagicMock, patch

import pytest
from fastapi import UploadFile
from langchain.schema import Document as LangchainDocument
from langchain_core.embeddings import Embeddings

from app.errors.exceptions import (
    BadRequestError,
    NotFoundError,
    ServiceUnavailableError,
)
from app.models.document import Document, DocumentStatus, DocumentType
from app.payload.request.document import DocumentCreate
from app.payload.response.document import DocumentPublic
from app.services.document_service import DocumentService


class TestDocumentService:
    @pytest.fixture
    def mock_document_repo(self):
        return MagicMock()

    @pytest.fixture
    def document_service(self, mock_document_repo):
        return DocumentService(mock_document_repo)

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
    def sample_document(self):
        return Document(
            id=uuid.uuid4(),
            filename="test.pdf",
            document_type=DocumentType.STUDENT_UPLOAD,
            status=DocumentStatus.UPLOADED,
            blob_url="https://storage.blob.core.windows.net/container/test.pdf",
            created_by="user123",
        )

    @pytest.fixture
    def sample_document_create(self):
        return DocumentCreate(
            filename="test.pdf",
            document_type=DocumentType.STUDENT_UPLOAD,
            status=DocumentStatus.PROCESSING,
            created_by="user123",
        )

    @pytest.fixture
    def sample_upload_file(self):
        file = MagicMock(spec=UploadFile)
        file.filename = "test.pdf"
        file.read = AsyncMock(return_value=b"PDF content")
        return file

    @pytest.fixture
    def sample_langchain_docs(self):
        return [
            LangchainDocument(
                page_content="Test content 1",
                metadata={"source": "test.pdf", "page": 1},
            ),
            LangchainDocument(
                page_content="Test content 2",
                metadata={"source": "test.pdf", "page": 2},
            ),
        ]

    @patch("app.services.document_service.BlobServiceClient")
    def test_get_container_client_student_upload(
        self, mock_blob_client, document_service
    ):
        """Test getting container client for student upload"""
        mock_storage_client = MagicMock()
        mock_container_client = MagicMock()
        mock_blob_client.from_connection_string.return_value = mock_storage_client
        mock_storage_client.get_container_client.return_value = mock_container_client

        result = document_service.get_container_client(DocumentType.STUDENT_UPLOAD)

        assert result == mock_container_client
        mock_storage_client.get_container_client.assert_called_once_with(
            "chatbot-student"
        )
        mock_container_client.create_container.assert_called_once()

    @patch("app.services.document_service.BlobServiceClient")
    def test_get_container_client_admin_upload(
        self, mock_blob_client, document_service
    ):
        """Test getting container client for admin upload"""
        mock_storage_client = MagicMock()
        mock_container_client = MagicMock()
        mock_blob_client.from_connection_string.return_value = mock_storage_client
        mock_storage_client.get_container_client.return_value = mock_container_client

        result = document_service.get_container_client(DocumentType.KNOWLEDGE_BASE)

        assert result == mock_container_client
        mock_storage_client.get_container_client.assert_called_once_with(
            "chatbot-admin"
        )
        mock_container_client.create_container.assert_called_once()

    @patch("app.services.document_service.get_embeddings")
    def test_embeddings_property(self, mock_get_embeddings, document_service):
        """Test embeddings property"""
        mock_embeddings = MagicMock(spec=Embeddings)
        mock_get_embeddings.return_value = mock_embeddings

        result = document_service.embeddings

        assert result == mock_embeddings
        mock_get_embeddings.assert_called_once()

    @patch("app.services.document_service.get_vector_store")
    def test_get_vector_store(self, mock_get_vector_store, document_service):
        """Test getting vector store"""
        mock_vector_store = MagicMock()
        mock_get_vector_store.return_value = mock_vector_store

        result = document_service.get_vector_store(DocumentType.STUDENT_UPLOAD)

        assert result == mock_vector_store
        mock_get_vector_store.assert_called_once_with("student_upload", ANY)

    @pytest.mark.asyncio
    @patch("app.services.document_service.CSVLoader")
    @patch("app.services.document_service.RecursiveCharacterTextSplitter")
    async def test_process_file_csv(
        self,
        mock_text_splitter,
        mock_csv_loader,
        document_service,
        sample_langchain_docs,
    ):
        """Test processing CSV file"""
        mock_loader = MagicMock()
        mock_loader.load.return_value = sample_langchain_docs
        mock_csv_loader.return_value = mock_loader

        result = await document_service.process_file("test.csv", b"csv,content")

        assert len(result) == 2
        assert all(isinstance(doc, LangchainDocument) for doc in result)
        mock_csv_loader.assert_called_once()

    @pytest.mark.asyncio
    @patch("app.services.document_service.DoclingLoader")
    @patch("app.services.document_service.RecursiveCharacterTextSplitter")
    async def test_process_file_pdf(
        self,
        mock_text_splitter,
        mock_docling_loader,
        document_service,
        sample_langchain_docs,
    ):
        """Test processing PDF file"""
        mock_loader = MagicMock()
        mock_loader.load.return_value = sample_langchain_docs
        mock_docling_loader.return_value = mock_loader
        mock_splitter = MagicMock()
        mock_splitter.split_documents.return_value = sample_langchain_docs
        mock_text_splitter.return_value = mock_splitter

        result = await document_service.process_file("test.pdf", b"pdf content")

        assert len(result) == 2
        assert all(isinstance(doc, LangchainDocument) for doc in result)
        mock_docling_loader.assert_called_once()
        mock_splitter.split_documents.assert_called_once()

    def test_create_success(
        self,
        document_service,
        mock_document_repo,
        sample_document_create,
        sample_document,
    ):
        """Test creating document successfully"""
        mock_document_repo.save.return_value = sample_document

        result = document_service.create(sample_document_create)

        assert isinstance(result, DocumentPublic)
        assert result.id == sample_document.id
        assert result.filename == sample_document.filename
        mock_document_repo.save.assert_called_once()

    @pytest.mark.asyncio
    @patch("app.services.document_service.DocumentService.get_container_client")
    async def test_upload_success(
        self,
        mock_get_container_client,
        document_service,
        mock_document_repo,
        sample_upload_file,
        sample_document,
    ):
        """Test uploading file successfully"""
        mock_container_client = MagicMock()
        mock_blob_client = MagicMock()
        mock_blob_client.url = (
            "https://storage.blob.core.windows.net/container/test.pdf"
        )
        mock_container_client.upload_blob.return_value = mock_blob_client
        mock_get_container_client.return_value = mock_container_client
        mock_document_repo.save.return_value = sample_document

        result = await document_service.upload(
            sample_upload_file, DocumentType.STUDENT_UPLOAD, "user123"
        )

        assert isinstance(result, DocumentPublic)
        assert result.id == sample_document.id
        assert result.blob_url == mock_blob_client.url
        mock_container_client.upload_blob.assert_called_once()
        assert (
            mock_document_repo.save.call_count == 2
        )  # Once for PROCESSING status, once for UPLOADED status

    @pytest.mark.asyncio
    @patch("app.services.document_service.DocumentService.get_container_client")
    async def test_upload_failure(
        self,
        mock_get_container_client,
        document_service,
        mock_document_repo,
        sample_upload_file,
    ):
        """Test uploading file failure"""
        mock_container_client = MagicMock()
        mock_container_client.upload_blob.return_value = None
        mock_get_container_client.return_value = mock_container_client
        mock_document_repo.save.return_value = MagicMock()

        with pytest.raises(ServiceUnavailableError) as exc_info:
            await document_service.upload(
                sample_upload_file, DocumentType.STUDENT_UPLOAD, "user123"
            )

        assert "Document failed to upload" in str(exc_info.value)
        mock_document_repo.delete.assert_called_once()

    @pytest.mark.asyncio
    @patch("app.services.document_service.DocumentService.get_container_client")
    async def test_delete_success(
        self,
        mock_get_container_client,
        document_service,
        mock_document_repo,
        sample_document,
    ):
        """Test deleting document successfully"""
        mock_container_client = MagicMock()
        mock_get_container_client.return_value = mock_container_client
        mock_document_repo.find_by_id.return_value = sample_document

        await document_service.delete(sample_document.id)

        mock_document_repo.find_by_id.assert_called_once_with(sample_document.id)
        mock_container_client.delete_blob.assert_called_once_with(
            "student_upload/test.pdf"
        )
        mock_document_repo.delete.assert_called_once_with(sample_document)

    @pytest.mark.asyncio
    async def test_delete_not_found(self, document_service, mock_document_repo):
        """Test deleting document when not found"""
        document_id = uuid.uuid4()
        mock_document_repo.find_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            await document_service.delete(document_id)

        assert "Document not found" in str(exc_info.value)
        mock_document_repo.find_by_id.assert_called_once_with(document_id)

    @pytest.mark.asyncio
    async def test_delete_ingested_document(
        self, document_service, mock_document_repo, sample_document
    ):
        """Test deleting ingested document raises error"""
        sample_document.status = DocumentStatus.INGESTED
        mock_document_repo.find_by_id.return_value = sample_document

        with pytest.raises(BadRequestError) as exc_info:
            await document_service.delete(sample_document.id)

        assert "Cannot delete an ingested document" in str(exc_info.value)

    def test_get_all_success(
        self, document_service, mock_document_repo, sample_document
    ):
        """Test getting all documents successfully"""
        mock_document_repo._find_all.return_value = [sample_document]

        result = document_service.get_all()

        assert len(result) == 1
        assert isinstance(result[0], DocumentPublic)
        assert result[0].id == sample_document.id
        mock_document_repo._find_all.assert_called_once()

    def test_get_by_id_success(
        self, document_service, mock_document_repo, sample_document
    ):
        """Test getting document by ID successfully"""
        mock_document_repo.find_by_id.return_value = sample_document

        result = document_service.get_by_id(sample_document.id)

        assert isinstance(result, DocumentPublic)
        assert result.id == sample_document.id
        mock_document_repo.find_by_id.assert_called_once_with(sample_document.id)

    def test_get_by_id_not_found(self, document_service, mock_document_repo):
        """Test getting document by ID when not found"""
        document_id = uuid.uuid4()
        mock_document_repo.find_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            document_service.get_by_id(document_id)

        assert "Document not found" in str(exc_info.value)
        mock_document_repo.find_by_id.assert_called_once_with(document_id)

    @pytest.mark.asyncio
    @patch("app.services.document_service.DocumentService.get_container_client")
    @patch("app.services.document_service.DocumentService.get_vector_store")
    @patch("app.services.document_service.DocumentService.process_file")
    async def test_ingest_success(
        self,
        mock_process_file,
        mock_get_vector_store,
        mock_get_container_client,
        document_service,
        mock_document_repo,
        sample_document,
        sample_langchain_docs,
    ):
        """Test ingesting document successfully"""
        mock_container_client = MagicMock()
        mock_blob_client = MagicMock()
        mock_blob_client.download_blob.return_value.readall.return_value = (
            b"document content"
        )
        mock_container_client.get_blob_client.return_value = mock_blob_client
        mock_get_container_client.return_value = mock_container_client

        mock_vector_store = MagicMock()
        mock_get_vector_store.return_value = mock_vector_store

        mock_process_file.return_value = sample_langchain_docs

        mock_document_repo.find_by_id.return_value = sample_document
        mock_document_repo.save.return_value = sample_document

        result = await document_service.ingest(sample_document.id, "user123")

        assert isinstance(result, DocumentPublic)
        assert result.id == sample_document.id
        # Should call save twice: once for PROCESSING status, once for INGESTED status
        assert mock_document_repo.save.call_count == 2
        mock_vector_store.add_documents.assert_called_once()

    @pytest.mark.asyncio
    @patch("app.services.document_service.DocumentService.get_vector_store")
    async def test_remove_index_success(
        self,
        mock_get_vector_store,
        document_service,
        mock_document_repo,
        sample_document,
    ):
        """Test removing document index successfully"""
        mock_vector_store = MagicMock()
        mock_retriever = MagicMock()
        mock_docs = [
            MagicMock(id="doc1"),
            MagicMock(id="doc2"),
        ]
        mock_retriever.invoke.return_value = mock_docs
        mock_vector_store.as_retriever.return_value = mock_retriever
        mock_get_vector_store.return_value = mock_vector_store

        mock_document_repo.find_by_id.return_value = sample_document
        mock_document_repo.save.return_value = sample_document

        result = await document_service.remove_index(sample_document.id)

        assert isinstance(result, DocumentPublic)
        assert result.id == sample_document.id
        mock_vector_store.delete.assert_called_once_with(ids=["doc1", "doc2"])
        mock_document_repo.save.assert_called_once()

    @pytest.mark.asyncio
    async def test_remove_index_not_found(self, document_service, mock_document_repo):
        """Test removing index when document not found"""
        document_id = uuid.uuid4()
        mock_document_repo.find_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            await document_service.remove_index(document_id)

        assert "Document not found" in str(exc_info.value)
        mock_document_repo.find_by_id.assert_called_once_with(document_id)

    @pytest.mark.asyncio
    @patch("app.services.document_service.DocumentService.get_vector_store")
    async def test_remove_index_no_documents(
        self,
        mock_get_vector_store,
        document_service,
        mock_document_repo,
        sample_document,
    ):
        """Test removing index when no documents found in vector store"""
        mock_vector_store = MagicMock()
        mock_retriever = MagicMock()
        mock_retriever.invoke.return_value = []  # No documents found
        mock_vector_store.as_retriever.return_value = mock_retriever
        mock_get_vector_store.return_value = mock_vector_store

        mock_document_repo.find_by_id.return_value = sample_document

        with pytest.raises(NotFoundError) as exc_info:
            await document_service.remove_index(sample_document.id)

        assert "No documents found to remove" in str(exc_info.value)
