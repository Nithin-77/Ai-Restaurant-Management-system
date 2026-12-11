"""Inventory management tests."""

import pytest


class TestInventory:
    """Inventory management tests."""

    def test_get_inventory_admin(self, client, admin_headers):
        """Admin can view inventory."""
        resp = client.get("/api/inventory", headers=admin_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_inventory_customer_forbidden(self, client, customer_headers):
        """Customer cannot access inventory."""
        resp = client.get("/api/inventory", headers=customer_headers)
        assert resp.status_code == 403
