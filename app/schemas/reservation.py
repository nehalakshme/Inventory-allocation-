from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ReservationLineRequest(BaseModel):
    sku_id: str = Field(min_length=1, max_length=100)
    quantity: int = Field(gt=0)


class CreateReservationRequest(BaseModel):
    cart_id: str = Field(min_length=1, max_length=100)
    items: list[ReservationLineRequest] = Field(min_length=1)


class ReservationCreatedResponse(BaseModel):
    reservation_id: UUID
    status: str
    expires_at: datetime
