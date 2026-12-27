"""separate asset exchange and broker relationships

Revision ID: 11dd1d2cc45e
Revises: f1f295d353a2
Create Date: 2026-12-27 14:56:07.932097

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '11dd1d2cc45e'
down_revision: Union[str, Sequence[str], None] = 'f1f295d353a2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Separate exchange and broker relationships."""

    # 1. Add broker_id column
    op.add_column(
        "assets",
        sa.Column(
            "broker_id",
            sa.Integer(),
            nullable=True
        )
    )

    # 2. Allow exchange to be nullable
    op.alter_column(
        "assets",
        "exchange",
        existing_type=sa.String(length=50),
        nullable=True
    )

    # 3. Validate existing data before migration
    connection = op.get_bind()

    invalid_assets = connection.execute(
        sa.text("""
            SELECT
                a.id,
                a.symbol,
                a.exchange,
                t.code AS asset_type
            FROM assets AS a
            JOIN asset_types AS t
                ON t.id = a.asset_type_id
            LEFT JOIN exchanges AS e
                ON e.code = a.exchange
            LEFT JOIN brokers AS b
                ON b.code = a.exchange
            WHERE
                a.exchange IS NULL
                OR (
                    e.code IS NOT NULL
                    AND b.code IS NOT NULL
                )
                OR (
                    t.code = 'CFD'
                    AND b.code IS NULL
                )
                OR (
                    t.code <> 'CFD'
                    AND e.code IS NULL
                )
        """)
    ).all()

    if invalid_assets:
        raise RuntimeError(
            f"Unmapped assets found: {invalid_assets}"
        )

    # 4. Migrate CFD exchange values to broker_id
    op.execute("""
        UPDATE assets AS a
        SET
            broker_id = b.id,
            exchange = NULL
        FROM brokers AS b, asset_types AS t
        WHERE a.exchange = b.code
          AND a.asset_type_id = t.id
          AND t.code = 'CFD'
    """)

    # 5. Remove old unique constraint
    op.drop_constraint(
        "uq_assets_type_symbol_exchange",
        "assets",
        type_="unique"
    )

    # 6. Create exchange foreign key
    op.create_foreign_key(
        "fk_assets_exchange",
        "assets",
        "exchanges",
        ["exchange"],
        ["code"],
        ondelete="RESTRICT"
    )

    # 7. Create broker foreign key
    op.create_foreign_key(
        "fk_assets_broker",
        "assets",
        "brokers",
        ["broker_id"],
        ["id"],
        ondelete="RESTRICT"
    )

    # 8. Prevent simultaneous exchange and broker
    op.create_check_constraint(
        "ck_assets_exchange_or_broker",
        "assets",
        "exchange IS NULL OR broker_id IS NULL"
    )

    # 9. Unique index for exchange assets
    op.create_index(
        "uq_assets_exchange_symbol",
        "assets",
        ["asset_type_id", "symbol", "exchange"],
        unique=True,
        postgresql_where=sa.text(
            "exchange IS NOT NULL"
        )
    )

    # 10. Unique index for broker assets
    op.create_index(
        "uq_assets_broker_symbol",
        "assets",
        ["asset_type_id", "symbol", "broker_id"],
        unique=True,
        postgresql_where=sa.text(
            "broker_id IS NOT NULL"
        )
    )

    # 11. Unique index for unlisted assets
    op.create_index(
        "uq_assets_unlisted_symbol",
        "assets",
        ["asset_type_id", "symbol"],
        unique=True,
        postgresql_where=sa.text(
            "exchange IS NULL AND broker_id IS NULL"
        )
    )


def downgrade() -> None:
    """Restore original exchange structure."""

    connection = op.get_bind()

    # 1. Check whether existing data can be restored
    incompatible_assets = connection.execute(
        sa.text("""
            SELECT id, symbol
            FROM assets
            WHERE exchange IS NULL
              AND broker_id IS NULL
        """)
    ).all()

    if incompatible_assets:
        raise RuntimeError(
            "Cannot downgrade assets without "
            f"exchange or broker: {incompatible_assets}"
        )

    # 2. Prevent duplicate values after restoration
    duplicates = connection.execute(
        sa.text("""
            SELECT
                a.asset_type_id,
                a.symbol,
                COALESCE(a.exchange, b.code) AS restored_exchange
            FROM assets AS a
            LEFT JOIN brokers AS b
                ON b.id = a.broker_id
            GROUP BY
                a.asset_type_id,
                a.symbol,
                COALESCE(a.exchange, b.code)
            HAVING COUNT(*) > 1
        """)
    ).all()

    if duplicates:
        raise RuntimeError(
            f"Duplicate assets after downgrade: {duplicates}"
        )

    # 3. Drop partial unique indexes
    op.drop_index(
        "uq_assets_unlisted_symbol",
        table_name="assets"
    )

    op.drop_index(
        "uq_assets_broker_symbol",
        table_name="assets"
    )

    op.drop_index(
        "uq_assets_exchange_symbol",
        table_name="assets"
    )

    # 4. Drop check constraint
    op.drop_constraint(
        "ck_assets_exchange_or_broker",
        "assets",
        type_="check"
    )

    # 5. Drop foreign keys
    op.drop_constraint(
        "fk_assets_exchange",
        "assets",
        type_="foreignkey"
    )

    op.drop_constraint(
        "fk_assets_broker",
        "assets",
        type_="foreignkey"
    )

    # 6. Restore original exchange values
    op.execute("""
        UPDATE assets AS a
        SET exchange = b.code
        FROM brokers AS b
        WHERE a.broker_id = b.id
    """)

    # 7. Restore NOT NULL constraint
    op.alter_column(
        "assets",
        "exchange",
        existing_type=sa.String(length=50),
        nullable=False
    )

    # 8. Restore original unique constraint
    op.create_unique_constraint(
        "uq_assets_type_symbol_exchange",
        "assets",
        ["asset_type_id", "symbol", "exchange"]
    )

    # 9. Remove broker_id
    op.drop_column(
        "assets",
        "broker_id"
    )
