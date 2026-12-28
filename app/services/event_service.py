from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.webhook_endpoint import WebhookEndpoint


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

    return event