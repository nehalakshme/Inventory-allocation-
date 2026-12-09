from pydantic import BaseModel, ConfigDict, Field


class InventoryResponse(BaseModel):
    id: int
    sku: str
    node_id: int
    initial_quantity: int
    available_quantity: int
    reserved_quantity: int
    sold_quantity: int
    safety_stock_quantity: int

    model_config = ConfigDict(from_attributes=True)


class InventoryAdjustmentRequest(BaseModel):
    sku: str = Field(min_length=1, max_length=100)
    node_id: int = Field(gt=0)
    delta: int
    # Positive delta adds available stock; negative delta removes it.


class InventoryAdjustmentResponse(BaseModel):
    message: str
    inventory: InventoryResponse
