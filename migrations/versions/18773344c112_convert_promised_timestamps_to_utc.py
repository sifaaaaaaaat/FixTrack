"""convert promised timestamps to utc

Revision ID: 18773344c112
Revises: e6a8f01514db
Create Date: 2026-12-28 00:05:24.087799

"""
from typing import Sequence, Union
from datetime import datetime, timedelta

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '18773344c112'
down_revision: Union[str, Sequence[str], None] = 'e6a8f01514db'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None




def shift_promised_timestamps(hours: int):
    connection = op.get_bind()

    rows = connection.execute(
        sa.text("""
            SELECT order_id, promised_at
            FROM repair_orders
            WHERE promised_at IS NOT NULL
        """)
    ).mappings().all()

    update_statement = sa.text("""
        UPDATE repair_orders
        SET promised_at = :promised_at
        WHERE order_id = :order_id
    """).bindparams(
        sa.bindparam("promised_at", type_=sa.DateTime())
    )

    for row in rows:

        value = row["promised_at"]

        if isinstance(value, str):
            value = datetime.fromisoformat(value)

        if value.tzinfo is not None:
            raise ValueError(
                "Expected legacy timezone-naive promised_at values"
            )

        converted = value + timedelta(hours=hours)

        connection.execute(
            update_statement,
            {
                "order_id": row["order_id"],
                "promised_at": converted
            }
        )


def upgrade() -> None:
    # Bangladesh local time -> UTC
    shift_promised_timestamps(-6)


def downgrade() -> None:
    # UTC -> Bangladesh local time
    shift_promised_timestamps(6)