from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import Base, engine
from app import models  # registers model metadata

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Convenient local/demo bootstrap. Production deployments should run Alembic migrations.
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Aptos Omnichannel Inventory Reservation API", version="1.0.0", lifespan=lifespan)

from app.routers.health import router as health_router
from app.routers.inventory import router as inventory_router
from app.routers.reservations import router as reservations_router
from app.routers.admin import router as admin_router

app.include_router(health_router)
app.include_router(inventory_router)
app.include_router(reservations_router)
app.include_router(admin_router)

@app.get("/")
def root():
    return {"service": "aptos-p1-inventory-allocation", "status": "running", "docs": "/docs"}
