from sqlalchemy import Boolean, String, true
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AssetUnit(Base):
    __tablename__ = "asset_units"

    code: Mapped[str] = mapped_column(
        String(30),
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=true(),
        nullable=False
    )