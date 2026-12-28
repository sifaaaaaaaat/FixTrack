
from decimal import Decimal

from fastapi import FastAPI, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from .database import get_db
from . import models, schemas


ACTIVE_STATUSES = [
    "received",
    "diagnosing",
    "awaiting_parts",
    "under_repair"
]

COMPLETED_STATUSES = [
    "ready_for_collection",
    "collected"
]

ALLOWED_TRANSITIONS = {
    "received": ["diagnosing"],
    "diagnosing": ["awaiting_parts", "under_repair"],
    "awaiting_parts": ["under_repair"],
    "under_repair": ["awaiting_parts", "ready_for_collection"],
    "ready_for_collection": ["under_repair", "collected"],
    "collected": [],
    "cancelled": []
}


app = FastAPI(
    title="FixTrack API",
    description="Repair Operations Management System",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to FixTrack!",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }

@app.post(
    "/customers",
    response_model=schemas.CustomerResponse,
    status_code=201
)
def create_customer(
    customer: schemas.CustomerCreate,
    db: Session = Depends(get_db)
):
    try:
        new_customer = models.Customer(
            name=customer.name,
            phone=customer.phone
        )

        db.add(new_customer)
        db.commit()
        db.refresh(new_customer)

        return new_customer

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not create customer"
        )


@app.get(
    "/customers",
    response_model=list[schemas.CustomerResponse]
)
def get_customers(db: Session = Depends(get_db)):

    customers = db.query(models.Customer).all()

    return customers


@app.get(
    "/customers/{customer_id}",
    response_model=schemas.CustomerResponse
)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = db.query(models.Customer).filter(
        models.Customer.customer_id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer


@app.patch(
    "/customers/{customer_id}",
    response_model=schemas.CustomerResponse
)
def update_customer(
    customer_id: int,
    customer_data: schemas.CustomerUpdate,
    db: Session = Depends(get_db)
):
    customer = db.query(models.Customer).filter(
        models.Customer.customer_id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    update_data = customer_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update"
        )

    if any(value is None for value in update_data.values()):
        raise HTTPException(
            status_code=422,
            detail="Customer fields cannot be null"
        )

    try:
        for key, value in update_data.items():
            setattr(customer, key, value)

        db.commit()
        db.refresh(customer)

        return customer

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not update customer"
        )


@app.delete(
    "/customers/{customer_id}",
    status_code=204
)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = db.query(models.Customer).filter(
        models.Customer.customer_id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    existing_order = db.query(models.RepairOrder).filter(
        models.RepairOrder.customer_id == customer_id
    ).first()

    if existing_order is not None:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete customer with existing repair orders"
        )

    try:
        db.delete(customer)
        db.commit()

        return Response(status_code=204)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Customer is connected to existing records"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not delete customer"
        )


@app.post(
    "/services",
    response_model=schemas.RepairServiceResponse,
    status_code=201
)
def create_service(
    service: schemas.RepairServiceCreate,
    db: Session = Depends(get_db)
):
    try:
        new_service = models.RepairService(
            name=service.name,
            standard_price=service.standard_price,
            estimated_hours=service.estimated_hours
        )

        db.add(new_service)
        db.commit()
        db.refresh(new_service)

        return new_service

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not create repair service"
        )


@app.get(
    "/services",
    response_model=list[schemas.RepairServiceResponse]
)
def get_services(db: Session = Depends(get_db)):

    services = db.query(models.RepairService).all()

    return services


@app.get(
    "/services/{service_id}",
    response_model=schemas.RepairServiceResponse
)
def get_service(
    service_id: int,
    db: Session = Depends(get_db)
):
    service = db.query(models.RepairService).filter(
        models.RepairService.service_id == service_id
    ).first()

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Service not found"
        )

    return service


@app.patch(
    "/services/{service_id}",
    response_model=schemas.RepairServiceResponse
)
def update_service(
    service_id: int,
    service_data: schemas.RepairServiceUpdate,
    db: Session = Depends(get_db)
):
    service = db.query(models.RepairService).filter(
        models.RepairService.service_id == service_id
    ).first()

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Service not found"
        )

    update_data = service_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update"
        )

    if any(value is None for value in update_data.values()):
        raise HTTPException(
            status_code=422,
            detail="Service fields cannot be null"
        )

    try:
        for key, value in update_data.items():
            setattr(service, key, value)

        db.commit()
        db.refresh(service)

        return service

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not update repair service"
        )


@app.delete(
    "/services/{service_id}",
    status_code=204
)
def delete_service(
    service_id: int,
    db: Session = Depends(get_db)
):
    service = db.query(models.RepairService).filter(
        models.RepairService.service_id == service_id
    ).first()

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Service not found"
        )

    existing_order = db.query(models.RepairOrder).filter(
        models.RepairOrder.service_id == service_id
    ).first()

    if existing_order is not None:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete service with existing repair orders"
        )

    try:
        db.delete(service)
        db.commit()

        return Response(status_code=204)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Service is connected to existing records"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not delete repair service"
        )



