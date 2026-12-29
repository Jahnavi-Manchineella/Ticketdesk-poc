"""
Attachment endpoints.
  POST /tickets/{id}/attachments/presign   – get presigned upload URL
  GET  /tickets/{id}/attachments           – list attachments for ticket
  POST /tickets/{id}/attachments/confirm   – record attachment after S3 upload
"""
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.models import Attachment, Ticket
from app.s3 import generate_presigned_put
from app.schemas import AttachmentResponse, PresignedUploadResponse

router = APIRouter(prefix="/tickets/{ticket_id}/attachments", tags=["attachments"])
settings = get_settings()


async def _get_ticket_or_404(ticket_id: uuid.UUID, db: AsyncSession) -> Ticket:
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.post("/presign", response_model=PresignedUploadResponse)
async def presign_upload(
    ticket_id: uuid.UUID,
    filename: str,
    content_type: str = "application/octet-stream",
    db: AsyncSession = Depends(get_db),
):
    """Return a presigned PUT URL so the browser uploads directly to S3."""
    await _get_ticket_or_404(ticket_id, db)
    s3_key = f"{settings.s3_upload_prefix}{ticket_id}/{uuid.uuid4()}_{filename}"
    url = generate_presigned_put(s3_key, content_type, settings.s3_presigned_expiry)
    return PresignedUploadResponse(
        upload_url=url,
        s3_key=s3_key,
        expires_in=settings.s3_presigned_expiry,
    )


@router.post("/confirm", response_model=AttachmentResponse, status_code=status.HTTP_201_CREATED)
async def confirm_upload(
    ticket_id: uuid.UUID,
    s3_key: str,
    filename: str,
    uploaded_by: str,
    content_type: str = "application/octet-stream",
    size_bytes: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """Call this after a successful browser PUT to record the attachment."""
    await _get_ticket_or_404(ticket_id, db)
    attachment = Attachment(
        ticket_id=ticket_id,
        filename=filename,
        s3_key=s3_key,
        content_type=content_type,
        size_bytes=size_bytes,
        uploaded_by=uploaded_by,
    )
    db.add(attachment)
    await db.flush()
    await db.refresh(attachment)
    return attachment


@router.get("", response_model=list[AttachmentResponse])
async def list_attachments(ticket_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    await _get_ticket_or_404(ticket_id, db)
    result = await db.execute(
        select(Attachment)
        .where(Attachment.ticket_id == ticket_id)
        .order_by(Attachment.created_at.asc())
    )
    return result.scalars().all()
