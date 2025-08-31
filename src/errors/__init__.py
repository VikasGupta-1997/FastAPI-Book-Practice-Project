# src/errors/__init__.py
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from src.errors.base import (
    ResourceNotFound, 
    InvalidCredentials, InsufficientPermission,
    ExpiredToken, DuplicateResource, DatabaseError,ServerError, RequestTimeout,
    UnauthorizedAccess, ServiceUnavailable, InvalidInput,UserNotExists, BadRequest
)
import logging

logger = logging.getLogger("uvicorn.error") 

# ✅ Central registry for errors
ERROR_REGISTRY = {
    ResourceNotFound: {"status": status.HTTP_404_NOT_FOUND, "code": "RESOURCE_NOT_FOUND"},
    InvalidCredentials: {"status": status.HTTP_401_UNAUTHORIZED, "code": "INVALID_CREDENTIALS"},
    InsufficientPermission: {"status": status.HTTP_403_FORBIDDEN, "code": "INSUFFICIENT_PERMISSION"},
    ExpiredToken: {"status": status.HTTP_401_UNAUTHORIZED, "code": "TOKEN_EXPIRED"},
    DatabaseError: {"status": status.HTTP_500_INTERNAL_SERVER_ERROR, "code": "DATABASE_ERROR"},
    DuplicateResource: {"status": status.HTTP_409_CONFLICT, "code": "DUPLICATE_RESOURCE"},
    ServerError: {"status": status.HTTP_500_INTERNAL_SERVER_ERROR, "code": "INTERNAL_SERVER_ERROR"},
    RequestTimeout: {"status": status.HTTP_408_REQUEST_TIMEOUT, "code": "REQUEST_TIMEOUT"},
    UnauthorizedAccess: {"status": status.HTTP_401_UNAUTHORIZED, "code": "UNAUTHORIZED"},
    ServiceUnavailable: {"status": status.HTTP_503_SERVICE_UNAVAILABLE, "code": "SERVICE_UNAVAILABLE"},
    InvalidInput: {"status": status.HTTP_422_UNPROCESSABLE_ENTITY, "code": "INVALID_INPUT"},
    UserNotExists: {"status": status.HTTP_401_UNAUTHORIZED, "code": "USER_NOT_EXISTS"},
    BadRequest: {"status": status.HTTP_400_BAD_REQUEST, "code": "BAD_REQUEST"}
}

SAFE_MESSAGES = {
    ServerError: "Unexpected server error. Please try again.",
}

def register_errors(app: FastAPI):
    """Attach all custom exception handlers to FastAPI app"""

    def make_handler(status_code: int, error_code: str):
        async def handler(request: Request, exc: Exception):
            logger.error(f"[{error_code}] {exc}", exc_info=True)  # logs stack trace
            message = SAFE_MESSAGES.get(type(exc), str(exc))
            return JSONResponse(
                status_code=status_code,
                content={
                    "error": error_code,
                    "message": message,
                },
            )
        return handler

    for exc_class, config in ERROR_REGISTRY.items():
        app.add_exception_handler(
            exc_class,
            make_handler(config["status"], config["code"])
        )
