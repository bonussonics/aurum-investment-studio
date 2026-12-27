class AppError(Exception):
    """Base exception for application business errors."""

    status_code: int = 400
    error_code: str = "APPLICATION_ERROR"
    default_message: str = "Application error"

    def __init__(
        self,
        message: str | None = None
    ):
        self.message = message or self.default_message

        super().__init__(self.message)


class AssetNotFoundError(AppError):
    status_code = 404
    error_code = "ASSET_NOT_FOUND"
    default_message = "Asset not found"


class AssetTypeNotFoundError(AppError):
    status_code = 404
    error_code = "ASSET_TYPE_NOT_FOUND"
    default_message = "Asset type not found"


class DuplicateAssetError(AppError):
    status_code = 409
    error_code = "DUPLICATE_ASSET"
    default_message = "Asset already exists"


class AssetInactiveError(AppError):
    status_code = 409
    error_code = "ASSET_INACTIVE"
    default_message = "Restore asset before updating"


class InvalidCurrencyError(AppError):
    status_code = 422
    error_code = "INVALID_CURRENCY"
    default_message = "Invalid or inactive currency"


class InvalidAssetUnitError(AppError):
    status_code = 422
    error_code = "INVALID_ASSET_UNIT"
    default_message = "Invalid or inactive asset unit"


class InvalidExchangeError(AppError):
    status_code = 422
    error_code = "INVALID_EXCHANGE"
    default_message = "Exchange does not exist or is inactive"


class InvalidBrokerError(AppError):
    status_code = 422
    error_code = "INVALID_BROKER"
    default_message = "Broker does not exist or is inactive"


class InvalidAssetMarketError(AppError):
    status_code = 422
    error_code = "INVALID_ASSET_MARKET"
    default_message = "Invalid asset market configuration"