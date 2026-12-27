from pydantic import BaseModel, HttpUrl, Field
from uuid import UUID
from datetime import datetime


class WebhookRegisterRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    url: HttpUrl


class WebhookRegisterResponse(BaseModel):
    id: UUID
    name: str
    url: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}