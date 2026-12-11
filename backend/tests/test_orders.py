"""Order creation, history, and tracking tests."""

import pytest


class TestOrderCreation:
    """Order creation tests."""

    def test_create_order_customer(self, client, customer_headers):
        """Customer can create an order via checkout."""
        resp = client.post("/api/orders/checkout", json={
            "items": [{"menu_item_id": 1, "quantity": 2}],
            "order_type": "takeaway",
            "notes": "Less spicy",
        }, headers=customer_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["message"] == "Order placed successfully"
        assert data["orders_created"] > 0

    def test_create_order_unauthenticated(self, client):
        """Unauthenticated user cannot create an order."""
        resp = client.post("/api/orders/checkout", json={
            "items": [{"menu_item_id": 1, "quantity": 1}],
            "order_type": "takeaway",
        })
        assert resp.status_code == 401

    def test_create_order_invalid_quantity(self, client, customer_headers):
        """Invalid quantity is rejected."""
        resp = client.post("/api/orders/checkout", json={
            "items": [{"menu_item_id": 1, "quantity": -1}],
            "order_type": "takeaway",
        }, headers=customer_headers)
        assert resp.status_code in (400, 422)


class TestOrderHistory:
    """Order history tests."""

    def test_get_my_orders(self, client, customer_headers):
        """Customer can view their own orders."""
        resp = client.get("/api/orders/mine", headers=customer_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_get_order_by_id_own(self, client, customer_headers):
        """Customer can view their own order by ID."""
        # Create an order first via checkout
        create_resp = client.post("/api/orders/checkout", json={
            "items": [{"menu_item_id": 1, "quantity": 1}],
            "order_type": "takeaway",
        }, headers=customer_headers)
        assert create_resp.status_code == 200
        order_id = create_resp.json()["order_id"]

        resp = client.get(f"/api/orders/{order_id}", headers=customer_headers)
        assert resp.status_code == 200
        assert resp.json()["id"] == order_id


class TestActiveOrder:
    """Active order tracking tests."""

    def test_get_my_active_order(self, client, customer_headers):
        """Customer can get their active order."""
        resp = client.get("/api/orders/my-active", headers=customer_headers)
        assert resp.status_code == 200

    def test_get_order_headers_admin(self, client, admin_headers):
        """Admin can view all order headers."""
        resp = client.get("/api/orders/headers", headers=admin_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_update_order_header_status_admin(self, client, admin_headers):
        """Admin can update order header status."""
        # Get order headers first
        headers_resp = client.get("/api/orders/headers", headers=admin_headers)
        headers = headers_resp.json()
        if not headers:
            pytest.skip("No order headers available")

        header_id = headers[0]["id"]
        resp = client.patch(f"/api/orders/headers/{header_id}/status", json={
            "status": "Confirmed",
        }, headers=admin_headers)
        assert resp.status_code == 200
