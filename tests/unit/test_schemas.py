"""
Unit tests for Pydantic schemas – no DB or HTTP required.
"""
import pytest
from pydantic import ValidationError

from app.schemas import (
    CommentCreate,
    TicketCreate,
    TicketUpdate,
)


class TestTicketCreate:
    def test_valid_payload(self):
        t = TicketCreate(
            title="Cannot login",
            description="The login button is broken",
            priority="high",
            created_by="alice",
        )
        assert t.title == "Cannot login"
        assert t.priority == "high"
        assert t.assigned_to is None

    def test_default_priority_is_medium(self):
        t = TicketCreate(title="Bug", description="desc", created_by="bob")
        assert t.priority == "medium"

    def test_title_too_short_raises(self):
        with pytest.raises(ValidationError):
            TicketCreate(title="ab", description="desc", created_by="bob")

    def test_title_too_long_raises(self):
        with pytest.raises(ValidationError):
            TicketCreate(title="x" * 256, description="desc", created_by="bob")

    def test_invalid_priority_raises(self):
        with pytest.raises(ValidationError):
            TicketCreate(
                title="Valid title",
                description="desc",
                priority="urgent",    # not in enum
                created_by="bob",
            )

    def test_empty_description_raises(self):
        with pytest.raises(ValidationError):
            TicketCreate(title="Valid title", description="", created_by="bob")

    def test_empty_created_by_raises(self):
        with pytest.raises(ValidationError):
            TicketCreate(title="Valid title", description="desc", created_by="")


class TestTicketUpdate:
    def test_all_fields_optional(self):
        u = TicketUpdate()
        assert u.model_dump(exclude_unset=True) == {}

    def test_partial_update(self):
        u = TicketUpdate(status="resolved")
        data = u.model_dump(exclude_unset=True)
        assert data == {"status": "resolved"}

    def test_invalid_status_raises(self):
        with pytest.raises(ValidationError):
            TicketUpdate(status="deleted")


class TestCommentCreate:
    def test_valid_comment(self):
        c = CommentCreate(author="alice", body="Looks good")
        assert c.author == "alice"

    def test_empty_body_raises(self):
        with pytest.raises(ValidationError):
            CommentCreate(author="alice", body="")

    def test_empty_author_raises(self):
        with pytest.raises(ValidationError):
            CommentCreate(author="", body="text")
