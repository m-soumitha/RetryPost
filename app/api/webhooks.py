import ipaddress
import socket
import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from urllib.parse import urlparse

from app.core.database import get_db
from app.schemas.webhook import (
    WebhookRegisterRequest,
    WebhookRegisterResponse,
)
from app.services.webhook_service import register_webhook

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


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
                detail="Webhook URLs pointing to private or local networks are not allowed.",
            )


@router.post(
    "/register",
    response_model=WebhookRegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_webhook(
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