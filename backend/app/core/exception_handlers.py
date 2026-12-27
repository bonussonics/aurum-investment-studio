import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from app.core.exceptions import AppError


logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(AppError)
    async def app_error_handler(
        request: Request,
        exc: AppError
    ) -> JSONResponse:

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": exc.message,
                "error_code": exc.error_code
            }
        )

    @app.exception_handler(OperationalError)
    async def database_operational_error_handler(
        request: Request,
        exc: OperationalError
    ) -> JSONResponse:

        logger.error(
            "Database operational error on %s %s",
            request.method,
            request.url.path,
            exc_info=True
        )

        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "detail": "Database temporarily unavailable",
                "error_code": "DATABASE_UNAVAILABLE"
            }
        )

    @app.exception_handler(SQLAlchemyError)
    async def database_error_handler(
        request: Request,
        exc: SQLAlchemyError
    ) -> JSONResponse:

        logger.error(
            "Database error on %s %s",
            request.method,
            request.url.path,
            exc_info=True
        )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "Internal database error",
                "error_code": "DATABASE_ERROR"
            }
        )