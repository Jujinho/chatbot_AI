import os
import tempfile
import uuid
from datetime import datetime

from azure.storage.blob import BlobServiceClient, ContainerClient, ContentSettings
from fastapi import UploadFile
from langchain.schema import Document as LangchainDocument
from langchain.schema.vectorstore import VectorStore
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_community.vectorstores.utils import filter_complex_metadata
from langchain_core.embeddings import Embeddings
from langchain_docling import DoclingLoader
from langchain_docling.loader import ExportType
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)

from app.core.config import settings
from app.errors.exceptions import (
    BadRequestError,
    NotFoundError,
    ServiceUnavailableError,
)
from app.models.document import Document, DocumentStatus, DocumentType
from app.payload.request.document import DocumentCreate
from app.payload.response.document import DocumentPublic
from app.repositories.document_repo import DocumentRepo
from app.workflow.utils import get_embeddings, get_vector_store


class DocumentService:
    def __init__(self, document_repo: DocumentRepo):
        self.document_repo = document_repo

    def get_container_client(self, document_type: DocumentType) -> ContainerClient:
        storage_client = BlobServiceClient.from_connection_string(
            settings.AZURE_STORAGE_CONNECTION_STRING
        )
        if document_type == DocumentType.STUDENT_UPLOAD:
            container_client = storage_client.get_container_client(
                settings.AZURE_STORAGE_STUDENT_CONTAINER
            )
        else:
            container_client = storage_client.get_container_client(
                settings.AZURE_STORAGE_ADMIN_CONTAINER
            )
        try:
            container_client.create_container()
        except Exception:
            pass
        return container_client

    @property
    def embeddings(self) -> Embeddings:
        return get_embeddings()

    def get_vector_store(self, document_type: DocumentType) -> VectorStore:
        return get_vector_store(document_type.value, self.embeddings)

    async def process_file(
        self, filename: str, content: bytes
    ) -> list[LangchainDocument]:
        suffix = os.path.splitext(filename)[1]
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)

        with tempfile.NamedTemporaryFile(
            delete=True, suffix=suffix, prefix=filename
        ) as temp_file:
            temp_file.write(content)
            tmp_path = temp_file.name
            if suffix == ".csv":
                loader = CSVLoader(
                    tmp_path, csv_args={"delimiter": ",", "quotechar": '"'}
                )
                docs = loader.load()
            else:
                loader = DoclingLoader(tmp_path, export_type=ExportType.DOC_CHUNKS)
                docs = loader.load()
                docs = text_splitter.split_documents(docs)
            docs = filter_complex_metadata(docs)
            return docs

    def create(self, data: DocumentCreate) -> DocumentPublic:
        document = Document.model_validate(data)
        document = self.document_repo.save(document)
        return DocumentPublic.model_validate(document)

    async def upload(
        self, file: UploadFile, document_type: DocumentType, created_by: str
    ):
        """
        Upload a file to the Azure Blob Storage and create a document record
        """
        original_filename = file.filename.split("/")[-1]
        filename = f"{document_type.lower()}/{original_filename}"
        document_create = DocumentCreate(
            filename=original_filename,
            document_type=document_type,
            status=DocumentStatus.PROCESSING,
            created_by=created_by,
        )
        document = Document.model_validate(document_create)
        self.document_repo.save(document)
        container_client = self.get_container_client(document_type=document_type)
        content = await file.read()
        metadata = {
            "document_id": str(document.id),
            "uploaded_by": created_by,
        }
        content_settings = ContentSettings(content_language="en-US")
        try:
            blob_client = container_client.upload_blob(
                name=filename,
                data=content,
                metadata=metadata,
                content_settings=content_settings,
            )
            if blob_client and blob_client.url:
                document.blob_url = blob_client.url
                document.status = DocumentStatus.UPLOADED
                document = self.document_repo.save(document)
            else:
                raise ServiceUnavailableError("Document failed to upload")
        except Exception:
            self.document_repo.delete(document)
            raise ServiceUnavailableError("Document failed to upload")
        return DocumentPublic.model_validate(document)

    async def delete(self, document_id: uuid.UUID):
        """
        Delete a document record from the database and the Azure Blob Storage
        """
        document = self.document_repo.find_by_id(document_id)
        if not document:
            raise NotFoundError("Document not found")
        if document.status == DocumentStatus.INGESTED:
            raise BadRequestError(
                "Cannot delete an ingested document. Delete the document from the vector store first."
            )
        if document.status == DocumentStatus.UPLOADED:
            container_client: ContainerClient = self.get_container_client(
                document.document_type
            )
            filename = f"{document.document_type.lower()}/{document.filename}"
            container_client.delete_blob(filename)
        self.document_repo.delete(document)

    def get_all(self) -> list[DocumentPublic]:
        """
        Get all documents
        """
        documents = self.document_repo._find_all()
        return [DocumentPublic.model_validate(document) for document in documents]

    def get_by_id(self, document_id: uuid.UUID) -> DocumentPublic:
        """
        Get a document by id
        """
        document = self.document_repo.find_by_id(document_id)
        if not document:
            raise NotFoundError("Document not found")
        return DocumentPublic.model_validate(document)

    async def ingest(self, document_id: uuid.UUID, created_by: str):
        """
        Ingest a document
        """
        document = self.document_repo.find_by_id(document_id)

        # Set status to PROCESSING at the start
        processing_document = document.sqlmodel_update(
            {
                "status": DocumentStatus.PROCESSING,
                "updated_by": created_by,
            }
        )
        self.document_repo.save(processing_document)

        try:
            blob = f"{document.document_type.lower()}/{document.filename}"
            blob_client = self.get_container_client(
                document.document_type
            ).get_blob_client(blob)
            content = blob_client.download_blob().readall()

            vector_store = self.get_vector_store(document.document_type)

            docs = await self.process_file(document.filename, content)
            for doc in docs:
                doc.metadata["document_id"] = str(document.id)
                doc.metadata["source"] = document.blob_url
            vector_store.add_documents(
                docs, ids=[f"{document.id}-{i}" for i in range(len(docs))]
            )

            # Set status to INGESTED on success
            updated_document = document.sqlmodel_update(
                {
                    "status": DocumentStatus.INGESTED,
                    "ingested_at": datetime.now(),
                    "updated_by": created_by,
                }
            )
            self.document_repo.save(updated_document)
            return DocumentPublic.model_validate(updated_document)

        except Exception as e:
            # Set status to FAILED on error
            failed_document = document.sqlmodel_update(
                {
                    "status": DocumentStatus.FAILED,
                    "updated_by": created_by,
                }
            )
            self.document_repo.save(failed_document)
            raise e

    async def remove_index(self, document_id: uuid.UUID):
        """
        Remove the index for a document
        """
        document = self.document_repo.find_by_id(document_id)
        if not document:
            raise NotFoundError("Document not found")
        vector_store: VectorStore = self.get_vector_store(document.document_type)
        retriever = vector_store.as_retriever(
            search_kwargs={"k": 10000, "filter": {"document_id": str(document.id)}}
        )
        docs = retriever.invoke("")
        if len(docs) == 0:
            raise NotFoundError("No documents found to remove")
        vector_store.delete(ids=[doc.id for doc in docs])
        document.status = DocumentStatus.UPLOADED
        document = self.document_repo.save(document)
        return DocumentPublic.model_validate(document)
