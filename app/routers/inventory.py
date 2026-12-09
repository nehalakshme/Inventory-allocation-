from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.inventory import InventoryResponse, InventoryAdjustmentRequest, InventoryAdjustmentResponse
from app.services.inventory_service import list_inventory, get_inventory_for_sku, adjust_available_inventory, InventoryNotFoundError, InvalidInventoryAdjustmentError

router = APIRouter(prefix="/inventory", tags=["Inventory"])

@router.get("", response_model=list[InventoryResponse])
def read_inventory(sku: str | None = Query(default=None), db: Session = Depends(get_db)):
    return list_inventory(db, sku)

@router.get("/{sku}", response_model=list[InventoryResponse])
def read_inventory_for_sku(sku: str, db: Session = Depends(get_db)):
    return get_inventory_for_sku(db, sku)

@router.post("/adjust", response_model=InventoryAdjustmentResponse)
def adjust_inventory(request: InventoryAdjustmentRequest, db: Session = Depends(get_db)):
    try:
        inv = adjust_available_inventory(db, request.sku, request.node_id, request.delta)
    except InventoryNotFoundError as exc:
        raise HTTPException(404, str(exc)) from exc
    except InvalidInventoryAdjustmentError as exc:
        raise HTTPException(409, str(exc)) from exc
    return {"message": "Inventory adjusted", "inventory": inv}
