# Design note — Aptos P1

## Service shape
Two stateless FastAPI replicas share PostgreSQL. Inventory rows are the concurrency boundary. A reservation request locks matching SKU inventory rows in ascending node order, checks `available_quantity - safety_stock_quantity`, then atomically moves units from available to reserved. PostgreSQL row locks coordinate both replicas without taking a global inventory-table lock.

## Reservation lifecycle
A reservation is ACTIVE for five minutes by default. Its lines point to the inventory rows whose quantities were held. The expiry worker selects expired ACTIVE reservations with `FOR UPDATE SKIP LOCKED`, restores held quantities to available, and marks the reservation EXPIRED. Checkout confirmation prevents expiry from releasing the same hold twice.

## Checkout and payment
Checkout persists an order and saga record, calls a mock payment provider using a stable idempotency key, and handles SUCCEEDED, DECLINED, and UNKNOWN outcomes. The mock reconciliation operation resolves a stored UNKNOWN result through a provider-lookup-style call. A decline compensates by releasing the reservation. Success converts reserved units to sold units and records allocations.

## Idempotency
Write endpoints require `Idempotency-Key`. The key is associated with a canonical request hash and stored response. Reusing a key with a different payload returns 409; replaying the same completed request returns the stored response.

## Allocation limitation
The current implementation allocates each reservation line from the node where its stock was held. It sorts those nodes deterministically. This preserves stock accounting, but it is not the assessment's required global optimization for minimum shipments then shortest distance. A future version should defer node-level holds or support atomic transfer of holds, then solve the SKU-to-node assignment as a bounded search/optimization problem.

## Recovery and validation limitations
The checkout saga state is persisted, but a complete background saga-recovery state machine, durable external payment simulator, and crash-replay worker are not yet implemented. The included tests are focused functional tests, not the 5,000 concurrent checkout acceptance harness. Run against PostgreSQL for row-lock semantics; SQLite tests are only for basic endpoint behavior.
