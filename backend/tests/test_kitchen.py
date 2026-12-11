"""Kitchen order management tests."""

import pytest


class TestKitchen:
    """Kitchen management tests."""

    def test_get_kitchen_orders_admin(self, client, admin_headers):
        """Admin can view kitchen orders."""
        resp = client.get("/api/kitchen", headers=admin_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_kitchen_customer_forbidden(self, client, customer_headers):
        """Customer cannot access kitchen routes."""
        resp = client.get("/api/kitchen", headers=customer_headers)
        assert resp.status_code == 403
