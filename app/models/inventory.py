from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Inventory(Base):
    __tablename__ = "inventory"
    __table_args__ = (
        UniqueConstraint("sku", "node_id", name="uq_inventory_sku_node"),
        CheckConstraint("initial_quantity >= 0", name="ck_inventory_initial_nonnegative"),
        CheckConstraint("available_quantity >= 0", name="ck_inventory_available_nonnegative"),
        CheckConstraint("reserved_quantity >= 0", name="ck_inventory_reserved_nonnegative"),
        CheckConstraint("sold_quantity >= 0", name="ck_inventory_sold_nonnegative"),
        CheckConstraint("safety_stock_quantity >= 0", name="ck_inventory_safety_stock_nonnegative"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    node_id: Mapped[int] = mapped_column(ForeignKey("fulfillment_nodes.id", ondelete="RESTRICT"), nullable=False)
    initial_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    available_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    reserved_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    sold_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    safety_stock_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    node = relationship("FulfillmentNode", back_populates="inventory")
