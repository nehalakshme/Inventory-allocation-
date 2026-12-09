def seed(client, qty=10, safety=2):
    node = client.post("/admin/nodes", json={"code":"N1","name":"Node 1","latitude":0,"longitude":0})
    assert node.status_code == 200
    node_id = node.json()["id"]
    stock = client.post("/admin/inventory", json={"sku":"SKU-1","node_id":node_id,"quantity":qty,"safety_stock_quantity":safety})
    assert stock.status_code == 200
    return node_id

def test_inventory_read_and_adjustment_safety(client):
    node_id = seed(client)
    response = client.get("/inventory")
    assert response.status_code == 200
    assert response.json()[0]["available_quantity"] == 10
    rejected = client.post("/inventory/adjust", json={"sku":"SKU-1","node_id":node_id,"delta":-9})
    assert rejected.status_code == 409
    accepted = client.post("/inventory/adjust", json={"sku":"SKU-1","node_id":node_id,"delta":3})
    assert accepted.status_code == 200
    assert accepted.json()["inventory"]["available_quantity"] == 13

def test_reservation_holds_stock_and_replay_is_identical(client):
    seed(client)
    payload = {"cart_id":"CART-1","items":[{"sku":"SKU-1","quantity":4}]}
    headers = {"Idempotency-Key":"reserve-key-1"}
    first = client.post("/reservations", json=payload, headers=headers)
    second = client.post("/reservations", json=payload, headers=headers)
    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json() == second.json()
    inventory = client.get("/inventory").json()[0]
    assert inventory["available_quantity"] == 6
    assert inventory["reserved_quantity"] == 4

def test_reservation_cannot_consume_safety_stock(client):
    seed(client, qty=5, safety=3)
    response = client.post("/reservations", json={
        "cart_id":"CART-2","items":[{"sku":"SKU-1","quantity":3}]
    }, headers={"Idempotency-Key":"reserve-key-2"})
    assert response.status_code == 409
    inventory = client.get("/inventory").json()[0]
    assert inventory["available_quantity"] == 5
    assert inventory["reserved_quantity"] == 0
