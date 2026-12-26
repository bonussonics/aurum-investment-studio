from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.asset import AssetCreate, AssetResponse
from app.services.asset_service import (
    AssetTypeNotFoundError,
    DuplicateAssetError,
    create_asset,
)


router = APIRouter(
    prefix="/assets",
    tags=["Assets"]
)


@router.post(
    "",
    response_model=AssetResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new asset",
    responses={
        404: {"description": "Asset type not found"},
        409: {"description": "Asset already exists"}
    }
)
def create_new_asset(
    data: AssetCreate,
    db: Session = Depends(get_db)
):

    try:
        return create_asset(db, data)

    except AssetTypeNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset type not found"
        ) from exc

    except DuplicateAssetError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Asset already exists"
        ) from exc