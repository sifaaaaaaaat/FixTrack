from datetime import timedelta
from decimal import Decimal

from app import models


def create_test_order(client, promised_at, service_name="Screen Repair"):
    customer = client.post(
        "/customers",
        json={
            "name": "Rahim",
            "phone": "01712345678"
        }
    )

    service = client.post(
        "/services",
        json={
            "name": service_name,
            "standard_price": 2500,
            "estimated_hours": 3
        }
    )

    order = client.post(
        "/orders",
        json={
            "customer_id": customer.json()["customer_id"],
            "service_id": service.json()["service_id"],
            "device_model": "Samsung A54",
            "issue_description": "Screen damaged",
            "promised_at": promised_at
        }
    )

    assert order.status_code == 201

    return order.json()["order_id"]


def test_overdue_orders(client):

    overdue_id = create_test_order(
        client,
        "2020-01-01T10:00:00+06:00"
    )

    future_id = create_test_order(
        client,
        "2030-01-01T10:00:00+06:00",
        "Battery Replacement"
    )


    cancelled_id = create_test_order(
        client,
        "2020-01-01T10:00:00+06:00",
        "Charging Port Repair"
    )

    client.post(f"/orders/{cancelled_id}/cancel")


    response = client.get("/reports/overdue-orders")

    assert response.status_code == 200

    orders = response.json()

    order_ids = [order["order_id"] for order in orders]

    assert overdue_id in order_ids
    assert future_id not in order_ids
    assert cancelled_id not in order_ids


def complete_test_order(client, order_id):
    statuses = [
        "diagnosing",
        "under_repair",
        "ready_for_collection"
    ]

    for status in statuses:
        response = client.patch(
            f"/orders/{order_id}/status",
            json={
                "status": status,
                "note": "Automated testing"
            }
        )

        assert response.status_code == 200


def test_promise_delay_rate(client):

    late_order = create_test_order(
        client,
        "2020-01-01T10:00:00+06:00",
        "Late Test Service"
    )


    on_time_order = create_test_order(
        client,
        "2099-01-01T10:00:00+06:00",
        "On Time Test Service"
    )


    complete_test_order(client, late_order)
    complete_test_order(client, on_time_order)


    response = client.get(
        "/reports/promise-delay-rate"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_completed_orders"] == 2
    assert data["late_completed_orders"] == 1
    assert data["on_time_completed_orders"] == 1
    assert data["delay_rate_percent"] == 50.0


def test_daily_revenue(client):

    order_id = create_test_order(
        client,
        "2099-01-15T15:00:00+06:00"
    )


    payment1 = client.post(
        f"/orders/{order_id}/payments",
        json={
            "amount": 500,
            "payment_method": "cash",
            "note": "Advance payment"
        }
    )

    assert payment1.status_code == 201


    payment2 = client.post(
        f"/orders/{order_id}/payments",
        json={
            "amount": 1000,
            "payment_method": "cash",
            "note": "Second payment"
        }
    )

    assert payment2.status_code == 201


    response = client.get("/reports/daily-revenue")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert Decimal(data[0]["total_revenue"]) == Decimal("1500.00")
    assert data[0]["payment_count"] == 2


def test_top_services(client):

    screen = client.post(
        "/services",
        json={
            "name": "Screen Replacement",
            "standard_price": 2500,
            "estimated_hours": 3
        }
    )

    battery = client.post(
        "/services",
        json={
            "name": "Battery Replacement",
            "standard_price": 1500,
            "estimated_hours": 2
        }
    )

    screen_id = screen.json()["service_id"]
    battery_id = battery.json()["service_id"]


    def make_order(service_id, name, phone):
        customer = client.post(
            "/customers",
            json={
                "name": name,
                "phone": phone
            }
        )

        order = client.post(
            "/orders",
            json={
                "customer_id": customer.json()["customer_id"],
                "service_id": service_id,
                "device_model": "Samsung A54",
                "issue_description": "Repair required",
                "promised_at": "2099-01-15T15:00:00+06:00"
            }
        )

        assert order.status_code == 201

        return order.json()["order_id"]


    order1 = make_order(screen_id, "Rahim", "01700000001")
    order2 = make_order(screen_id, "Karim", "01700000002")
    order3 = make_order(screen_id, "Sifat", "01700000003")


    order4 = make_order(battery_id, "Hasan", "01700000004")


    client.post(f"/orders/{order3}/cancel")


    response = client.get("/reports/top-services")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2

    assert data[0]["service_name"] == "Screen Replacement"
    assert data[0]["order_count"] == 2

    assert data[1]["service_name"] == "Battery Replacement"
    assert data[1]["order_count"] == 1


def test_average_completion_time(client, db_session):

    order1 = create_test_order(
        client,
        "2099-01-15T15:00:00+06:00"
    )

    order2 = create_test_order(
        client,
        "2099-01-20T15:00:00+06:00",
        "Battery Replacement"
    )


    complete_test_order(client, order1)
    complete_test_order(client, order2)

    first_order = db_session.query(
        models.RepairOrder
    ).filter(
        models.RepairOrder.order_id == order1
    ).first()

    second_order = db_session.query(
        models.RepairOrder
    ).filter(
        models.RepairOrder.order_id == order2
    ).first()

    first_order.received_at = (
        first_order.completed_at - timedelta(hours=24)
    )

    second_order.received_at = (
        second_order.completed_at - timedelta(hours=48)
    )

    db_session.commit()

    response = client.get(
        "/reports/average-completion-time"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_completed_orders"] == 2
    assert data["average_completion_hours"] == 36.0
