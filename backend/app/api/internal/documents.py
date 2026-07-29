import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, File, Form, UploadFile
from starlette.responses import Response
from starlette.status import HTTP_202_ACCEPTED

from app.api.deps import AdminDep, DocumentServiceDep
from app.errors.exceptions import BadRequestError, ForbiddenError
from app.models.document import DocumentStatus, DocumentType
from app.models.user import UserRole
from app.payload.response.document import DocumentPublic
from app.payload.response.shared import Message

router = APIRouter()


@router.get("")
def get_documents(
    document_service: DocumentServiceDep,
    current_admin: AdminDep,
):
    if current_admin.role != UserRole.ADMIN:
        raise ForbiddenError(message="User is not an admin")
    documents = document_service.get_all()
    return documents


@router.get("/{document_id}")
def get_document(
    document_service: DocumentServiceDep,
    document_id: uuid.UUID,
    current_admin: AdminDep,
):
    if current_admin.role != UserRole.ADMIN:
        raise ForbiddenError(message="User is not an admin")
    document = document_service.get_by_id(document_id)
    return document


@router.delete("/{document_id}")
async def delete_document(
    document_service: DocumentServiceDep,
    document_id: uuid.UUID,
    current_admin: AdminDep,
):
    if current_admin.role != UserRole.ADMIN:
        raise ForbiddenError(message="User is not an admin")
    await document_service.delete(document_id)
    return Message(message=f"Document {document_id} deleted successfully")


@router.post("/{document_id}/ingest", status_code=HTTP_202_ACCEPTED)
async def ingest_document(
    document_service: DocumentServiceDep,
    document_id: uuid.UUID,
    current_admin: AdminDep,
    background_tasks: BackgroundTasks,
):
    document = document_service.get_by_id(document_id)

    # Check if document is already processed or processing
    if document.status == DocumentStatus.INGESTED:
        return Message(message=f"Document {document.filename} is already ingested")
    elif document.status == DocumentStatus.PROCESSING:
        return Response(
            status_code=HTTP_202_ACCEPTED,
            content=f"Document {document.filename} is currently being processed",
        )
    elif document.status != DocumentStatus.UPLOADED:
        raise BadRequestError("Document is not uploaded or cannot be ingested")

    # Start background processing
    background_tasks.add_task(
        document_service.ingest, document_id, str(current_admin.email)
    )

    return Response(
        status_code=HTTP_202_ACCEPTED,
        content=f"Document {document.filename} ingestion started",
        # background=background_tasks,
    )


@router.post("")
async def upload_document(
    document_service: DocumentServiceDep,
    file: Annotated[UploadFile, File()],
    document_type: Annotated[DocumentType, Form()],
    current_admin: AdminDep,
) -> DocumentPublic:
    document = await document_service.upload(
        file, document_type, str(current_admin.email)
    )
    return document


@router.get("/{document_id}/status")
def get_document_status(
    document_service: DocumentServiceDep,
    document_id: uuid.UUID,
    current_admin: AdminDep,
):
    """Get the current status of a document"""
    if current_admin.role != UserRole.ADMIN:
        raise ForbiddenError(message="User is not an admin")
    document = document_service.get_by_id(document_id)
    return {
        "document_id": str(document_id),
        "filename": document.filename,
        "status": document.status,
        "ingested_at": document.ingested_at,
        "updated_by": document.updated_by,
    }


@router.post("/{document_id}/remove-index")
async def remove_index(
    document_service: DocumentServiceDep,
    document_id: uuid.UUID,
    current_admin: AdminDep,
):
    if current_admin.role != UserRole.ADMIN:
        raise ForbiddenError(message="User is not an admin")
    await document_service.remove_index(document_id)
    return Message(message=f"Document {document_id} index removed successfully")
