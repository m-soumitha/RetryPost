import secrets

from sqlalchemy.orm import Session

from app.models.webhook_endpoint import WebhookEndpoint


def register_webhook(db: Session, name: str, url: str) -> WebhookEndpoint:
    endpoint = WebhookEndpoint(
        name=name,
        url=url,
        secret=secrets.token_urlsafe(32),
        is_active=True,
    )

    db.add(endpoint)
    db.commit()
    db.refresh(endpoint)

    return endpoint