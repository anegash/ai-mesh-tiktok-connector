import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from src.tiktok_api_connector.app import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def mock_token():
    return "test-bearer-token"


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "tiktok-api-connector"}


@patch("src.tiktok_api_connector.app.settings.mesh_bearer_secret", "test-secret")
def test_advertisers_endpoint(client):
    headers = {"Authorization": "Bearer test-secret"}
    payload = {
        "credentials": {
            "access_token": "test-token"
        }
    }
    
    with patch("src.tiktok_api_connector.app.tiktok_client.get_advertisers") as mock_get:
        mock_get.return_value = []
        response = client.post("/advertisers", json=payload, headers=headers)
        assert response.status_code == 200
        assert response.json() == []


@patch("src.tiktok_api_connector.app.settings.mesh_bearer_secret", "test-secret")
def test_campaigns_endpoint(client):
    headers = {"Authorization": "Bearer test-secret"}
    payload = {
        "credentials": {
            "access_token": "test-token",
            "advertiser_id": "test-advertiser"
        }
    }
    
    with patch("src.tiktok_api_connector.app.tiktok_client.get_campaigns") as mock_get:
        mock_get.return_value = []
        response = client.post("/campaigns", json=payload, headers=headers)
        assert response.status_code == 200
        assert response.json() == []


def test_unauthorized_request(client):
    payload = {"credentials": {"access_token": "test-token"}}
    response = client.post("/advertisers", json=payload)
    assert response.status_code == 403