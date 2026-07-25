import os
os.environ["DATABASE_URL"] = "sqlite:///./test_vehicle_rental.db"
os.environ["SECRET_KEY"] = "test-secret"

from fastapi.testclient import TestClient
from app.main import app
from app.seed import seed


def auth_headers(client: TestClient, email="admin@rental.local"):
    response = client.post("/api/v1/auth/login", json={"email": email, "password": "Demo@123"})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_health_and_rbac_flow():
    seed()
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    headers = auth_headers(client)
    assert client.get("/api/v1/dashboard", headers=headers).status_code == 200
    assert client.get("/api/v1/fleet/vehicles", headers=headers).status_code == 200
    customer_headers = auth_headers(client, "customer@rental.local")
    forbidden = client.get("/api/v1/users", headers=customer_headers)
    assert forbidden.status_code == 403
