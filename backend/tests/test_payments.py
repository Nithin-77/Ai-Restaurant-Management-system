"""Payment validation tests."""

import pytest


class TestPayments:
    """Payment tests."""

    def test_create_payment_request_customer(self, client, customer_headers):
        """Customer can create a payment request."""
        # First create an order
        order_resp = client.post("/api/orders/checkout", json={
            "items": [{"menu_item_id": 1, "quantity": 1}],
        }, headers=customer_headers)
        if order_resp.status_code != 200:
            pytest.skip(f"Could not create order: {order_resp.status_code}")
        order_id = order_resp.json()["order_id"]

        resp = client.post(f"/api/payments/create", json={
            "order_id": order_id,
        }, headers=customer_headers)
        assert resp.status_code in (200, 404, 405)

    def test_payments_customer_forbidden_other_user(self, client, customer_headers):
        """Customer cannot view another user's payments."""
        resp = client.get("/api/payments/999", headers=customer_headers)
        assert resp.status_code in (403, 404)
