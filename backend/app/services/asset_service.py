from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.asset import Asset
from app.models.asset_type import AssetType
from app.schemas.asset import (
    AssetCreate,
    AssetResponse,
    AssetListResponse,
    AssetUpdate,
)

from math import ceil
from uuid import UUID

from sqlalchemy import func, or_, select

from app.schemas.asset import AssetListResponse

from app.models.currency import Currency
from app.models.asset_unit import AssetUnit


class AssetTypeNotFoundError(Exception):
    pass

class DuplicateAssetError(Exception):
    pass

class AssetNotFoundError(Exception):
    pass

class AssetInactiveError(Exception):
    pass

class InvalidCurrencyError(Exception):
    pass
class InvalidAssetUnitError(Exception):
    pass



def validate_asset_master_data(
    db: Session,
    currency: str | None = None,
    unit: str | None = None
) -> None:

    if currency is not None:

        currency_record = db.get(
            Currency,
            currency
        )

        if currency_record is None or not currency_record.is_active:
            raise InvalidCurrencyError()

    if unit is not None:

        unit_record = db.get(
            AssetUnit,
            unit
        )

        if unit_record is None or not unit_record.is_active:
            raise InvalidAssetUnitError()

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
            
            validate_asset_master_data(
                db=db,
                currency=data.currency,
                unit=data.unit
            )

            asset = Asset(
                **data.model_dump()
            )

            db.add(asset)

            db.flush()

            db.refresh(asset)

            response = AssetResponse.model_validate(asset)

        return response

    except IntegrityError as exc:
        handle_asset_integrity_error(exc)

        # constraint = getattr(
        #     getattr(exc.orig, "diag", None),
        #     "constraint_name",
        #     None
        # )

        # if constraint == "uq_assets_type_symbol_exchange":
        #     raise DuplicateAssetError() from exc

        # if getattr(exc.orig, "sqlstate", None) == "23503":
        #     raise AssetTypeNotFoundError() from exc

        # raise
    
def get_assets(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    search: str | None = None,
    asset_type_id: int | None = None,
    currency: str | None = None,
    is_active: bool | None = True,
    sort_by: str = "created_at",
    order: str = "desc"
) -> AssetListResponse:

    statement = select(Asset)

    # 1. Search
    if search and search.strip():
        keyword = search.strip()

        statement = statement.where(
            or_(
                Asset.symbol.icontains(keyword, autoescape=True),
                Asset.name.icontains(keyword, autoescape=True)
            )
        )

    # 2. Filter by Asset Type
    if asset_type_id is not None:
        statement = statement.where(
            Asset.asset_type_id == asset_type_id
        )

    # 3. Filter by Currency
    if currency:
        statement = statement.where(
            Asset.currency == currency.upper()
        )

    # 4. Filter by Status
    if is_active is not None:
        statement = statement.where(
            Asset.is_active.is_(is_active)
        )

    # 5. Count total records
    count_statement = select(
        func.count()
    ).select_from(statement.subquery())

    total = db.execute(
        count_statement
    ).scalar_one()

    # 6. Sorting
    sort_columns = {
        "symbol": Asset.symbol,
        "name": Asset.name,
        "currency": Asset.currency,
        "created_at": Asset.created_at,
        "updated_at": Asset.updated_at,
    }

    sort_column = sort_columns[sort_by]

    if order == "asc":
        statement = statement.order_by(
            sort_column.asc(),
            Asset.id.asc()
        )
    else:
        statement = statement.order_by(
            sort_column.desc(),
            Asset.id.asc()
        )

    # 7. Pagination
    offset = (page - 1) * page_size

    statement = statement.offset(offset).limit(page_size)

    # 8. Execute query
    assets = db.scalars(statement).all()

    # 9. Return response
    return AssetListResponse(
        items=[
            AssetResponse.model_validate(asset)
            for asset in assets
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=ceil(total / page_size)
    )
    
def get_asset_by_id(
    db: Session,
    asset_id: UUID
) -> Asset:

    asset = db.get(Asset, asset_id)

    if asset is None:
        raise AssetNotFoundError()

    return asset

def update_asset(
    db: Session,
    asset_id: UUID,
    data: AssetUpdate
) -> AssetResponse:

    try:
        with db.begin():

            asset = db.get(
                Asset,
                asset_id,
                with_for_update=True
            )

            if asset is None:
                raise AssetNotFoundError()

            if not asset.is_active:
                raise AssetInactiveError()

            update_data = data.model_dump(
                exclude_unset=True
            )
            
            validate_asset_master_data(
                db=db,
                currency=update_data.get("currency"),
                unit=update_data.get("unit")
            )

            if "asset_type_id" in update_data:

                asset_type = db.get(
                    AssetType,
                    update_data["asset_type_id"]
                )

                if asset_type is None:
                    raise AssetTypeNotFoundError()

            for field, value in update_data.items():
                setattr(asset, field, value)

            db.flush()
            db.refresh(asset)

            response = AssetResponse.model_validate(asset)

        return response

    except IntegrityError as exc:
        
        handle_asset_integrity_error(exc)


        # constraint = getattr(
        #     getattr(exc.orig, "diag", None),
        #     "constraint_name",
        #     None
        # )

        # if constraint == "uq_assets_type_symbol_exchange":
        #     raise DuplicateAssetError() from exc

        # if getattr(exc.orig, "sqlstate", None) == "23503":
        #     raise AssetTypeNotFoundError() from exc

        # raise
    
def set_asset_active_status(
    db: Session,
    asset_id: UUID,
    is_active: bool
) -> AssetResponse:

    with db.begin():

        asset = db.get(
            Asset,
            asset_id,
            with_for_update=True
        )

        if asset is None:
            raise AssetNotFoundError()

        asset.is_active = is_active

        db.flush()
        db.refresh(asset)

        response = AssetResponse.model_validate(asset)

    return response

def handle_asset_integrity_error(
    exc: IntegrityError
) -> None:

    constraint = getattr(
        getattr(exc.orig, "diag", None),
        "constraint_name",
        None
    )

    if constraint == "uq_assets_type_symbol_exchange":
        raise DuplicateAssetError() from exc

    if constraint == "assets_asset_type_id_fkey":
        raise AssetTypeNotFoundError() from exc

    if constraint == "fk_assets_currency":
        raise InvalidCurrencyError() from exc

    if constraint == "fk_assets_unit":
        raise InvalidAssetUnitError() from exc

    raise exc