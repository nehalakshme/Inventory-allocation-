import time
from app.database import SessionLocal
from app.services.reservation_service import expire_reservations

def run(poll_seconds: int = 5):
    while True:
        db = SessionLocal()
        try:
            expire_reservations(db)
        finally:
            db.close()
        time.sleep(poll_seconds)

if __name__ == "__main__":
    run()