@app.post(
    "/orders",
    response_model=schemas.RepairOrderResponse,
    status_code=201
)
def create_order(
    order_data: schemas.RepairOrderCreate,
    db: Session = Depends(get_db)
):
    try:
        customer = db.query(models.Customer).filter(
            models.Customer.customer_id == order_data.customer_id
        ).first()

        if customer is None:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        service = db.query(models.RepairService).filter(
            models.RepairService.service_id == order_data.service_id
        ).first()

        if service is None:
            raise HTTPException(
                status_code=404,
                detail="Service not found"
            )

        new_order = models.RepairOrder(
            customer_id=order_data.customer_id,
            service_id=order_data.service_id,
            device_model=order_data.device_model,
            issue_description=order_data.issue_description,
            promised_at=order_data.promised_at,
            quoted_price=service.standard_price
        )

        order_history = models.OrderStatusHistory(
            old_status=None,
            new_status="received",
            note="Repair order created",
            order=new_order
        )

        db.add(new_order)
        db.add(order_history)

        db.commit()
        db.refresh(new_order)

        return new_order

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Customer or service record changed during order creation"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not create repair order"
        )


@app.get(
    "/orders",
    response_model=list[schemas.RepairOrderResponse]
)
def get_orders(db: Session = Depends(get_db)):

    orders = db.query(models.RepairOrder).all()

    return orders


@app.get(
    "/orders/{order_id}",
    response_model=schemas.RepairOrderResponse
)
def get_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    order = db.query(models.RepairOrder).filter(
        models.RepairOrder.order_id == order_id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


@app.patch(
    "/orders/{order_id}/status",
    response_model=schemas.RepairOrderResponse
)
def update_order_status(
    order_id: int,
    status_data: schemas.RepairOrderStatusUpdate,
    db: Session = Depends(get_db)
):
    try:
        order = db.query(models.RepairOrder).filter(
            models.RepairOrder.order_id == order_id
        ).first()

        if order is None:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        old_status = order.status

        allowed_statuses = ALLOWED_TRANSITIONS.get(old_status, [])

        if status_data.status not in allowed_statuses:
            raise HTTPException(
                status_code=409,
                detail=f"Invalid transition: {old_status} to {status_data.status}"
            )

        order.status = status_data.status

        if status_data.status == "ready_for_collection":
            order.completed_at = func.now()

        elif (
            old_status == "ready_for_collection"
            and status_data.status == "under_repair"
        ):
            order.completed_at = None

        history = models.OrderStatusHistory(
            order_id=order_id,
            old_status=old_status,
            new_status=status_data.status,
            note=status_data.note
        )

        db.add(history)
        db.commit()
        db.refresh(order)

        return order

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not update order status"
        )


@app.get(
    "/orders/{order_id}/history",
    response_model=list[schemas.OrderStatusHistoryResponse]
)
def get_order_history(
    order_id: int,
    db: Session = Depends(get_db)
):
    order = db.query(models.RepairOrder).filter(
        models.RepairOrder.order_id == order_id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Repair order not found"
        )

    history = db.query(models.OrderStatusHistory).filter(
        models.OrderStatusHistory.order_id == order_id
    ).order_by(
        models.OrderStatusHistory.history_id.asc()
    ).all()

    return history


@app.patch(
    "/orders/{order_id}",
    response_model=schemas.RepairOrderResponse
)
def update_order(
    order_id: int,
    order_data: schemas.RepairOrderUpdate,
    db: Session = Depends(get_db)
):
    try:
        order = db.query(models.RepairOrder).filter(
            models.RepairOrder.order_id == order_id
        ).first()

        if order is None:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        update_data = order_data.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="No fields provided for update"
            )

        if any(value is None for value in update_data.values()):
            raise HTTPException(
                status_code=422,
                detail="Order fields cannot be null"
            )

        for key, value in update_data.items():
            setattr(order, key, value)

        db.commit()
        db.refresh(order)

        return order

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not update repair order"
        )


@app.post(
    "/orders/{order_id}/cancel",
    response_model=schemas.RepairOrderResponse
)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    try:
        order = db.query(models.RepairOrder).filter(
            models.RepairOrder.order_id == order_id
        ).first()

        if order is None:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        if order.status == "cancelled":
            raise HTTPException(
                status_code=409,
                detail="Order is already cancelled"
            )

        if order.status == "collected":
            raise HTTPException(
                status_code=409,
                detail="Collected orders cannot be cancelled"
            )

        old_status = order.status

        order.status = "cancelled"

        history = models.OrderStatusHistory(
            order_id=order_id,
            old_status=old_status,
            new_status="cancelled",
            note="Repair order cancelled"
        )

        db.add(history)

        db.commit()
        db.refresh(order)

        return order

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not cancel repair order"
        )


