from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.asset_type import AssetType


def get_all_asset_types(db: Session) -> list[AssetType]:

    statement = select(AssetType).order_by(AssetType.id)

    result = db.scalars(statement).all()

    return list(result)