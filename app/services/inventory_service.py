from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.inventory import Inventory

class InventoryNotFoundError(Exception): pass
class InvalidInventoryAdjustmentError(Exception): pass

def list_inventory(db: Session, sku: str | None = None):
    stmt = select(Inventory).order_by(Inventory.sku, Inventory.node_id)
    if sku:
        stmt = stmt.where(Inventory.sku == sku)
    return list(db.scalars(stmt).all())

def get_inventory_for_sku(db: Session, sku: str):
    return list(db.scalars(select(Inventory).where(Inventory.sku == sku).order_by(Inventory.node_id)).all())

def adjust_available_inventory(db: Session, sku: str, node_id: int, delta: int):
    stmt = select(Inventory).where(Inventory.sku == sku, Inventory.node_id == node_id).with_for_update()
    inv = db.scalar(stmt)
    if inv is None:
        raise InventoryNotFoundError(f"No inventory for SKU {sku} at node {node_id}")
    if inv.available_quantity + delta < inv.safety_stock_quantity:
        raise InvalidInventoryAdjustmentError("Adjustment would breach safety stock")
    # Treat this endpoint as a stock-count correction: adjust the baseline
    # and available units together so initial = available + reserved + sold.
    if inv.initial_quantity + delta < 0:
        raise InvalidInventoryAdjustmentError("Adjustment would make initial quantity negative")
    inv.available_quantity += delta
    inv.initial_quantity += delta
    db.commit()
    db.refresh(inv)
    return inv
