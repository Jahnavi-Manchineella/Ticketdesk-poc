"""
Integration tests for the Comments API.
"""
import pytest


TICKETS_BASE = "/api/v1/tickets"


async def _create_ticket(client, title="Test ticket"):
    res = await client.post(TICKETS_BASE, json={
        "title": title,
        "description": "desc",
        "created_by": "tester",
    })
    assert res.status_code == 201
    return res.json()["id"]


@pytest.mark.asyncio
async def test_add_comment(client):
    tid = await _create_ticket(client, "Comment test ticket")
    res = await client.post(f"{TICKETS_BASE}/{tid}/comments", json={
        "author": "alice",
        "body": "This is a comment",
    })
    assert res.status_code == 201
    assert res.json()["body"] == "This is a comment"
    assert res.json()["ticket_id"] == tid


@pytest.mark.asyncio
async def test_list_comments(client):
    tid = await _create_ticket(client, "Comment list test")
    await client.post(f"{TICKETS_BASE}/{tid}/comments", json={
        "author": "bob",
        "body": "First comment",
    })
    await client.post(f"{TICKETS_BASE}/{tid}/comments", json={
        "author": "carol",
        "body": "Second comment",
    })
    res = await client.get(f"{TICKETS_BASE}/{tid}/comments")
    assert res.status_code == 200
    assert len(res.json()) == 2


@pytest.mark.asyncio
async def test_comment_on_nonexistent_ticket(client):
    res = await client.post(
        f"{TICKETS_BASE}/00000000-0000-0000-0000-000000000000/comments",
        json={"author": "alice", "body": "text"},
    )
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_delete_comment(client):
    tid = await _create_ticket(client, "Delete comment test")
    comment_res = await client.post(f"{TICKETS_BASE}/{tid}/comments", json={
        "author": "dave",
        "body": "Will be deleted",
    })
    cid = comment_res.json()["id"]

    del_res = await client.delete(f"{TICKETS_BASE}/{tid}/comments/{cid}")
    assert del_res.status_code == 204

    list_res = await client.get(f"{TICKETS_BASE}/{tid}/comments")
    assert all(c["id"] != cid for c in list_res.json())


@pytest.mark.asyncio
async def test_comment_appears_in_ticket_detail(client):
    tid = await _create_ticket(client, "Detail comment test")
    await client.post(f"{TICKETS_BASE}/{tid}/comments", json={
        "author": "eve",
        "body": "Detail comment",
    })
    res = await client.get(f"{TICKETS_BASE}/{tid}")
    assert res.status_code == 200
    comments = res.json()["comments"]
    assert any(c["body"] == "Detail comment" for c in comments)
