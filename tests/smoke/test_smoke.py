"""
Smoke tests – run against the LIVE deployed service after each deployment.

Set SMOKE_BASE_URL to the ALB or CloudFront URL before running:
  export SMOKE_BASE_URL=https://your-cloudfront-domain.cloudfront.net
  pytest tests/smoke/ -v

These tests do NOT use mocks or test databases – they hit the real service.
"""
import os

import httpx
import pytest

BASE_URL = os.environ.get("SMOKE_BASE_URL", "http://localhost:8000")
# Smoke tests time out fast to fail the pipeline quickly
TIMEOUT = 15.0


@pytest.fixture(scope="module")
def http():
    with httpx.Client(base_url=BASE_URL, timeout=TIMEOUT) as client:
        yield client


def test_health_endpoint(http):
    """ALB health check path must return 200 with status=healthy."""
    res = http.get("/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    body = res.json()
    assert body["status"] == "healthy"


def test_api_root(http):
    """Root path returns a JSON response."""
    res = http.get("/")
    assert res.status_code == 200


def test_list_tickets_returns_200(http):
    """Tickets list endpoint is reachable and returns JSON array."""
    res = http.get("/api/v1/tickets")
    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_create_and_get_ticket(http):
    """Full create → fetch roundtrip against the live service."""
    create_res = http.post("/api/v1/tickets", json={
        "title": "Smoke test ticket",
        "description": "Created by automated smoke test – safe to delete",
        "priority": "low",
        "created_by": "smoke-test-bot",
    })
    assert create_res.status_code == 201, f"Create failed: {create_res.text}"
    ticket_id = create_res.json()["id"]

    get_res = http.get(f"/api/v1/tickets/{ticket_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == ticket_id

    # Clean up
    del_res = http.delete(f"/api/v1/tickets/{ticket_id}")
    assert del_res.status_code == 204


def test_nonexistent_ticket_returns_404(http):
    res = http.get("/api/v1/tickets/00000000-0000-0000-0000-000000000000")
    assert res.status_code == 404


def test_invalid_payload_returns_422(http):
    res = http.post("/api/v1/tickets", json={"title": "x"})  # missing required fields
    assert res.status_code == 422
