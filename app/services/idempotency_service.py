import hashlib, json
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.idempotency import IdempotencyRecord

class IdempotencyConflict(Exception): pass

def request_hash(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def find_replay(db: Session, key: str, payload: dict):
    record = db.scalar(select(IdempotencyRecord).where(IdempotencyRecord.idempotency_key == key))
    if not record:
        return None
    digest = request_hash(payload)
    if record.request_hash != digest:
        raise IdempotencyConflict("Idempotency-Key was already used with a different request body")
    if record.response_body:
        return json.loads(record.response_body), record.response_status_code or 200
    return {"detail": "Request with this key is still processing"}, 202

def save_response(db: Session, key: str, payload: dict, body: dict, status_code: int = 200):
    record = db.scalar(select(IdempotencyRecord).where(IdempotencyRecord.idempotency_key == key))
    if record is None:
        record = IdempotencyRecord(idempotency_key=key, request_hash=request_hash(payload))
        db.add(record)
    record.status = "COMPLETED"
    record.response_body = json.dumps(body, default=str)
    record.response_status_code = status_code
    db.commit()
