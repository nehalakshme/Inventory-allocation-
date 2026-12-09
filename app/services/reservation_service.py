from datetime import datetime, timedelta, timezone
from uuid import uuid4
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.config import settings
from app.models.inventory import Inventory
from app.models.reservation import Reservation, ReservationLine

class ReservationError(Exception): pass

def create_reservation(db: Session, cart_id: str, items: list[dict]):
    # Merge duplicate SKUs before touching stock.
    requested = {}
    for item in items:
        requested[item["sku"]] = requested.get(item["sku"], 0) + item["quantity"]
    reservation = Reservation(
        reservation_code=str(uuid4()),
        cart_id=cart_id,
        status="ACTIVE",
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=settings.reservation_ttl_seconds),
    )
    db.add(reservation)
    db.flush()
    try:
        for sku in sorted(requested):
            remaining = requested[sku]
            rows = list(db.scalars(
                select(Inventory).where(Inventory.sku == sku)
                .order_by(Inventory.node_id).with_for_update()
            ).all())
            # Allocate holds across nodes without consuming safety stock.
            for inv in rows:
                can_hold = max(0, inv.available_quantity - inv.safety_stock_quantity)
                take = min(can_hold, remaining)
                if take:
                    inv.available_quantity -= take
                    inv.reserved_quantity += take
                    db.add(ReservationLine(
                        reservation_id=reservation.id, sku=sku,
                        quantity=take, inventory_id=inv.id
                    ))
                    remaining -= take
                if remaining == 0:
                    break
            if remaining:
                raise ReservationError(f"Insufficient reservable stock for SKU {sku}")
        db.commit()
        db.refresh(reservation)
        return reservation
    except Exception:
        db.rollback()
        raise

def release_reservation(db: Session, reservation: Reservation, new_status: str):
    if reservation.status != "ACTIVE":
        return False
    for line in reservation.lines:
        inv = db.scalar(select(Inventory).where(Inventory.id == line.inventory_id).with_for_update())
        if inv:
            inv.reserved_quantity -= line.quantity
            inv.available_quantity += line.quantity
    reservation.status = new_status
    db.commit()
    return True

def expire_reservations(db: Session):
    now = datetime.now(timezone.utc)
    expired = list(db.scalars(
        select(Reservation).where(Reservation.status == "ACTIVE", Reservation.expires_at <= now)
        .with_for_update(skip_locked=True)
    ).all())
    count = 0
    for reservation in expired:
        if release_reservation(db, reservation, "EXPIRED"):
            count += 1
    return count
