"""Simple concurrent reservation smoke test; not the full 5,000-checkout assessment harness."""
import concurrent.futures, uuid, requests
BASE = "http://localhost:8000"
def one(i):
    return requests.post(f"{BASE}/reservations",
        headers={"Idempotency-Key":str(uuid.uuid4())},
        json={"cart_id":f"load-{i}","items":[{"sku":"SKU-001","quantity":1}]}, timeout=15).status_code
if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as pool:
        codes = list(pool.map(one, range(500)))
    print({code: codes.count(code) for code in sorted(set(codes))})
