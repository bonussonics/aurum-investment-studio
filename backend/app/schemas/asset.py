from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from app.models.exchange import Exchange
from app.models.broker import Broker

class AssetCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    asset_type_id: int = Field(gt=0)

    symbol: str = Field(
        min_length=1,
        max_length=30
    )

    name: str = Field(
        min_length=1,
        max_length=150
    )

    currency: str = Field(
        pattern=r"^[A-Z]{3}$"
    )

    exchange: str | None = Field(
    default=None,
    min_length=1,
    max_length=50
    )

    broker_id: int | None = Field(
    default=None,
    gt=0
    )

    unit: str = Field(
        min_length=1,
        max_length=30
    )

    @field_validator(
        "symbol",
        "currency",
        "exchange",
        "unit",
        mode="before"
    )
    @classmethod
    def normalize_uppercase(cls, value):
        if isinstance(value, str):
            return value.strip().upper()

        return value


class AssetResponse(BaseModel):

    id: UUID
    asset_type_id: int
    symbol: str
    name: str
    currency: str
    exchange: str | None
    broker_id: int | None
    unit: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

class AssetListResponse(BaseModel):
    items: list[AssetResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    
    
class AssetUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    asset_type_id: int | None = Field(
        default=None,
        gt=0
    )

    symbol: str | None = Field(
        default=None,
        min_length=1,
        max_length=30
    )

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150
    )

    currency: str | None = Field(
        default=None,
        pattern=r"^[A-Z]{3}$"
    )

    exchange: str | None = Field(
    default=None,
    min_length=1,
    max_length=50
    )

    broker_id: int | None = Field(
    default=None,
    gt=0
    )

    unit: str | None = Field(
        default=None,
        min_length=1,
        max_length=30
    )

    @field_validator(
        "symbol",
        "currency",
        "exchange",
        "unit",
        mode="before"
    )
    @classmethod
    def normalize_uppercase(cls, value):
        if isinstance(value, str):
            return value.strip().upper()

        return value

    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:
            raise ValueError(
                "At least one field must be provided"
            )

        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(
                    f"{field} cannot be null"
                )

        return self