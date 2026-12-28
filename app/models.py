
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Text,
    Numeric,
    func
)
from sqlalchemy.orm import relationship

from .database import Base, UTCDateTime


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(String(100), nullable=False)

    phone = Column(String(20), nullable=False, index=True)

    created_at = Column(
        UTCDateTime(),
        nullable=False,
        server_default=func.now()
    )

    orders = relationship(
        "RepairOrder",
        back_populates="customer"
    )


class RepairService(Base):
    __tablename__ = "repair_services"

    service_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(String(100), nullable=False)

    standard_price = Column(
        Numeric(12, 2),
        nullable=False
    )

    estimated_hours = Column(Integer, nullable=False)

    orders = relationship(
        "RepairOrder",
        back_populates="service"
    )


class RepairOrder(Base):
    __tablename__ = "repair_orders"

    order_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.customer_id"),
        nullable=False
    )

    service_id = Column(
        Integer,
        ForeignKey("repair_services.service_id"),
        nullable=False
    )

    device_model = Column(String(100), nullable=False)

    issue_description = Column(Text, nullable=False)

    status = Column(
        String(30),
        default="received",
        nullable=False
    )

    quoted_price = Column(
        Numeric(12, 2),
        nullable=False
    )

    received_at = Column(
        UTCDateTime(),
        nullable=False,
        server_default=func.now()
    )

    promised_at = Column(
        UTCDateTime(),
        nullable=False
    )

    completed_at = Column(
        UTCDateTime(),
        nullable=True
    )

    customer = relationship(
        "Customer",
        back_populates="orders"
    )

    service = relationship(
        "RepairService",
        back_populates="orders"
    )

    status_history = relationship(
        "OrderStatusHistory",
        back_populates="order"
    )

    payments = relationship(
        "Payment",
        back_populates="order"
    )


class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"

    history_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    order_id = Column(
        Integer,
        ForeignKey("repair_orders.order_id"),
        nullable=False
    )

    old_status = Column(String(30), nullable=True)

    new_status = Column(String(30), nullable=False)

    changed_at = Column(
        UTCDateTime(),
        nullable=False,
        server_default=func.now()
    )

    note = Column(Text, nullable=True)

    order = relationship(
        "RepairOrder",
        back_populates="status_history"
    )


class Payment(Base):
    __tablename__ = "payments"

    payment_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    order_id = Column(
        Integer,
        ForeignKey("repair_orders.order_id"),
        nullable=False
    )

    amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    payment_method = Column(
        String(30),
        nullable=False
    )

    paid_at = Column(
        UTCDateTime(),
        nullable=False,
        server_default=func.now()
    )

    note = Column(Text, nullable=True)

    order = relationship(
        "RepairOrder",
        back_populates="payments"
    )
