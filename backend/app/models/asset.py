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
    CheckConstraint,
    Index,
    Integer,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Asset(Base):
    __tablename__ = "assets"

    __table_args__ = (
    CheckConstraint(
        "exchange IS NULL OR broker_id IS NULL",
        name="ck_assets_exchange_or_broker"
    ),

    Index(
        "uq_assets_exchange_symbol",
        "asset_type_id",
        "symbol",
        "exchange",
        unique=True,
        postgresql_where=text(
            "exchange IS NOT NULL"
        )
    ),

    Index(
        "uq_assets_broker_symbol",
        "asset_type_id",
        "symbol",
        "broker_id",
        unique=True,
        postgresql_where=text(
            "broker_id IS NOT NULL"
        )
    ),

    Index(
        "uq_assets_unlisted_symbol",
        "asset_type_id",
        "symbol",
        unique=True,
        postgresql_where=text(
            "exchange IS NULL AND broker_id IS NULL"
        )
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

    exchange: Mapped[str | None] = mapped_column(
    String(50),
    ForeignKey(
        "exchanges.code",
        name="fk_assets_exchange",
        ondelete="RESTRICT"
    ),
    nullable=True
    )
    
    broker_id: Mapped[int | None] = mapped_column(
    Integer,
    ForeignKey(
        "brokers.id",
        name="fk_assets_broker",
        ondelete="RESTRICT"
    ),
    nullable=True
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