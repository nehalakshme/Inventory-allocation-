# Aptos P1 — Omnichannel Inventory Reservation and Allocation

A runnable FastAPI + SQLAlchemy + PostgreSQL implementation scaffold for the Aptos P1 assessment.

## Start locally with Docker

```bash
docker compose up --build
```

API replicas:
- http://localhost:8000/docs
- http://localhost:8001/docs

Both replicas use the same PostgreSQL database.

## Seed demo data

In another terminal:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python harness/seed_demo.py
```

## Main endpoints

- `GET /health`
- `GET /inventory`
- `GET /inventory/{sku}`
- `POST /inventory/adjust`
- `POST /admin/nodes` (demo/bootstrap)
- `POST /admin/inventory` (demo/bootstrap)
- `POST /reservations` (requires `Idempotency-Key`)
- `POST /checkout` (requires `Idempotency-Key`)

Example reservation:

```bash
curl -X POST http://localhost:8000/reservations \\
  -H 'Content-Type: application/json' \\
  -H 'Idempotency-Key: cart-req-001' \\
  -d '{"cart_id":"cart-001","items":[{"sku":"SKU-001","quantity":2}]}'
```

Use the returned `reservation_code` for checkout:

```bash
curl -X POST http://localhost:8000/checkout \\
  -H 'Content-Type: application/json' \\
  -H 'Idempotency-Key: checkout-req-001' \\
  -d '{"reservation_code":"PASTE_RESERVATION_CODE"}'
```

## Expiry worker

Run the expiry worker as a separate process:

```bash
python -m app.workers.expiry_worker
```

It polls every five seconds and releases expired holds.

## Tests

```bash
pip install -r requirements.txt
pytest -q
```


