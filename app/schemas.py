from pydantic import BaseModel, Field

class RefundRequest(BaseModel):
    order_id: str = Field(..., description="The unique identifier of the order to refund")
    amount: float = Field(..., gt=0, description="The amount to refund. Must be strictly positive.")
