def test_checkout_creates_order_and_converts_reserved_to_sold(client, monkeypatch):
    from app.services import payment_service
    monkeypatch.setattr(payment_service.random, "random", lambda: 0.99)
    node = client.post("/admin/nodes", json={"code":"N1","name":"Node 1"}).json()
    client.post("/admin/inventory", json={"sku":"SKU-1","node_id":node["id"],"quantity":10,"safety_stock_quantity":1})
    reservation = client.post("/reservations", json={
        "cart_id":"C1","items":[{"sku":"SKU-1","quantity":3}]
    }, headers={"Idempotency-Key":"r-1"}).json()
    result = client.post("/checkout", json={"reservation_code":reservation["reservation_code"]},
                         headers={"Idempotency-Key":"c-1"})
    assert result.status_code == 200
    assert result.json()["status"] == "CONFIRMED"
    inventory = client.get("/inventory").json()[0]
    assert inventory["reserved_quantity"] == 0
    assert inventory["sold_quantity"] == 3
