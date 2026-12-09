from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.inventory import Inventory


class InventoryNotFoundError(Exception):
    pass


class InvalidInventoryAdjustmentError(Exception):
    pass


def list_inventory(db: Session, sku: str | None = None) -> list[Inventory]:
    statement = select(Inventory).order_by(Inventory.sku, Inventory.node_id)
    if sku:
        statement = statement.where(Inventory.sku == sku)
    return list(db.scalars(statement).all())


def get_inventory_for_sku(db: Session, sku: str) -> list[Inventory]:
    statement = (
        select(Inventory)
        .where(Inventory.sku == sku)
        .order_by(Inventory.node_id)
    )
    return list(db.scalars(statement).all())


def adjust_available_inventory(
    db: Session, sku: str, node_id: int, delta: int
) -> Inventory:
    # Lock the selected row so concurrent adjustments to this SKU/node
    # are serialized by the database.
    statement = (
        select(Inventory)
        .where(Inventory.sku == sku, Inventory.node_id == node_id)
        .with_for_update()
    )
    inventory = db.scalar(statement)

    if inventory is None:
        raise InventoryNotFoundError(
            f"No inventory exists for SKU '{sku}' at node {node_id}."
        )

    new_available = inventory.available_quantity + delta
    minimum_available = inventory.safety_stock_quantity

    if new_available < minimum_available:
        raise InvalidInventoryAdjustmentError(
            "Adjustment rejected: available quantity cannot fall below "
            f"the safety-stock threshold ({minimum_available})."
        )

    inventory.available_quantity = new_available
    try:
        db.commit()
        db.refresh(inventory)
    except Exception:
        db.rollback()
        raise

    return inventory
