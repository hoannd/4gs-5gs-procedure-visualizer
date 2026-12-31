"""Errors of the API in the form Problem Details, RFC 9457 (SAD B.7.6)."""

import logging
from collections.abc import Mapping, Sequence
from http import HTTPStatus
from typing import Final

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from psim_core.model.errors import (
    AccessDeniedError,
    ConflictError,
    IdentityError,
    InputDataError,
    NotFoundError,
    PsimError,
    RateLimitError,
    SamePersonError,
    StateError,
    StorageFullError,
    TemporaryError,
)

_LOG: Final = logging.getLogger(__name__)
_MEDIA_TYPE: Final = "application/problem+json"
_STATUS: Final[Mapping[type[PsimError], HTTPStatus]] = {
    # Before InputDataError, because it is one.
    StateError: HTTPStatus.CONFLICT,
    InputDataError: HTTPStatus.UNPROCESSABLE_CONTENT,
    NotFoundError: HTTPStatus.NOT_FOUND,
    ConflictError: HTTPStatus.CONFLICT,
    TemporaryError: HTTPStatus.SERVICE_UNAVAILABLE,
    IdentityError: HTTPStatus.UNAUTHORIZED,
    # After NotFoundError: a hidden trace is both, and its answer is 404.
    AccessDeniedError: HTTPStatus.FORBIDDEN,
    RateLimitError: HTTPStatus.TOO_MANY_REQUESTS,
    StorageFullError: HTTPStatus.INSUFFICIENT_STORAGE,
}
# RFC 9110 asks for it in each answer 401.
_CHALLENGE: Final = {"WWW-Authenticate": "Bearer"}


class FieldProblem(BaseModel):
    """One wrong field of a request. The value stays out."""

    field: str
    reason: str


class Problem(BaseModel):
    """Body of each answer with an error."""

    type: str
    title: str
    status: int
    detail: str
    instance: str
    code: str
    retryable: bool = False
    job_id: int | None = None
    errors: Sequence[FieldProblem] = ()


def find_status(code: str) -> HTTPStatus:
    """Return the status for the error of a job (table B7-7)."""
    if code == SamePersonError.code:
        return HTTPStatus.FORBIDDEN
    for kind, status in _STATUS.items():
        if kind.code == code:
            return status
    return HTTPStatus.INTERNAL_SERVER_ERROR


def build_problem(  # noqa: PLR0913 - the fields of the format
    status: HTTPStatus,
    code: str,
    detail: str,
    instance: str,
    *,
    retryable: bool = False,
    job_id: int | None = None,
    errors: Sequence[FieldProblem] = (),
) -> Problem:
    """Return a problem. Programs read `code`, and people read `detail`."""
    return Problem(
        type=f"/problems/{code}",
        title=status.phrase,
        status=status,
        detail=detail,
        instance=instance,
        code=code,
        retryable=retryable,
        job_id=job_id,
        errors=errors,
    )


def install_handlers(app: FastAPI) -> None:
    """Give each error of the application the same form."""
    app.add_exception_handler(PsimError, _handle_psim_error)
    app.add_exception_handler(RequestValidationError, _handle_validation)
    app.add_exception_handler(HTTPException, _handle_http_error)
    app.add_exception_handler(Exception, _handle_fault)


def _send(
    problem: Problem, headers: Mapping[str, str] | None = None
) -> JSONResponse:
    return JSONResponse(
        problem.model_dump(mode="json"),
        status_code=problem.status,
        headers=headers,
        media_type=_MEDIA_TYPE,
    )


def _handle_psim_error(request: Request, err: Exception) -> JSONResponse:
    for kind, status in _STATUS.items():
        if isinstance(err, kind):
            return _send(
                build_problem(
                    status,
                    err.code,
                    str(err),
                    request.url.path,
                    retryable=err.retry_limit > 0
                    or isinstance(err, RateLimitError),
                ),
                headers=_build_headers(err),
            )
    return _handle_fault(request, err)


def _build_headers(err: PsimError) -> Mapping[str, str] | None:
    if isinstance(err, IdentityError):
        return _CHALLENGE
    if isinstance(err, RateLimitError):
        return {"Retry-After": str(err.wait_seconds)}
    return None


def _handle_validation(request: Request, err: Exception) -> JSONResponse:
    items = err.errors() if isinstance(err, RequestValidationError) else ()
    errors = [
        FieldProblem(
            field=".".join(str(part) for part in item["loc"]),
            reason=item["type"],
        )
        for item in items
    ]
    is_syntax = any(item["type"] == "json_invalid" for item in items)
    status = (
        HTTPStatus.BAD_REQUEST
        if is_syntax
        else HTTPStatus.UNPROCESSABLE_CONTENT
    )
    return _send(
        build_problem(
            status,
            "request.malformed" if is_syntax else "request.invalid",
            "the request does not have the correct form",
            request.url.path,
            errors=errors,
        )
    )


def _handle_http_error(request: Request, err: Exception) -> JSONResponse:
    if not isinstance(err, HTTPException):
        return _handle_fault(request, err)
    status = HTTPStatus(err.status_code)
    code = f"request.{status.name.lower()}"
    return _send(
        build_problem(status, code, str(err.detail), request.url.path),
        headers=err.headers,
    )


def _handle_fault(request: Request, err: Exception) -> JSONResponse:
    _LOG.error("a request has a fault", exc_info=err)
    return _send(
        build_problem(
            HTTPStatus.INTERNAL_SERVER_ERROR,
            PsimError.code,
            "a fault in PSIM, look in the log",
            request.url.path,
        )
    )
