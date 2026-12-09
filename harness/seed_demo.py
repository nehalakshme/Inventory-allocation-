import requests
BASE = "http://localhost:8000"
node = requests.post(f"{BASE}/admin/nodes", json={"code":"STORE-001","name":"Chennai Store","latitude":13.08,"longitude":80.27}).json()
requests.post(f"{BASE}/admin/inventory", json={"sku":"SKU-001","node_id":node["id"],"quantity":1000,"safety_stock_quantity":10})
print("Demo data created:", node)
