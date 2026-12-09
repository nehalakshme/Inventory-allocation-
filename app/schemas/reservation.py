from datetime import datetime
from pydantic import BaseModel, Field

class ReservationLineRequest(BaseModel):
    sku: str = Field(min_length=1, max_length=100)
    quantity: int = Field(gt=0)

class CreateReservationRequest(BaseModel):
    cart_id: str = Field(min_length=1, max_length=100)
    items: list[ReservationLineRequest] = Field(min_length=1)

class ReservationCreatedResponse(BaseModel):
    reservation_code: str
    status: str
    expires_at: datetime

class CheckoutRequest(BaseModel):
    reservation_code: str = Field(min_length=1, max_length=64)

class CheckoutResponse(BaseModel):
    order_code: str
    status: str
    payment_status: str
    allocation_count: int
