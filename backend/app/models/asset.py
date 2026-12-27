import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Asset(Base):
    __tablename__ = "assets"

    __table_args__ = (
        UniqueConstraint(
            "asset_type_id",
            "symbol",
            "exchange",
            name="uq_assets_type_symbol_exchange"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    asset_type_id: Mapped[int] = mapped_column(
        ForeignKey("asset_types.id", ondelete="RESTRICT"),
        nullable=False
    )

    symbol: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
    String(3),
    ForeignKey(
        "currencies.code",
        name="fk_assets_currency",
        ondelete="RESTRICT"
    ),
    nullable=False
    )

    exchange: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    unit: Mapped[str] = mapped_column(
    String(30),
    ForeignKey(
        "asset_units.code",
        name="fk_assets_unit",
        ondelete="RESTRICT"
    ),
    nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=true(),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )