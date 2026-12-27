from typing import Literal
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
    status,
)
from sqlalchemy.orm import Session

from app.db.session import get_db

from app.schemas.asset import (
    AssetCreate,
    AssetResponse,
    AssetListResponse,
    AssetUpdate,
)

from app.services.asset_service import (
    AssetTypeNotFoundError,
    DuplicateAssetError,
    AssetNotFoundError,
    create_asset,
    get_assets,
    get_asset_by_id,
    AssetInactiveError,
    update_asset,
    set_asset_active_status,
    InvalidCurrencyError,
    InvalidAssetUnitError,
    InvalidExchangeError,
    InvalidBrokerError,
    InvalidAssetMarketError,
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
        409: {"description": "Asset already exists"},
        422: {
            "description": (
                "Invalid currency, unit, exchange, "
                "broker or asset market configuration"
            )
        }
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
    except InvalidCurrencyError as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid or inactive currency"
        ) from exc

    except InvalidAssetUnitError as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid or inactive asset unit"
        ) from exc
        
    except (
        InvalidExchangeError,
        InvalidBrokerError,
        InvalidAssetMarketError
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc)
        ) from exc
        
@router.get(
    "",
    response_model=AssetListResponse,
    summary="Get assets with pagination and filters"
)
def list_assets(
    db: Session = Depends(get_db),

    page: int = Query(
        default=1,
        ge=1
    ),

    page_size: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    search: str | None = Query(
        default=None,
        max_length=150
    ),

    asset_type_id: int | None = Query(
        default=None,
        gt=0
    ),

    currency: str | None = Query(
        default=None,
        pattern=r"^[a-zA-Z]{3}$"
    ),

    is_active: bool | None = Query(
        default=True
    ),

    sort_by: Literal[
        "symbol",
        "name",
        "currency",
        "created_at",
        "updated_at"
    ] = "created_at",

    order: Literal["asc", "desc"] = "desc"
):
    return get_assets(
        db=db,
        page=page,
        page_size=page_size,
        search=search,
        asset_type_id=asset_type_id,
        currency=currency,
        is_active=is_active,
        sort_by=sort_by,
        order=order
    )
    
@router.get(
    "/{asset_id}",
    response_model=AssetResponse,
    summary="Get asset by ID",
    responses={
        404: {"description": "Asset not found"}
    }
)
def read_asset(
    asset_id: UUID,
    db: Session = Depends(get_db)
):
    try:
        return get_asset_by_id(db, asset_id)

    except AssetNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        ) from exc
        
@router.patch(
    "/{asset_id}",
    response_model=AssetResponse,
    summary="Update an existing asset",
    responses={
        404: {"description": "Asset or asset type not found"},
        409: {"description": "Duplicate or inactive asset"},
        422: {
            "description": (
                "Invalid currency, unit, exchange, "
                "broker or asset market configuration"
            )
        }
    }
)
def modify_asset(
    asset_id: UUID,
    data: AssetUpdate,
    db: Session = Depends(get_db)
):
    try:
        return update_asset(db, asset_id, data)

    except AssetNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        ) from exc

    except AssetTypeNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="Asset type not found"
        ) from exc

    except DuplicateAssetError as exc:
        raise HTTPException(
            status_code=409,
            detail="Asset already exists"
        ) from exc

    except AssetInactiveError as exc:
        raise HTTPException(
            status_code=409,
            detail="Restore asset before updating"
        ) from exc
        
    except InvalidCurrencyError as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid or inactive currency"
        ) from exc

    except InvalidAssetUnitError as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid or inactive asset unit"
        ) from exc
        
    except (
        InvalidExchangeError,
        InvalidBrokerError,
        InvalidAssetMarketError
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc)
        ) from exc
        
@router.delete(
    "/{asset_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deactivate an asset"
)
def delete_asset(
    asset_id: UUID,
    db: Session = Depends(get_db)
):
    try:
        set_asset_active_status(
            db,
            asset_id,
            False
        )

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    except AssetNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        ) from exc
        
@router.patch(
    "/{asset_id}/restore",
    response_model=AssetResponse,
    summary="Restore an inactive asset"
)
def restore_asset(
    asset_id: UUID,
    db: Session = Depends(get_db)
):
    try:
        return set_asset_active_status(
            db,
            asset_id,
            True
        )

    except AssetNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        ) from exc
    