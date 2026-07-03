from pydantic import BaseModel
from typing import Optional, List
from enum import Enum

class ReturnReason(str, Enum):
    DEFECTIVE = "DEFECTIVE"
    WRONG_ITEM = "WRONG_ITEM"
    CHANGED_MIND = "CHANGED_MIND"
    SIZE_ISSUE = "SIZE_ISSUE"

class ReturnCreate(BaseModel):
    order_id: str
    order_item_id: str
    reason: ReturnReason

class ReturnEvent(BaseModel):
    id: int
    return_id: str
    from_status: Optional[str]
    to_status: str
    occurred_at: str

class ReturnResponse(BaseModel):
    id: str
    order_id: str
    order_item_id: str
    reason: str
    status: str
    refund_amount: float
    created_at: str
    updated_at: str
    events: List[ReturnEvent] = []