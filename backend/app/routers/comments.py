"""
Comment endpoints nested under tickets.
  GET   /tickets/{id}/comments   – list comments for a ticket
  POST  /tickets/{id}/comments   – add comment
  DELETE /tickets/{id}/comments/{comment_id}
"""
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Comment, Ticket
from app.schemas import CommentCreate, CommentResponse

router = APIRouter(prefix="/tickets/{ticket_id}/comments", tags=["comments"])


async def _get_ticket_or_404(ticket_id: uuid.UUID, db: AsyncSession) -> Ticket:
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.get("", response_model=list[CommentResponse])
async def list_comments(ticket_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    await _get_ticket_or_404(ticket_id, db)
    result = await db.execute(
        select(Comment)
        .where(Comment.ticket_id == ticket_id)
        .order_by(Comment.created_at.asc())
    )
    return result.scalars().all()


@router.post("", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
async def add_comment(
    ticket_id: uuid.UUID,
    payload: CommentCreate,
    db: AsyncSession = Depends(get_db),
):
    await _get_ticket_or_404(ticket_id, db)
    comment = Comment(ticket_id=ticket_id, **payload.model_dump())
    db.add(comment)
    await db.flush()
    await db.refresh(comment)
    return comment


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_comment(
    ticket_id: uuid.UUID,
    comment_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Comment).where(Comment.id == comment_id, Comment.ticket_id == ticket_id)
    )
    comment = result.scalar_one_or_none()
    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    await db.delete(comment)
