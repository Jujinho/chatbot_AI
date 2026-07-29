# app/errors/handlers.py
import logging
import uuid

from azure.core.exceptions import AzureError
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import IntegrityError

from .exceptions import AppError
from .models import ErrorDetail, ErrorResponse

log = logging.getLogger("app.errors")


def _trace_id() -> str:
    return uuid.uuid4().hex[:12]


def error_response(
    status_code: int, code: str, message: str, trace_id: str, target: str | None = None
) -> JSONResponse:
    body = ErrorResponse(
        error=ErrorDetail(code=code, message=message, target=target, trace_id=trace_id)
    )
    return JSONResponse(status_code=status_code, content=body.model_dump())


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        tid = _trace_id()
        log.warning(
            f"[{tid}] {exc.code} {exc.message} target={exc.target} path={request.url.path}"
        )
        return error_response(exc.status_code, exc.code, exc.message, tid, exc.target)

    @app.exception_handler(PydanticValidationError)
    async def handle_pydantic_validation(
        request: Request, exc: PydanticValidationError
    ) -> JSONResponse:
        tid = _trace_id()
        log.debug(f"[{tid}] pydantic validation failed on {request.url.path}: {exc}")
        errors = []
        targets = []
        for error in exc.errors():
            errors.append(f"{error['msg']}")
            targets.append(error["loc"][0])
            log.warning(f"[{tid}] {error['loc'][0]}: {error['msg']}")
        message = "\n".join(errors)
        target = ", ".join(targets)
        return error_response(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "validation_error",
            message,
            tid,
            target,
        )

    @app.exception_handler(IntegrityError)
    async def handle_integrity_error(
        request: Request, exc: IntegrityError
    ) -> JSONResponse:
        tid = _trace_id()
        log.error(f"[{tid}] DB integrity error on {request.url.path}: {exc}")
        # map common DB conflicts (e.g., duplicate email) to ConflictError
        return error_response(
            status.HTTP_409_CONFLICT, "conflict", "Resource already exists.", tid
        )

    @app.exception_handler(AzureError)
    async def handle_azure_error(request: Request, exc: AzureError) -> JSONResponse:
        tid = _trace_id()
        log.error(f"[{tid}] Azure error on {request.url.path}: {exc}")
        args = exc.args[0].split("\n")
        code = args[-1].split("ErrorCode:")[1].strip()
        message = args[0]

        return error_response(status.HTTP_400_BAD_REQUEST, code, message, tid)

    # Fallback
    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
        tid = _trace_id()
        log.exception(f"[{tid}] Unhandled error on {request.url.path}: {exc}")
        return error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "internal_error",
            "Something went wrong.",
            tid,
        )
