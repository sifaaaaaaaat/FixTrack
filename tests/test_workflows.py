from decimal import Decimal


def create_test_order(client):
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
            "name": "Screen Replacement",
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
            "promised_at": "2027-01-15T15:00:00+06:00"
        }
    )

    assert order.status_code == 201

    return order.json()["order_id"]


def test_valid_status_transition(client):
    order_id = create_test_order(client)

    response = client.patch(
        f"/orders/{order_id}/status",
        json={
            "status": "diagnosing",
            "note": "Inspection started"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "diagnosing"

    history = client.get(
        f"/orders/{order_id}/history"
    ).json()

    assert len(history) == 2
    assert history[1]["old_status"] == "received"
    assert history[1]["new_status"] == "diagnosing"


def test_invalid_status_transition(client):
    order_id = create_test_order(client)

    response = client.patch(
        f"/orders/{order_id}/status",
        json={
            "status": "collected",
            "note": "Invalid transition test"
        }
    )

    assert response.status_code == 409

    order = client.get(
        f"/orders/{order_id}"
    )

    assert order.json()["status"] == "received"


def test_cancel_order(client):
    order_id = create_test_order(client)

    response = client.post(
        f"/orders/{order_id}/cancel"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    history = client.get(
        f"/orders/{order_id}/history"
    ).json()

    assert len(history) == 2
    assert history[-1]["new_status"] == "cancelled"


def test_cannot_cancel_collected_order(client):
    order_id = create_test_order(client)

    transitions = [
        "diagnosing",
        "under_repair",
        "ready_for_collection",
        "collected"
    ]

    for status in transitions:
        response = client.patch(
            f"/orders/{order_id}/status",
            json={
                "status": status,
                "note": "Testing workflow"
            }
        )

        assert response.status_code == 200

    response = client.post(
        f"/orders/{order_id}/cancel"
    )

    assert response.status_code == 409


def test_create_payment(client):
    order_id = create_test_order(client)

    response = client.post(
        f"/orders/{order_id}/payments",
        json={
            "amount": 1000,
            "payment_method": "cash",
            "note": "Advance payment"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["order_id"] == order_id
    assert Decimal(data["amount"]) == Decimal("1000.00")
    assert data["payment_method"] == "cash"


def test_payment_rejects_zero_amount(client):
    order_id = create_test_order(client)

    response = client.post(
        f"/orders/{order_id}/payments",
        json={
            "amount": 0,
            "payment_method": "cash"
        }
    )

    assert response.status_code == 422


def test_reject_overpayment(client):
    order_id = create_test_order(client)

    response = client.post(
        f"/orders/{order_id}/payments",
        json={
            "amount": 3000,
            "payment_method": "cash"
        }
    )

    assert response.status_code == 422


def test_reject_payment_for_cancelled_order(client):
    order_id = create_test_order(client)

    client.post(
        f"/orders/{order_id}/cancel"
    )

    response = client.post(
        f"/orders/{order_id}/payments",
        json={
            "amount": 500,
            "payment_method": "cash"
        }
    )

    assert response.status_code == 409


def test_reject_invalid_payment_method(client):
    order_id = create_test_order(client)

    response = client.post(
        f"/orders/{order_id}/payments",
        json={
            "amount": 500,
            "payment_method": "bitcoin",
            "note": "Invalid payment method"
        }
    )

    assert response.status_code == 422


def test_prevent_multiple_payments_exceeding_balance(client):
    order_id = create_test_order(client)

    first_payment = client.post(
        f"/orders/{order_id}/payments",
        json={
            "amount": 2000,
            "payment_method": "cash"
        }
    )

    assert first_payment.status_code == 201

    second_payment = client.post(
        f"/orders/{order_id}/payments",
        json={
            "amount": 600,
            "payment_method": "cash"
        }
    )

    assert second_payment.status_code == 422