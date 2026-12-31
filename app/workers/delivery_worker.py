
import hashlib
import hmac
import json
import logging

import httpx
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.services.queue_service import dequeue_event
from app.models.event import Event
from app.models.webhook_endpoint import WebhookEndpoint

from app.core.logging_config import configure_logging

configure_logging()

logger = logging.getLogger(__name__)


def generate_signature(payload: dict, secret: str) -> str:
    """Generate HMAC-SHA256 signature for webhook payload."""
    payload_bytes = json.dumps(
        payload,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")

    signature = hmac.new(
        secret.encode("utf-8"),
        payload_bytes,
        hashlib.sha256,
    ).hexdigest()

    return signature


def deliver_event(event_id: str, db: Session) -> None:
    """Fetch event and endpoint, then deliver webhook."""

    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        logger.error("Event %s not found in database", event_id)
        return

    endpoint = (
        db.query(WebhookEndpoint)
        .filter(WebhookEndpoint.id == event.endpoint_id)
        .first()
    )

    if not endpoint:
        logger.error("Endpoint for event %s not found", event_id)
        event.status = "failed"
        db.commit()
        return

    if not endpoint.is_active:
        logger.warning("Endpoint %s is inactive", endpoint.id)
        event.status = "failed"
        db.commit()
        return

    event.attempt_count += 1
    db.commit()

    headers = {
        "Content-Type": "application/json",
        "X-RetryPost-Event-ID": str(event.id),
        "X-RetryPost-Event-Type": event.event_type,
        "X-RetryPost-Signature": generate_signature(
            event.payload,
            endpoint.secret,
        ),
    }

    body = {
        "id": str(event.id),
        "event_type": event.event_type,
        "payload": event.payload,
    }

    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.post(
                endpoint.url,
                json=body,
                headers=headers,
            )

        if 200 <= response.status_code < 300:
            event.status = "delivered"
            logger.info(
                "Event %s delivered successfully with status %s",
                event.id,
                response.status_code,
            )
        else:
            event.status = "failed"
            logger.warning(
                "Event %s delivery failed with HTTP %s",
                event.id,
                response.status_code,
            )

        db.commit()

    except httpx.HTTPError:
        event.status = "failed"
        db.commit()
        logger.exception("HTTP delivery failed for event %s", event.id)


def run_worker() -> None:
    """Continuously consume event IDs from Redis."""

    logger.info("RetryPost delivery worker started")

    while True:
        event_id = dequeue_event()

        if not event_id:
            continue

        db = SessionLocal()

        try:
            deliver_event(event_id, db)
        except Exception:
            logger.exception("Unexpected worker error for event %s", event_id)
        finally:
            db.close()


if __name__ == "__main__":
    run_worker()
