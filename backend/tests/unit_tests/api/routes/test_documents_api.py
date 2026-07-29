import uuid

import pytest

from app.core.constants import UserRole
from app.errors.exceptions import (
    BadRequestError,
    ForbiddenError,
    NotFoundError,
    ServiceUnavailableError,
)
from app.models.document import Document, DocumentStatus, DocumentType


class TestDocumentsAPI:
    @pytest.fixture(autouse=True)
    def cleanup_test_data(self):
        """Clean up test data after each test method"""
        yield
        # Reset any global state or clear caches if needed
        # This runs after each test method in this class

    def setup_method(self):
        """Setup method called before each test method"""
        # Initialize any test-specific state here
        pass

    def teardown_method(self):
        """Teardown method called after each test method"""
        # Clean up any test-specific state here
        pass

    @pytest.fixture
    def sample_user(self):
        return {
            "id": str(uuid.uuid4()),
            "email": "student@rmit.edu.vn",
            "name": "Student User",
            "role": UserRole.STUDENT.value,
            "is_active": True,
        }

    @pytest.fixture
    def sample_document(self):
        return Document(
            id=uuid.uuid4(),
            filename="test.pdf",
            document_type=DocumentType.STUDENT_UPLOAD,
            blob_url="https://example.com/test.pdf",
            status=DocumentStatus.UPLOADED,
            ingested_at=None,
            owner_id=uuid.uuid4(),
        )

    def test_get_documents_success(
        self, client_with_admin_mocks, mock_document_service, sample_document
    ):
        """Test successful document retrieval"""
        mock_documents = [sample_document]
        mock_document_service.get_all.return_value = mock_documents

        response = client_with_admin_mocks.get("/api/v1/admin/documents")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["filename"] == "test.pdf"
        assert data[0]["document_type"] == DocumentType.STUDENT_UPLOAD.value
        mock_document_service.get_all.assert_called_once()

    def test_get_document_by_id_success(
        self, client_with_admin_mocks, mock_document_service, sample_document
    ):
        """Test successful document retrieval by ID"""
        document_id = str(sample_document.id)
        mock_document_service.get_by_id.return_value = sample_document

        response = client_with_admin_mocks.get(f"/api/v1/admin/documents/{document_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["filename"] == "test.pdf"
        assert data["document_type"] == DocumentType.STUDENT_UPLOAD.value
        mock_document_service.get_by_id.assert_called_once()

    def test_get_document_by_id_not_found(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test document retrieval for non-existent document"""
        document_id = str(uuid.uuid4())
        mock_document_service.get_by_id.side_effect = NotFoundError(
            "Document not found"
        )

        response = client_with_admin_mocks.get(f"/api/v1/admin/documents/{document_id}")

        assert response.status_code == 404
        data = response.json()
        assert "Document not found" in str(data)
        mock_document_service.get_by_id.assert_called_once()

    def test_get_document_by_id_forbidden(
        self, client_with_mocks, mock_document_service
    ):
        """Test document retrieval without permission"""
        document_id = str(uuid.uuid4())
        mock_document_service.get_by_id.side_effect = ForbiddenError("Not authorized")

        response = client_with_mocks.get(f"/api/v1/admin/documents/{document_id}")

        assert response.status_code == 401
        data = response.json()
        assert "Not authenticated" in str(data)
        # Service should not be called when authentication fails
        mock_document_service.get_by_id.assert_not_called()

    def test_delete_document_success(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test successful document deletion"""
        document_id = str(uuid.uuid4())
        mock_document_service.delete.return_value = None

        response = client_with_admin_mocks.delete(
            f"/api/v1/admin/documents/{document_id}"
        )

        assert response.status_code == 200
        mock_document_service.delete.assert_called_once()

    def test_delete_document_not_found(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test deletion of non-existent document"""
        document_id = str(uuid.uuid4())
        mock_document_service.delete.side_effect = NotFoundError("Document not found")

        response = client_with_admin_mocks.delete(
            f"/api/v1/admin/documents/{document_id}"
        )

        assert response.status_code == 404
        data = response.json()
        assert "Document not found" in str(data)
        mock_document_service.delete.assert_called_once()

    def test_delete_document_forbidden(self, client_with_mocks, mock_document_service):
        """Test document deletion without permission"""
        document_id = str(uuid.uuid4())
        mock_document_service.delete.side_effect = ForbiddenError("Not authorized")

        response = client_with_mocks.delete(f"/api/v1/admin/documents/{document_id}")

        assert response.status_code == 401
        data = response.json()
        assert "Not authenticated" in str(data)
        # Service should not be called when authentication fails
        mock_document_service.delete.assert_not_called()

    def test_upload_document_success(
        self, client_with_admin_mocks, mock_document_service, sample_document
    ):
        """Test successful document upload"""
        mock_document_service.upload.return_value = sample_document

        # Create a mock file
        files = {"file": ("test.pdf", b"test content", "application/pdf")}
        data = {"document_type": DocumentType.STUDENT_UPLOAD.value}

        response = client_with_admin_mocks.post(
            "/api/v1/admin/documents", data=data, files=files
        )

        assert response.status_code == 200
        response_data = response.json()
        assert response_data["filename"] == "test.pdf"
        assert response_data["document_type"] == DocumentType.STUDENT_UPLOAD.value
        mock_document_service.upload.assert_called_once()

    def test_upload_document_forbidden(self, client_with_mocks, mock_document_service):
        """Test document upload without permission"""
        mock_document_service.upload.side_effect = ForbiddenError("Not authorized")

        files = {"file": ("test.pdf", b"test content", "application/pdf")}
        data = {"document_type": DocumentType.STUDENT_UPLOAD.value}

        response = client_with_mocks.post(
            "/api/v1/admin/documents", data=data, files=files
        )

        assert response.status_code == 401
        data = response.json()
        assert "Not authenticated" in str(data)
        # Service should not be called when authentication fails
        mock_document_service.upload.assert_not_called()

    def test_upload_document_service_unavailable(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test document upload when service is unavailable"""
        mock_document_service.upload.side_effect = ServiceUnavailableError(
            "Service unavailable"
        )

        files = {"file": ("test.pdf", b"test content", "application/pdf")}
        data = {"document_type": DocumentType.STUDENT_UPLOAD.value}

        response = client_with_admin_mocks.post(
            "/api/v1/admin/documents", data=data, files=files
        )

        assert response.status_code == 503
        data = response.json()
        assert "Service unavailable" in str(data)
        mock_document_service.upload.assert_called_once()

    def test_upload_document_missing_file(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test document upload without file"""
        data = {"document_type": DocumentType.STUDENT_UPLOAD.value}

        response = client_with_admin_mocks.post("/api/v1/admin/documents", data=data)

        assert response.status_code == 422
        # Should not call the service for invalid input
        mock_document_service.upload.assert_not_called()

    def test_upload_document_missing_document_type(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test document upload without document type"""
        files = {"file": ("test.pdf", b"test content", "application/pdf")}

        response = client_with_admin_mocks.post("/api/v1/admin/documents", files=files)

        assert response.status_code == 422
        # Should not call the service for invalid input
        mock_document_service.upload.assert_not_called()

    def test_ingest_document_success(
        self, client_with_admin_mocks, mock_document_service, sample_document
    ):
        """Test successful document ingestion"""
        document_id = str(sample_document.id)
        mock_document_service.get_by_id.return_value = sample_document
        mock_document_service.ingest.return_value = None

        response = client_with_admin_mocks.post(
            f"/api/v1/admin/documents/{document_id}/ingest"
        )

        assert response.status_code == 202
        mock_document_service.get_by_id.assert_called_once()
        mock_document_service.ingest.assert_called_once()

    def test_ingest_document_not_uploaded(
        self, client_with_admin_mocks, mock_document_service, sample_document
    ):
        """Test ingestion of already ingested document"""
        document_id = str(sample_document.id)
        # Set document status to INGESTED (already processed)
        sample_document.status = DocumentStatus.INGESTED
        mock_document_service.get_by_id.return_value = sample_document

        response = client_with_admin_mocks.post(
            f"/api/v1/admin/documents/{document_id}/ingest"
        )

        assert response.status_code == 202
        data = response.json()
        assert "is already ingested" in data["message"]
        mock_document_service.get_by_id.assert_called_once()
        # Should not call ingest for already ingested document
        mock_document_service.ingest.assert_not_called()

    def test_ingest_document_processing(
        self, client_with_admin_mocks, mock_document_service, sample_document
    ):
        """Test ingestion of document that is currently being processed"""
        document_id = str(sample_document.id)
        # Set document status to PROCESSING (currently being processed)
        sample_document.status = DocumentStatus.PROCESSING
        mock_document_service.get_by_id.return_value = sample_document

        response = client_with_admin_mocks.post(
            f"/api/v1/admin/documents/{document_id}/ingest"
        )

        assert response.status_code == 202
        assert "is currently being processed" in response.text
        mock_document_service.get_by_id.assert_called_once()
        # Should not call ingest for document already being processed
        mock_document_service.ingest.assert_not_called()

    def test_ingest_document_forbidden(
        self, client_with_mocks, mock_document_service, sample_document
    ):
        """Test document ingestion without permission"""
        document_id = str(sample_document.id)
        mock_document_service.get_by_id.return_value = sample_document
        mock_document_service.ingest.side_effect = ForbiddenError("Not authorized")

        response = client_with_mocks.post(
            f"/api/v1/admin/documents/{document_id}/ingest"
        )

        assert response.status_code == 401
        data = response.json()
        assert "Not authenticated" in str(data)
        # Service should not be called when authentication fails
        mock_document_service.get_by_id.assert_not_called()
        mock_document_service.ingest.assert_not_called()

    def test_remove_index_success(self, client_with_admin_mocks, mock_document_service):
        """Test successful index removal"""
        document_id = str(uuid.uuid4())
        mock_document_service.remove_index.return_value = None

        response = client_with_admin_mocks.post(
            f"/api/v1/admin/documents/{document_id}/remove-index"
        )

        assert response.status_code == 200
        mock_document_service.remove_index.assert_called_once()

    def test_remove_index_not_found(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test index removal for non-existent document"""
        document_id = str(uuid.uuid4())
        mock_document_service.remove_index.side_effect = NotFoundError(
            "Document not found"
        )

        response = client_with_admin_mocks.post(
            f"/api/v1/admin/documents/{document_id}/remove-index"
        )

        assert response.status_code == 404
        data = response.json()
        assert "Document not found" in str(data)
        mock_document_service.remove_index.assert_called_once()

    def test_upload_document_invalid_file_type(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test document upload with invalid file type"""
        mock_document_service.upload.side_effect = BadRequestError("Invalid file type")

        files = {"file": ("test.txt", b"test content", "text/plain")}
        data = {"document_type": DocumentType.STUDENT_UPLOAD.value}

        response = client_with_admin_mocks.post(
            "/api/v1/admin/documents", data=data, files=files
        )

        assert response.status_code == 400
        data = response.json()
        assert "Invalid file type" in str(data)
        mock_document_service.upload.assert_called_once()

    def test_upload_document_large_file(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test document upload with file too large"""
        mock_document_service.upload.side_effect = ServiceUnavailableError(
            "File too large"
        )

        files = {"file": ("large.pdf", b"x" * 10000000, "application/pdf")}  # 10MB
        data = {"document_type": DocumentType.STUDENT_UPLOAD.value}

        response = client_with_admin_mocks.post(
            "/api/v1/admin/documents", data=data, files=files
        )

        assert response.status_code == 503
        data = response.json()
        assert "File too large" in str(data)
        mock_document_service.upload.assert_called_once()

    def test_get_document_by_id_invalid_uuid(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test document retrieval with invalid UUID"""
        response = client_with_admin_mocks.get("/api/v1/admin/documents/invalid-uuid")

        assert response.status_code == 422
        # Should not call the service for invalid input
        mock_document_service.get_by_id.assert_not_called()

    def test_delete_document_invalid_uuid(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test document deletion with invalid UUID"""
        response = client_with_admin_mocks.delete(
            "/api/v1/admin/documents/invalid-uuid"
        )

        assert response.status_code == 422
        # Should not call the service for invalid input
        mock_document_service.delete.assert_not_called()

    def test_ingest_document_invalid_uuid(
        self, client_with_admin_mocks, mock_document_service
    ):
        """Test document ingestion with invalid UUID"""
        response = client_with_admin_mocks.post(
            "/api/v1/admin/documents/invalid-uuid/ingest"
        )

        assert response.status_code == 422
        # Should not call the service for invalid input
        mock_document_service.ingest.assert_not_called()
