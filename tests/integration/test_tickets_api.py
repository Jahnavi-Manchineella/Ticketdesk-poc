"""
Integration tests for the Tickets API.
Uses the shared `client` fixture (FastAPI + SQLite in-memory).
"""
import pytest


BASE = "/api/v1/tickets"


@pytest.mark.asyncio
async def test_create_ticket(client):
    res = await client.post(BASE, json={
        "title": "Printer not working",
        "description": "The printer on floor 2 is offline",
        "priority": "high",
        "created_by": "alice",
    })
    assert res.status_code == 201
    body = res.json()
    assert body["title"] == "Printer not working"
    assert body["status"] == "open"
    assert body["priority"] == "high"
    assert "id" in body


@pytest.mark.asyncio
async def test_list_tickets(client):
    # Create one first
    await client.post(BASE, json={
        "title": "List test ticket",
        "description": "desc",
        "created_by": "bob",
    })
    res = await client.get(BASE)
    assert res.status_code == 200
    assert isinstance(res.json(), list)
    assert len(res.json()) >= 1


@pytest.mark.asyncio
async def test_get_ticket_by_id(client):
    create_res = await client.post(BASE, json={
        "title": "Get by ID test",
        "description": "desc",
        "created_by": "carol",
    })
    ticket_id = create_res.json()["id"]

    res = await client.get(f"{BASE}/{ticket_id}")
    assert res.status_code == 200
    assert res.json()["id"] == ticket_id
    assert "comments" in res.json()
    assert "attachments" in res.json()


@pytest.mark.asyncio
async def test_get_nonexistent_ticket_returns_404(client):
    res = await client.get(f"{BASE}/00000000-0000-0000-0000-000000000000")
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_update_ticket_status(client):
    create_res = await client.post(BASE, json={
        "title": "Update status test",
        "description": "desc",
        "created_by": "dave",
    })
    ticket_id = create_res.json()["id"]

    res = await client.patch(f"{BASE}/{ticket_id}", json={"status": "in_progress"})
    assert res.status_code == 200
    assert res.json()["status"] == "in_progress"


@pytest.mark.asyncio
async def test_update_ticket_partial_fields(client):
    create_res = await client.post(BASE, json={
        "title": "Partial update test",
        "description": "desc",
        "created_by": "eve",
    })
    ticket_id = create_res.json()["id"]

    res = await client.patch(f"{BASE}/{ticket_id}", json={
        "assigned_to": "frank",
        "priority": "critical",
    })
    assert res.status_code == 200
    assert res.json()["assigned_to"] == "frank"
    assert res.json()["priority"] == "critical"


@pytest.mark.asyncio
async def test_delete_ticket(client):
    create_res = await client.post(BASE, json={
        "title": "Delete test",
        "description": "desc",
        "created_by": "grace",
    })
    ticket_id = create_res.json()["id"]

    del_res = await client.delete(f"{BASE}/{ticket_id}")
    assert del_res.status_code == 204

    get_res = await client.get(f"{BASE}/{ticket_id}")
    assert get_res.status_code == 404


@pytest.mark.asyncio
async def test_create_ticket_missing_required_fields(client):
    res = await client.post(BASE, json={"title": "No description"})
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_ticket_survives_roundtrip(client):
    """Create → fetch → update → fetch again. Proves data persists."""
    created = await client.post(BASE, json={
        "title": "Roundtrip test",
        "description": "Full roundtrip",
        "priority": "low",
        "created_by": "heidi",
        "assigned_to": "ivan",
    })
    assert created.status_code == 201
    tid = created.json()["id"]

    fetched = await client.get(f"{BASE}/{tid}")
    assert fetched.json()["title"] == "Roundtrip test"
    assert fetched.json()["assigned_to"] == "ivan"

    updated = await client.patch(f"{BASE}/{tid}", json={"status": "resolved"})
    assert updated.json()["status"] == "resolved"

    final = await client.get(f"{BASE}/{tid}")
    assert final.json()["status"] == "resolved"
