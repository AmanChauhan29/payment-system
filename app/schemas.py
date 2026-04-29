from pydantic import BaseModel
from decimal import Decimal


class PaymentCreate(BaseModel):
    order_id: str
    amount: Decimal


class PaymentResponse(BaseModel):
    payment_id: str
    order_id: str
    amount: Decimal
    currency: str
    status: str

class MessageResponse(BaseModel):
    message: str