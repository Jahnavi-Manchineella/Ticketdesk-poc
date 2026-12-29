"""
Pydantic v2 schemas for request validation and response serialisation.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


# ── Ticket ────────────────────────────────────────────────────────────────────

TicketStatus = Literal["open", "in_progress", "resolved", "closed"]
TicketPriority = Literal["low", "medium", "high", "critical"]


class TicketCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=1)
    priority: TicketPriority = "medium"
    created_by: str = Field(..., min_length=1, max_length=255)
    assigned_to: Optional[str] = Field(None, max_length=255)


class TicketUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    description: Optional[str] = None
    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    assigned_to: Optional[str] = Field(None, max_length=255)


class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str
    status: TicketStatus
    priority: TicketPriority
    created_by: str
    assigned_to: Optional[str]
    created_at: datetime
    updated_at: datetime


class TicketDetail(TicketResponse):
    comments: list[CommentResponse] = []
    attachments: list[AttachmentResponse] = []


# ── Comment ───────────────────────────────────────────────────────────────────

class CommentCreate(BaseModel):
    author: str = Field(..., min_length=1, max_length=255)
    body: str = Field(..., min_length=1)


class CommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: uuid.UUID
    author: str
    body: str
    created_at: datetime


# ── Attachment ────────────────────────────────────────────────────────────────

class AttachmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: uuid.UUID
    filename: str
    s3_key: str
    content_type: Optional[str]
    size_bytes: Optional[int]
    uploaded_by: str
    created_at: datetime


class PresignedUploadResponse(BaseModel):
    upload_url: str
    s3_key: str
    expires_in: int


# ── Health ────────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    environment: str
    version: str


# Resolve forward refs
TicketDetail.model_rebuild()
