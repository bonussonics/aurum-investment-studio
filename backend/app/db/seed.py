from sqlalchemy.dialects.postgresql import insert

from app.db.session import SessionLocal
from app.models.asset_type import AssetType


ASSET_TYPES = [
    {"code": "TH_STOCK", "name": "Thai Stock"},
    {"code": "US_STOCK", "name": "US Stock"},
    {"code": "ETF", "name": "Exchange-Traded Fund"},
    {"code": "MUTUAL_FUND", "name": "Mutual Fund"},
    {"code": "GOLD_SPOT", "name": "Gold Spot"},
    {"code": "THAI_GOLD", "name": "Thai Physical Gold"},
    {"code": "CFD", "name": "Contract for Difference"},
]


def seed_asset_types():
    with SessionLocal.begin() as db:
        statement = insert(AssetType).values(ASSET_TYPES)

        statement = statement.on_conflict_do_nothing(
            index_elements=["code"]
        )

        db.execute(statement)

    print("Asset types seeded successfully.")


if __name__ == "__main__":
    seed_asset_types()