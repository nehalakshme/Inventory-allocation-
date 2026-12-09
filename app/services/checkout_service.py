from uuid import uuid4
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.order import Order, OrderAllocation
from app.models.reservation import Reservation
from app.models.saga import CheckoutSaga
from app.models.inventory import Inventory
from app.services.reservation_service import release_reservation
from app.services.payment_service import charge_payment, reconcile_payment
from app.services.allocation_service import allocate_reservation

class CheckoutError(Exception): pass

def checkout(db: Session, reservation_code: str):
    reservation = db.scalar(select(Reservation).where(
        Reservation.reservation_code == reservation_code
    ).with_for_update())
    if not reservation:
        raise CheckoutError("Reservation not found")
    if reservation.status != "ACTIVE":
        raise CheckoutError(f"Reservation is not active ({reservation.status})")
    order = Order(order_code=str(uuid4()), reservation_id=reservation.id, status="PAYMENT_PENDING")
    db.add(order)
    db.flush()
    saga = CheckoutSaga(order_id=order.id, state="RUNNING", current_step="PAYMENT")
    db.add(saga)
    db.commit()
    payment_key = f"order-{order.order_code}"
    payment_status = charge_payment(db, order.id, payment_key)
    if payment_status == "UNKNOWN":
        payment_status = reconcile_payment(db, payment_key)
    if payment_status == "DECLINED":
        reservation = db.scalar(select(Reservation).where(Reservation.id == reservation.id))
        release_reservation(db, reservation, "RELEASED")
        order.status = "PAYMENT_DECLINED"
        saga.state, saga.current_step = "COMPENSATED", "DONE"
        db.commit()
        raise CheckoutError("Payment declined; reservation released")
    # Confirm reservation only after payment succeeds.
    reservation.status = "CONFIRMED"
    allocations = allocate_reservation(db, reservation.id)
    for item in allocations:
        inv = db.scalar(select(Inventory).where(Inventory.id == item["inventory_id"]).with_for_update())
        if inv is None or inv.reserved_quantity < item["quantity"]:
            raise CheckoutError("Held inventory is inconsistent; manual recovery required")
        inv.reserved_quantity -= item["quantity"]
        inv.sold_quantity += item["quantity"]
        db.add(OrderAllocation(order_id=order.id, **item))
    order.status = "CONFIRMED"
    saga.state, saga.current_step = "COMPLETED", "DONE"
    db.commit()
    return order, payment_status, len(allocations)
