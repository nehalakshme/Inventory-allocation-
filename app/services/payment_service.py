import random
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.config import settings
from app.models.payment import Payment

def charge_payment(db: Session, order_id: int, idempotency_key: str):
    existing = db.scalar(select(Payment).where(Payment.idempotency_key == idempotency_key))
    if existing:
        return existing.status
    roll = random.random()
    if roll < settings.payment_decline_rate:
        status = "DECLINED"
    elif roll < settings.payment_decline_rate + settings.payment_unknown_rate:
        status = "UNKNOWN"
    else:
        status = "SUCCEEDED"
    payment = Payment(order_id=order_id, amount_minor=0, currency="INR",
                      status=status, provider_reference=f"mock-{idempotency_key}",
                      idempotency_key=idempotency_key)
    db.add(payment)
    db.commit()
    return status

def reconcile_payment(db: Session, idempotency_key: str):
    # Mock provider lookup: the persisted provider result is authoritative.
    payment = db.scalar(select(Payment).where(Payment.idempotency_key == idempotency_key))
    if not payment:
        return "UNKNOWN"
    if payment.status == "UNKNOWN":
        # Mock reconciliation resolves the previously unknown outcome as success.
        payment.status = "SUCCEEDED"
        db.commit()
    return payment.status
