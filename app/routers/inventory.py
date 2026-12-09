from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.inventory import (
    InventoryAdjustmentRequest,
    InventoryAdjustmentResponse,
    InventoryResponse,
)
from app.services.inventory_service import (
    InventoryNotFoundError,
    InvalidInventoryAdjustmentError,
    adjust_available_inventory,
    get_inventory_for_sku,
    list_inventory,
)

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("", response_model=list[InventoryResponse])
def read_inventory(
    sku: str | None = Query(default=None, min_length=1, max_length=100),
    db: Session = Depends(get_db),
):
    return list_inventory(db, sku)


@router.get("/{sku}", response_model=list[InventoryResponse])
def read_inventory_for_sku(sku: str, db: Session = Depends(get_db)):
    return get_inventory_for_sku(db, sku)


@router.post(
    "/adjust",
    response_model=InventoryAdjustmentResponse,
    status_code=status.HTTP_200_OK,
)
def adjust_inventory(
    request: InventoryAdjustmentRequest,
    db: Session = Depends(get_db),
):
    try:
        updated = adjust_available_inventory(
            db=db,
            sku=request.sku,
            node_id=request.node_id,
            delta=request.delta,
        )
    except InventoryNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InvalidInventoryAdjustmentError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return {
        "message": "Inventory adjusted successfully.",
        "inventory": updated,
    }
