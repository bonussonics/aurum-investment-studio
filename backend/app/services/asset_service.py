from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.asset import Asset
from app.models.asset_type import AssetType
from app.schemas.asset import AssetCreate, AssetResponse


class AssetTypeNotFoundError(Exception):
    pass


class DuplicateAssetError(Exception):
    pass


def create_asset(
    db: Session,
    data: AssetCreate
) -> AssetResponse:

    try:
        with db.begin():

            asset_type = db.get(
                AssetType,
                data.asset_type_id
            )

            if asset_type is None:
                raise AssetTypeNotFoundError()

            asset = Asset(
                **data.model_dump()
            )

            db.add(asset)

            db.flush()

            db.refresh(asset)

            response = AssetResponse.model_validate(asset)

        return response

    except IntegrityError as exc:

        constraint = getattr(
            getattr(exc.orig, "diag", None),
            "constraint_name",
            None
        )

        if constraint == "uq_assets_type_symbol_exchange":
            raise DuplicateAssetError() from exc

        if getattr(exc.orig, "sqlstate", None) == "23503":
            raise AssetTypeNotFoundError() from exc

        raise