# FixTrack

FixTrack is a repair shop management API built with Python and FastAPI.

It helps manage customers, repair services, repair orders, payments, and business reports.

## Features

- Customer management
- Repair service management
- Repair order creation and tracking
- Repair order status history
- Order cancellation
- Payment recording and balance validation
- Overdue repair tracking
- Daily revenue reports
- Top services reports
- Average repair completion time
- Promise delay rate reports
- Database relationship and integrity checks

## Technology Stack

- Python
- FastAPI
- SQLAlchemy
- Pydantic
- SQLite
- Alembic
- Pytest

## Project Structure

```text
FixTrack/
│
├── app/
│   ├── routes/
│   ├── services/
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
│
├── migrations/
│   └── versions/
│
├── tests/
│   ├── conftest.py
│   ├── test_customers.py
│   ├── test_database_integrity.py
│   ├── test_orders.py
│   ├── test_relationships.py
│   ├── test_reports.py
│   ├── test_services.py
│   └── test_workflows.py
│
├── .gitignore
├── alembic.ini
├── requirements.txt
├── README.md
└── fixtrack.db