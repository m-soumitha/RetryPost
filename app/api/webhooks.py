import ipaddress
import socket
import secrets
from urllib.parse import urlparse
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.webhook_endpoint import WebhookEndpoint
from app.schemas.webhook import (
    WebhookRegisterRequest,
    WebhookRegisterResponse,
    EventCreateRequest,
    EventResponse,
)
from app.services.webhook_service import register_webhook
from app.services.event_service import create_event


router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


# --------------------------------------------------
# Validate destination URL (basic SSRF protection)
# --------------------------------------------------


def validate_webhook_url(url: str):
    parsed = urlparse(str(url))

    if parsed.scheme not in ("http", "https"):
        raise HTTPException(
            status_code=400,
            detail="Only HTTP and HTTPS URLs are allowed.",
        )

    if not parsed.hostname:
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook hostname.",
        )

    # Allow localhost only for local development/testing
    if parsed.hostname in ("localhost", "127.0.0.1", "::1"):
        return

    try:
        addresses = socket.getaddrinfo(
            parsed.hostname,
            parsed.port or (443 if parsed.scheme == "https" else 80),
        )
    except socket.gaierror:
        raise HTTPException(
            status_code=400,
            detail="Webhook hostname could not be resolved.",
        )

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])

        if not ip.is_global:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Webhook URLs pointing to private or local "
                    "networks are not allowed."
                ),
            )


# --------------------------------------------------
# Register Webhook Endpoint
# --------------------------------------------------

@router.post(
    "/register",
    response_model=WebhookRegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_endpoint(
    request: WebhookRegisterRequest,
    db: Session = Depends(get_db),
):
    validate_webhook_url(str(request.url))

    endpoint = register_webhook(
        db=db,
        name=request.name,
        url=str(request.url),
    )

    return endpoint


# --------------------------------------------------
# Submit Event
# --------------------------------------------------

@router.post(
    "/{endpoint_id}/events",
    response_model=EventResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def submit_event(
    endpoint_id: UUID,
    request: EventCreateRequest,
    db: Session = Depends(get_db),
):
    endpoint = (
        db.query(WebhookEndpoint)
        .filter(WebhookEndpoint.id == endpoint_id)
        .first()
    )

    if not endpoint:
        raise HTTPException(
            status_code=404,
            detail="Webhook endpoint not found.",
        )

    if not endpoint.is_active:
        raise HTTPException(
            status_code=400,
            detail="Webhook endpoint is inactive.",
        )

    try:
        event = create_event(
            db=db,
            endpoint=endpoint,
            event_type=request.event_type,
            payload=request.payload,
            idempotency_key=request.idempotency_key,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        )

    return event
