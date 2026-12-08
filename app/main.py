from fastapi import FastAPI

from app.routers.health import router as health_router

app = FastAPI(
    title="Omnichannel Inventory Reservation API",
    description="Inventory reservation and fulfilment allocation service.",
    version="0.1.0",
)

app.include_router(health_router)


@app.get("/")
def root() -> dict[str, str]:
    """Basic API information."""
    return {
        "service": "omnichannel-inventory-reservation",
        "status": "running",
        "docs": "/docs",
    }
