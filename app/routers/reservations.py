from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.reservation import CreateReservationRequest, ReservationCreatedResponse, CheckoutRequest, CheckoutResponse
from app.services.reservation_service import create_reservation, ReservationError
from app.services.checkout_service import checkout, CheckoutError
from app.services.idempotency_service import find_replay, save_response, IdempotencyConflict
from fastapi.responses import JSONResponse

router = APIRouter(tags=["Reservations and Checkout"])

@router.post("/reservations", response_model=ReservationCreatedResponse)
def reserve(request: CreateReservationRequest, idempotency_key: str = Header(..., alias="Idempotency-Key"), db: Session = Depends(get_db)):
    payload = request.model_dump()
    try:
        replay = find_replay(db, idempotency_key, payload)
        if replay:
            return JSONResponse(status_code=replay[1], content=replay[0])
        reservation = create_reservation(db, request.cart_id, [x.model_dump() for x in request.items])
        body = {"reservation_code": reservation.reservation_code, "status": reservation.status, "expires_at": reservation.expires_at.isoformat()}
        save_response(db, idempotency_key, payload, body, 201)
        return JSONResponse(status_code=201, content=body)
    except IdempotencyConflict as exc:
        raise HTTPException(409, str(exc)) from exc
    except ReservationError as exc:
        raise HTTPException(409, str(exc)) from exc

@router.post("/checkout", response_model=CheckoutResponse)
def checkout_route(request: CheckoutRequest, idempotency_key: str = Header(..., alias="Idempotency-Key"), db: Session = Depends(get_db)):
    payload = request.model_dump()
    try:
        replay = find_replay(db, idempotency_key, payload)
        if replay:
            return JSONResponse(status_code=replay[1], content=replay[0])
        order, payment_status, allocation_count = checkout(db, request.reservation_code)
        body = {"order_code": order.order_code, "status": order.status, "payment_status": payment_status, "allocation_count": allocation_count}
        save_response(db, idempotency_key, payload, body, 200)
        return body
    except IdempotencyConflict as exc:
        raise HTTPException(409, str(exc)) from exc
    except CheckoutError as exc:
        raise HTTPException(409, str(exc)) from exc
