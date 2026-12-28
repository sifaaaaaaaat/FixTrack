
from datetime import datetime, date, timezone
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CustomerCreate(BaseModel):
    name: str
    phone: str


class CustomerResponse(BaseModel):
    customer_id: int
    name: str
    phone: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CustomerUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None


class RepairServiceCreate(BaseModel):
    name: str

    standard_price: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    estimated_hours: int = Field(gt=0)


class RepairServiceResponse(BaseModel):
    service_id: int
    name: str
    standard_price: Decimal
    estimated_hours: int

    model_config = ConfigDict(from_attributes=True)


class RepairServiceUpdate(BaseModel):
    name: str | None = None

    standard_price: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    estimated_hours: int | None = Field(
        default=None,
        gt=0
    )



class RepairOrderCreate(BaseModel):
    customer_id: int
    service_id: int
    device_model: str
    issue_description: str
    promised_at: datetime

    @field_validator("promised_at")
    @classmethod
    def validate_promised_at(cls, value: datetime) -> datetime:

        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "promised_at must include timezone information"
            )

        return value.astimezone(timezone.utc)


class RepairOrderResponse(BaseModel):
    order_id: int
    customer_id: int
    service_id: int
    device_model: str
    issue_description: str
    status: str
    quoted_price: Decimal
    received_at: datetime
    promised_at: datetime
    completed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class RepairOrderUpdate(BaseModel):
    device_model: str | None = None
    issue_description: str | None = None
    promised_at: datetime | None = None

    @field_validator("promised_at")
    @classmethod
    def validate_promised_at(
        cls,
        value: datetime | None
    ) -> datetime | None:

        if value is None:
            return None

        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "promised_at must include timezone information"
            )

        return value.astimezone(timezone.utc)


class RepairOrderStatusUpdate(BaseModel):
    status: str
    note: str | None = None


class OrderStatusHistoryResponse(BaseModel):
    history_id: int
    order_id: int
    old_status: str | None = None
    new_status: str
    changed_at: datetime
    note: str | None = None

    model_config = ConfigDict(from_attributes=True)



class PaymentCreate(BaseModel):
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    payment_method: Literal[
        "cash",
        "card",
        "bank_transfer",
        "mobile_wallet"
    ]

    note: str | None = None


class PaymentResponse(BaseModel):
    payment_id: int
    order_id: int
    amount: Decimal
    payment_method: str
    paid_at: datetime
    note: str | None = None

    model_config = ConfigDict(from_attributes=True)



class PromiseDelayRateResponse(BaseModel):
    total_completed_orders: int
    late_completed_orders: int
    on_time_completed_orders: int
    delay_rate_percent: float


class DailyRevenueResponse(BaseModel):
    revenue_date: date
    total_revenue: Decimal
    payment_count: int


class TopServiceResponse(BaseModel):
    service_id: int
    service_name: str
    order_count: int


class AverageCompletionTimeResponse(BaseModel):
    total_completed_orders: int
    average_completion_hours: float
