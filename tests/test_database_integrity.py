import pytest

from decimal import Decimal
from sqlalchemy.exc import IntegrityError

from app import models


def test_database_rejects_invalid_payment_order(db_session):

    payment = models.Payment(
        order_id=999,
        amount=Decimal("500.00"),
        payment_method="cash"
    )

    db_session.add(payment)

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()
