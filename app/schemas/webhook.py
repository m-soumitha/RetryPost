from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime
from uuid import UUID
from typing import Any


# Webhook Registration Request
class WebhookRegisterRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    url: HttpUrl


# Webhook Registration Response
class WebhookRegisterResponse(BaseModel):
    id: UUID
    name: str
    url: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# Event Submission Request
class EventCreateRequest(BaseModel):
    event_type: str = Field(..., min_length=1, max_length=100)
    payload: dict[str, Any]
    idempotency_key: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
    )


# Event Submission Response
class EventResponse(BaseModel):
    id: UUID
    endpoint_id: UUID
    event_type: str
    payload: dict[str, Any]
    status: str
    attempt_count: int
    idempotency_key: str | None
    created_at: datetime

    model_config = {"from_attributes": True}