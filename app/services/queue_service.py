
from app.core.redis_client import redis_client

QUEUE_NAME = "retrypost:delivery_queue"


def enqueue_event(event_id: str) -> None:
    """Add an event ID to the Redis delivery queue."""
    redis_client.rpush(QUEUE_NAME, event_id)


def dequeue_event() -> str | None:
    """Remove and return the next event ID from the queue."""
    event_id = redis_client.lpop(QUEUE_NAME)
    return event_id


def get_queue_length() -> int:
    """Return the number of events waiting in the queue."""
    return redis_client.llen(QUEUE_NAME)
