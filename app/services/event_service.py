
import logging

from redis.exceptions import RedisError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.webhook_endpoint import WebhookEndpoint
from app.services.queue_service import enqueue_event

logger = logging.getLogger(__name__)


def create_event(
    db: Session,
    endpoint: WebhookEndpoint,
    event_type: str,
    payload: dict,
    idempotency_key: str | None = None,
) -> Event:

    if idempotency_key:
        existing_event = (
            db.query(Event)
            .filter(Event.idempotency_key == idempotency_key)
            .first()
        )

        if existing_event:
            if existing_event.endpoint_id != endpoint.id:
                raise ValueError(
                    "Idempotency key has already been used for another endpoint."
                )

            # Requeue an existing pending event if requested again.
            if existing_event.status == "pending":
                try:
                    enqueue_event(str(existing_event.id))
                except RedisError:
                    logger.exception(
                        "Failed to enqueue existing event %s",
                        existing_event.id,
                    )

            return existing_event

    event = Event(
        endpoint_id=endpoint.id,
        event_type=event_type,
        payload=payload,
        status="pending",
        attempt_count=0,
        idempotency_key=idempotency_key,
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    # PostgreSQL is the source of truth.
    # If Redis is unavailable, the event remains safely stored in DB.
    try:
        enqueue_event(str(event.id))
        logger.info("Event %s added to Redis queue", event.id)
    except RedisError:
        logger.exception("Failed to enqueue event %s", event.id)

    return event