@app.post(
    "/orders/{order_id}/payments",
    response_model=schemas.PaymentResponse,
    status_code=201
)
def create_payment(
    order_id: int,
    payment_data: schemas.PaymentCreate,
    db: Session = Depends(get_db)
):
    try:
        db.execute(text("BEGIN IMMEDIATE"))

        order = db.query(models.RepairOrder).filter(
            models.RepairOrder.order_id == order_id
        ).first()

        if order is None:
            raise HTTPException(
                status_code=404,
                detail="Repair order not found"
            )

        if order.status == "cancelled":
            raise HTTPException(
                status_code=409,
                detail="Cannot accept payment for cancelled orders"
            )

        total_paid = db.query(
            func.coalesce(
                func.sum(models.Payment.amount), 0
            )
        ).filter(
            models.Payment.order_id == order_id
        ).scalar()

        total_paid = total_paid or Decimal("0.00")

        outstanding = order.quoted_price - total_paid

        if payment_data.amount > outstanding:
            raise HTTPException(
                status_code=422,
                detail=f"Payment exceeds outstanding balance: {outstanding}"
            )

        new_payment = models.Payment(
            order_id=order_id,
            amount=payment_data.amount,
            payment_method=payment_data.payment_method,
            note=payment_data.note
        )

        db.add(new_payment)

        db.commit()
        db.refresh(new_payment)

        return new_payment

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not record payment"
        )

@app.get(
    "/reports/overdue-orders",
    response_model=list[schemas.RepairOrderResponse]
)
def get_overdue_orders(db: Session = Depends(get_db)):

    orders = db.query(models.RepairOrder).filter(
        models.RepairOrder.promised_at < func.now(),
        models.RepairOrder.status.in_(ACTIVE_STATUSES)
    ).order_by(
        models.RepairOrder.promised_at.asc()
    ).all()

    return orders


@app.get(
    "/reports/promise-delay-rate",
    response_model=schemas.PromiseDelayRateResponse
)
def promise_delay_rate(db: Session = Depends(get_db)):

    total_completed = db.query(
        func.count(models.RepairOrder.order_id)
    ).filter(
        models.RepairOrder.completed_at.isnot(None),
        models.RepairOrder.status.in_(COMPLETED_STATUSES)
    ).scalar() or 0

    late_completed = db.query(
        func.count(models.RepairOrder.order_id)
    ).filter(
        models.RepairOrder.completed_at.isnot(None),
        models.RepairOrder.status.in_(COMPLETED_STATUSES),
        models.RepairOrder.completed_at > models.RepairOrder.promised_at
    ).scalar() or 0

    on_time = total_completed - late_completed

    delay_rate = (
        (late_completed / total_completed) * 100
        if total_completed > 0
        else 0.0
    )

    return {
        "total_completed_orders": total_completed,
        "late_completed_orders": late_completed,
        "on_time_completed_orders": on_time,
        "delay_rate_percent": round(delay_rate, 2)
    }


@app.get(
    "/reports/daily-revenue",
    response_model=list[schemas.DailyRevenueResponse]
)
def get_daily_revenue(db: Session = Depends(get_db)):

    # This currently groups payments by their UTC calendar date.
    results = db.query(
        func.date(models.Payment.paid_at).label("revenue_date"),
        func.sum(models.Payment.amount).label("total_revenue"),
        func.count(models.Payment.payment_id).label("payment_count")
    ).group_by(
        func.date(models.Payment.paid_at)
    ).order_by(
        func.date(models.Payment.paid_at).desc()
    ).all()

    return [
        {
            "revenue_date": row.revenue_date,
            "total_revenue": row.total_revenue,
            "payment_count": row.payment_count
        }
        for row in results
    ]


@app.get(
    "/reports/top-services",
    response_model=list[schemas.TopServiceResponse]
)
def get_top_services(db: Session = Depends(get_db)):

    results = db.query(
        models.RepairService.service_id,
        models.RepairService.name.label("service_name"),
        func.count(
            models.RepairOrder.order_id
        ).label("order_count")
    ).join(
        models.RepairOrder,
        models.RepairService.service_id == models.RepairOrder.service_id
    ).filter(
        models.RepairOrder.status != "cancelled"
    ).group_by(
        models.RepairService.service_id,
        models.RepairService.name
    ).order_by(
        func.count(models.RepairOrder.order_id).desc()
    ).all()

    return [
        {
            "service_id": row.service_id,
            "service_name": row.service_name,
            "order_count": row.order_count
        }
        for row in results
    ]


@app.get(
    "/reports/average-completion-time",
    response_model=schemas.AverageCompletionTimeResponse
)
def get_average_completion_time(db: Session = Depends(get_db)):

    result = db.query(
        func.count(models.RepairOrder.order_id).label("total"),
        func.avg(
            (
                func.julianday(models.RepairOrder.completed_at)
                - func.julianday(models.RepairOrder.received_at)
            ) * 24
        ).label("average_hours")
    ).filter(
        models.RepairOrder.completed_at.isnot(None),
        models.RepairOrder.status.in_(COMPLETED_STATUSES)
    ).one()

    total = result.total or 0
    average = result.average_hours or 0.0

    return {
        "total_completed_orders": total,
        "average_completion_hours": round(average, 2)
    }
