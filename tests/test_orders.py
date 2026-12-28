from decimal import Decimal


def test_create_order(client):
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

    customer_id = customer.json()["customer_id"]
    service_id = service.json()["service_id"]

    response = client.post(
        "/orders",
        json={
            "customer_id": customer_id,
            "service_id": service_id,
            "device_model": "Samsung A54",
            "issue_description": "Screen damaged",
            "promised_at": "2027-01-15T15:00:00+06:00"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["customer_id"] == customer_id
    assert data["service_id"] == service_id
    assert data["device_model"] == "Samsung A54"
    assert data["status"] == "received"
    assert Decimal(data["quoted_price"]) == Decimal("2500.00")
    assert data["completed_at"] is None


def test_create_order_customer_not_found(client):
    service = client.post(
        "/services",
        json={
            "name": "Battery Replacement",
            "standard_price": 1500,
            "estimated_hours": 2
        }
    )

    service_id = service.json()["service_id"]

    response = client.post(
        "/orders",
        json={
            "customer_id": 999,
            "service_id": service_id,
            "device_model": "Samsung A54",
            "issue_description": "Battery problem",
            "promised_at": "2027-01-15T15:00:00+06:00"
        }
    )

    assert response.status_code == 404


def test_create_order_service_not_found(client):
    customer = client.post(
        "/customers",
        json={
            "name": "Karim",
            "phone": "01812345678"
        }
    )

    customer_id = customer.json()["customer_id"]

    response = client.post(
        "/orders",
        json={
            "customer_id": customer_id,
            "service_id": 999,
            "device_model": "iPhone 13",
            "issue_description": "Charging problem",
            "promised_at": "2027-01-15T15:00:00+06:00"
        }
    )

    assert response.status_code == 404


def test_order_creates_initial_history(client):
    customer = client.post(
        "/customers",
        json={
            "name": "Sifat",
            "phone": "01712345678"
        }
    )

    service = client.post(
        "/services",
        json={
            "name": "Software Repair",
            "standard_price": 500,
            "estimated_hours": 1
        }
    )

    response = client.post(
        "/orders",
        json={
            "customer_id": customer.json()["customer_id"],
            "service_id": service.json()["service_id"],
            "device_model": "Samsung A54",
            "issue_description": "Software issue",
            "promised_at": "2027-01-15T15:00:00+06:00"
        }
    )

    assert response.status_code == 201

    order_id = response.json()["order_id"]

    history_response = client.get(
        f"/orders/{order_id}/history"
    )

    assert history_response.status_code == 200

    history = history_response.json()

    assert len(history) == 1
    assert history[0]["old_status"] is None
    assert history[0]["new_status"] == "received"


def test_create_order_rejects_naive_datetime(client):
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

    response = client.post(
        "/orders",
        json={
            "customer_id": customer.json()["customer_id"],
            "service_id": service.json()["service_id"],
            "device_model": "Samsung A54",
            "issue_description": "Screen damaged",
            "promised_at": "2027-01-15T15:00:00"
        }
    )

    assert response.status_code == 422