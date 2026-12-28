from decimal import Decimal


def test_create_service(client):
    response = client.post(
        "/services",
        json={
            "name": "Screen Replacement",
            "standard_price": 2500,
            "estimated_hours": 3
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["service_id"] == 1
    assert data["name"] == "Screen Replacement"
    assert Decimal(data["standard_price"]) == Decimal("2500.00")
    assert data["estimated_hours"] == 3


def test_get_services(client):
    client.post(
        "/services",
        json={
            "name": "Battery Replacement",
            "standard_price": 1500,
            "estimated_hours": 2
        }
    )

    response = client.get("/services")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Battery Replacement"


def test_get_service(client):
    create_response = client.post(
        "/services",
        json={
            "name": "Software Repair",
            "standard_price": 500,
            "estimated_hours": 1
        }
    )

    service_id = create_response.json()["service_id"]

    response = client.get(f"/services/{service_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Software Repair"


def test_service_not_found(client):
    response = client.get("/services/999")

    assert response.status_code == 404


def test_update_service(client):
    create_response = client.post(
        "/services",
        json={
            "name": "Screen Replacement",
            "standard_price": 2500,
            "estimated_hours": 3
        }
    )

    service_id = create_response.json()["service_id"]

    response = client.patch(
        f"/services/{service_id}",
        json={
            "standard_price": 2800
        }
    )

    assert response.status_code == 200
    assert Decimal(response.json()["standard_price"]) == Decimal("2800.00")
    assert response.json()["name"] == "Screen Replacement"


def test_service_rejects_negative_price(client):
    response = client.post(
        "/services",
        json={
            "name": "Screen Replacement",
            "standard_price": -500,
            "estimated_hours": 3
        }
    )

    assert response.status_code == 422


def test_cannot_delete_service_with_orders(client):
    customer = client.post(
        "/customers",
        json={
            "name": "Karim",
            "phone": "01812345678"
        }
    )

    service = client.post(
        "/services",
        json={
            "name": "Battery Replacement",
            "standard_price": 1500,
            "estimated_hours": 2
        }
    )

    customer_id = customer.json()["customer_id"]
    service_id = service.json()["service_id"]

    order = client.post(
        "/orders",
        json={
            "customer_id": customer_id,
            "service_id": service_id,
            "device_model": "iPhone 13",
            "issue_description": "Battery problem",
            "promised_at": "2099-01-15T15:00:00+06:00"
        }
    )

    assert order.status_code == 201

    response = client.delete(
        f"/services/{service_id}"
    )

    assert response.status_code == 409