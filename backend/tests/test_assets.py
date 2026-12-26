from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_get_assets():
    response = client.get("/api/v1/assets")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["items"], list)
    assert data["total"] >= 0
    assert data["page"] == 1
    assert data["page_size"] == 20


def test_invalid_page():
    response = client.get(
        "/api/v1/assets",
        params={"page": 0}
    )

    assert response.status_code == 422


def test_invalid_page_size():
    response = client.get(
        "/api/v1/assets",
        params={"page_size": 101}
    )

    assert response.status_code == 422


def test_invalid_sort_column():
    response = client.get(
        "/api/v1/assets",
        params={"sort_by": "password"}
    )

    assert response.status_code == 422


def test_asset_not_found():
    asset_id = "00000000-0000-0000-0000-000000000000"

    response = client.get(
        f"/api/v1/assets/{asset_id}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Asset not found"