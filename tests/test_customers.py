def test_create_customer(client):
    response = client.post(
        "/customers",
        json={
            "name": "Rahim",
            "phone": "01712345678"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Rahim"
    assert data["phone"] == "01712345678"
    assert data["customer_id"] == 1
    assert data["created_at"] is not None


def test_get_customers(client):
    client.post(
        "/customers",
        json={
            "name": "Rahim",
            "phone": "01712345678"
        }
    )

    response = client.get("/customers")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Rahim"


def test_get_customer(client):
    create_response = client.post(
        "/customers",
        json={
            "name": "Karim",
            "phone": "01812345678"
        }
    )

    customer_id = create_response.json()["customer_id"]

    response = client.get(f"/customers/{customer_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Karim"


def test_customer_not_found(client):
    response = client.get("/customers/999")

    assert response.status_code == 404


def test_update_customer(client):
    create_response = client.post(
        "/customers",
        json={
            "name": "Rahim",
            "phone": "01712345678"
        }
    )

    customer_id = create_response.json()["customer_id"]

    response = client.patch(
        f"/customers/{customer_id}",
        json={
            "phone": "01912345678"
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Rahim"
    assert response.json()["phone"] == "01912345678"


def test_cannot_delete_customer_with_orders(client):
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

    order = client.post(
        "/orders",
        json={
            "customer_id": customer_id,
            "service_id": service_id,
            "device_model": "Samsung A54",
            "issue_description": "Screen damaged",
            "promised_at": "2099-01-15T15:00:00+06:00"
        }
    )

    assert order.status_code == 201

    response = client.delete(
        f"/customers/{customer_id}"
    )

    assert response.status_code == 409