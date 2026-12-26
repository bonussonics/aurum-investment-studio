from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.asset_type import AssetTypeResponse
from app.services.asset_type_service import get_all_asset_types


router = APIRouter(
    prefix="/asset-types",
    tags=["Asset Types"]
)


@router.get(
    "",
    response_model=list[AssetTypeResponse],
    summary="Get all asset types"
)
def get_asset_types(
    db: Session = Depends(get_db)
):
    return get_all_asset_types(db)