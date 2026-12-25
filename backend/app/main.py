from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.session import get_db


app = FastAPI(
    title="Aurum Investment Studio API",
    description="Investment portfolio and market intelligence platform",
    version="0.1.0"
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