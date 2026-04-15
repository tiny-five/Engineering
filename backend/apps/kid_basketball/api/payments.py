from datetime import date, datetime, timedelta
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.apps.kid_basketball.infra.models import Order, PaymentTransaction, User, VipMember
from backend.shared.common.db import get_db
from backend.shared.common.security import get_current_user


router = APIRouter(prefix="/payments", tags=["payments"])

PRODUCT_PRICES = {"vip_monthly": 29.0, "vip_yearly": 99.0}


class CreateOrderRequest(BaseModel):
    product_id: str


class CallbackRequest(BaseModel):
    order_no: str
    trade_no: str
    amount: float


@router.post("/create-order")
async def create_order(
    data: CreateOrderRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    amount = PRODUCT_PRICES.get(data.product_id)
    if amount is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid product")

    order_no = f"ORDER{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{uuid4().hex[:6].upper()}"
    order = Order(
        order_no=order_no,
        user_id=current_user.id,
        amount=amount,
        status="PENDING",
        order_type="FIRST_PAY",
    )
    db.add(order)
    await db.flush()

    db.add(
        PaymentTransaction(
            order_id=order.id,
            channel="wechat",
            out_trade_no=order.order_no,
            status="PENDING",
            amount=amount,
            request_payload={"product_id": data.product_id},
        )
    )
    await db.commit()
    return {
        "order_no": order.order_no,
        "amount": amount,
        "pay_params": {
            "timeStamp": str(int(datetime.utcnow().timestamp())),
            "nonceStr": uuid4().hex[:16],
            "package": f"prepay_id=mock_{order_no}",
            "signType": "RSA",
            "paySign": f"mock_sign_{order_no}",
        },
    }


@router.post("/callback")
async def payment_callback(request: CallbackRequest, db: AsyncSession = Depends(get_db)):
    order = await db.scalar(select(Order).where(Order.order_no == request.order_no))
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if order.status == "PAID":
        return {"code": "SUCCESS", "message": "Already processed"}

    order.status = "PAID"
    order.paid_at = datetime.utcnow()
    transaction = await db.scalar(select(PaymentTransaction).where(PaymentTransaction.out_trade_no == order.order_no))
    if transaction is not None:
        transaction.status = "PAID"
        transaction.channel_transaction_id = request.trade_no
        transaction.notify_payload = request.model_dump()
        transaction.verified = True

    vip_member = await db.scalar(select(VipMember).where(VipMember.user_id == order.user_id))
    if vip_member is None:
        vip_member = VipMember(
            user_id=order.user_id,
            product_id="vip_monthly",
            status="active",
            start_date=date.today(),
            expire_date=date.today() + timedelta(days=30),
        )
        db.add(vip_member)
    else:
        vip_member.status = "active"
        vip_member.expire_date = max(vip_member.expire_date, date.today()) + timedelta(days=30)

    await db.commit()
    return {"code": "SUCCESS"}
