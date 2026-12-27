from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.asset_types import router as asset_types_router
from app.api.assets import router as assets_router
from app.core.exception_handlers import (
    register_exception_handlers
)

app = FastAPI(
    title="Aurum Investment Studio API",
    description="Investment portfolio and market intelligence platform",
    version="0.1.0"
)

register_exception_handlers(app)

app.include_router(
    asset_types_router,
    prefix="/api/v1"
)

app.include_router(
    assets_router,
    prefix="/api/v1"
)


@app.get("/health/db", tags=["Health"])
def database_health_check(
    db: Session = Depends(get_db)
):
    try:
        result = db.execute(
            text("SELECT current_database()")
        ).scalar_one()

        return {
            "status": "ok",
            "database": result,
            "connection": "connected"
        }

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        ) from exc