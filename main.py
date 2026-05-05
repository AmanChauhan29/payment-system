import uuid
from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from app.config import APP_NAME, APP_ENV
from app.dependencies import get_db
from app.models import Payment
from app.schemas import PaymentCreate, PaymentResponse
from app.orders_client import get_order_details

app = FastAPI(
    title=APP_NAME,
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": f"Welcome to {APP_NAME}",
        "environment": APP_ENV
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/payments", response_model=PaymentResponse)
def create_payment(payload: PaymentCreate, db: Session = Depends(get_db), authorization: str = Header(...)):
    existing_payment = db.query(Payment).filter(
        Payment.order_id == payload.order_id,
        Payment.status == "success"
    ).first()
    if existing_payment:
        raise HTTPException(
            status_code=400,
            detail="Order already paid"
        )
    token = authorization.split(" ")[1]
    print(f"Received token: {token}")
    order = get_order_details(payload.order_id, token)
    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )
    generated_payment_id = f"PAY-{uuid.uuid4().hex[:8].upper()}"
    payment = Payment(
        order_id=order["order_id"],
        payment_id=generated_payment_id,
        amount=order["amount"],
        currency=order["currency"],
        status="created"
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment

@app.get("/payments/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: str, db: Session = Depends(get_db)):
    payment = db.query(Payment).filter(
        Payment.payment_id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    return payment

@app.get("/payments", response_model=list[PaymentResponse])
def list_payments(db: Session = Depends(get_db)):
    payments = db.query(Payment).order_by(
        Payment.id.desc()
    ).all()

    return payments


@app.post("/payments/{payment_id}/confirm", response_model=PaymentResponse)
def confirm_payment(payment_id: str, db: Session = Depends(get_db)):
    payment = db.query(Payment).filter(
        Payment.payment_id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    if payment.status != "created":
        raise HTTPException(
            status_code=400,
            detail=f"Cannot confirm payment in status '{payment.status}'"
        )

    payment.status = "processing"
    db.commit()
    db.refresh(payment)

    gateway_result = "success"

    if gateway_result == "success":
        payment.status = "success"
    else:
        payment.status = "failed"

    db.commit()
    db.refresh(payment)

    return payment