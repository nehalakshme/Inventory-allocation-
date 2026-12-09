from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class FulfillmentNode(Base):
    __tablename__ = "fulfillment_nodes"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    node_type: Mapped[str] = mapped_column(String(20), nullable=False, default="STORE")
    latitude: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    longitude: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    inventory = relationship("Inventory", back_populates="node")
