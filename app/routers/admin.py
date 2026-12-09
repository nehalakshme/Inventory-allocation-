from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.fulfillment_node import FulfillmentNode
from app.models.inventory import Inventory

router = APIRouter(prefix="/admin", tags=["Demo setup"])

class NodeInput(BaseModel):
    code: str
    name: str
    node_type: str = "STORE"
    latitude: float = 0
    longitude: float = 0

class StockInput(BaseModel):
    sku: str = Field(min_length=1)
    node_id: int
    quantity: int = Field(ge=0)
    safety_stock_quantity: int = Field(default=0, ge=0)

@router.post("/nodes")
def create_node(body: NodeInput, db: Session = Depends(get_db)):
    node = FulfillmentNode(**body.model_dump())
    db.add(node)
    try:
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(409, "Node code already exists or data is invalid") from exc
    db.refresh(node)
    return {"id": node.id, "code": node.code}

@router.post("/inventory")
def seed_inventory(body: StockInput, db: Session = Depends(get_db)):
    if db.get(FulfillmentNode, body.node_id) is None:
        raise HTTPException(404, "Fulfilment node not found")
    inv = Inventory(sku=body.sku, node_id=body.node_id, initial_quantity=body.quantity,
                    available_quantity=body.quantity, reserved_quantity=0, sold_quantity=0,
                    safety_stock_quantity=body.safety_stock_quantity)
    db.add(inv)
    try:
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(409, "Inventory row already exists or data is invalid") from exc
    db.refresh(inv)
    return {"id": inv.id, "sku": inv.sku, "node_id": inv.node_id}
