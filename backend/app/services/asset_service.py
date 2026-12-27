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

from app.models.exchange import Exchange
from app.models.broker import Broker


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
class InvalidExchangeError(Exception):
    pass
class InvalidBrokerError(Exception):
    pass
class InvalidAssetMarketError(Exception):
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
    
def validate_asset_market(
    db: Session,
    asset_type: AssetType,
    exchange: str | None,
    broker_id: int | None
) -> None:

    asset_type_code = asset_type.code

    # 1. Prevent simultaneous exchange and broker
    if exchange is not None and broker_id is not None:
        raise InvalidAssetMarketError(
            "Exchange and broker cannot be specified together"
        )

    # 2. Validate exchange
    exchange_record = None

    if exchange is not None:
        exchange_record = db.get(
            Exchange,
            exchange
        )

        if (
            exchange_record is None
            or not exchange_record.is_active
        ):
            raise InvalidExchangeError(
                "Exchange does not exist or is inactive"
            )

    # 3. Validate broker
    if broker_id is not None:
        broker = db.get(
            Broker,
            broker_id
        )

        if broker is None or not broker.is_active:
            raise InvalidBrokerError(
                "Broker does not exist or is inactive"
            )

    # 4. Validate CFD
    if asset_type_code == "CFD":
        if broker_id is None:
            raise InvalidAssetMarketError(
                "CFD requires a broker"
            )

        return

    # 5. Only CFD can specify a broker
    if broker_id is not None:
        raise InvalidAssetMarketError(
            "Broker is only allowed for CFD assets"
        )

    # 6. Exchange required asset types
    exchange_required_types = {
        "TH_STOCK",
        "US_STOCK",
        "ETF"
    }

    if (
        asset_type_code in exchange_required_types
        and exchange_record is None
    ):
        raise InvalidAssetMarketError(
            f"{asset_type_code} requires an exchange"
        )

    # 7. Validate Thai stock exchange
    if (
        asset_type_code == "TH_STOCK"
        and exchange_record is not None
        and exchange_record.country_code != "TH"
    ):
        raise InvalidAssetMarketError(
            "Thai stocks require a Thai exchange"
        )

    # 8. Validate US stock exchange
    if (
        asset_type_code == "US_STOCK"
        and exchange_record is not None
        and exchange_record.country_code != "US"
    ):
        raise InvalidAssetMarketError(
            "US stocks require a US exchange"
        )

    # 9. Physical Thai gold
    if (
        asset_type_code == "THAI_GOLD"
        and exchange is not None
    ):
        raise InvalidAssetMarketError(
            "Thai physical gold cannot have an exchange"
        )

def create_asset(
    db: Session,
    data: AssetCreate
) -> AssetResponse:

    try:
        with db.begin():

            # Validate asset type
            asset_type = db.get(
                AssetType,
                data.asset_type_id
            )

            if asset_type is None:
                raise AssetTypeNotFoundError()

            # Validate currency and unit
            validate_asset_master_data(
                db=db,
                currency=data.currency,
                unit=data.unit
            )

            # Validate exchange and broker
            validate_asset_market(
                db=db,
                asset_type=asset_type,
                exchange=data.exchange,
                broker_id=data.broker_id
            )

            # Create asset
            asset = Asset(
                **data.model_dump()
            )

            db.add(asset)
            db.flush()
            db.refresh(asset)

            response = AssetResponse.model_validate(
                asset
            )

        return response

    except IntegrityError as exc:
        handle_asset_integrity_error(exc)
        raise
    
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

            # Resolve effective asset type
            asset_type_id = update_data.get(
                "asset_type_id",
                asset.asset_type_id
            )

            asset_type = db.get(
                AssetType,
                asset_type_id
            )

            if asset_type is None:
                raise AssetTypeNotFoundError()

            # Resolve effective exchange and broker
            exchange = update_data.get(
                "exchange",
                asset.exchange
            )

            broker_id = update_data.get(
                "broker_id",
                asset.broker_id
            )

            # Validate currency and unit
            validate_asset_master_data(
                db=db,
                currency=update_data.get("currency"),
                unit=update_data.get("unit")
            )

            # Validate final market configuration
            validate_asset_market(
                db=db,
                asset_type=asset_type,
                exchange=exchange,
                broker_id=broker_id
            )

            # Apply changes
            for field, value in update_data.items():
                setattr(asset, field, value)

            db.flush()
            db.refresh(asset)

            response = AssetResponse.model_validate(
                asset
            )

        return response

    except IntegrityError as exc:
        handle_asset_integrity_error(exc)
        raise
    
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

    constraint_name = getattr(
        getattr(exc.orig, "diag", None),
        "constraint_name",
        None
    )

    duplicate_indexes = {
        "uq_assets_exchange_symbol",
        "uq_assets_broker_symbol",
        "uq_assets_unlisted_symbol"
    }

    if constraint_name in duplicate_indexes:
        raise DuplicateAssetError() from exc

    if constraint_name == "assets_asset_type_id_fkey":
        raise AssetTypeNotFoundError() from exc

    if constraint_name == "fk_assets_currency":
        raise InvalidCurrencyError() from exc

    if constraint_name == "fk_assets_unit":
        raise InvalidAssetUnitError() from exc

    if constraint_name == "fk_assets_exchange":
        raise InvalidExchangeError(
            "Exchange does not exist"
        ) from exc

    if constraint_name == "fk_assets_broker":
        raise InvalidBrokerError(
            "Broker does not exist"
        ) from exc

    if constraint_name == "ck_assets_exchange_or_broker":
        raise InvalidAssetMarketError(
            "Exchange and broker cannot be specified together"
        ) from exc

    raise exc