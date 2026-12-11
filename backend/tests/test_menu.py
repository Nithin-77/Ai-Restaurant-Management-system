"""Menu listing and CRUD tests."""

import pytest


class TestMenuListing:
    """Menu listing tests (public endpoints)."""

    def test_get_menu(self, client):
        """GET /api/menu returns menu items."""
        resp = client.get("/api/menu")
        assert resp.status_code == 200
        items = resp.json()
        assert len(items) > 0

    def test_get_menu_by_category(self, client):
        """Filter menu by category."""
        resp = client.get("/api/menu", params={"category": "veg"})
        assert resp.status_code == 200
        items = resp.json()
        if items:
            for item in items:
                assert item["category"].lower() == "veg"

    def test_get_menu_search(self, client):
        """Search menu items."""
        resp = client.get("/api/menu", params={"search": "biryani"})
        assert resp.status_code == 200
        items = resp.json()
        assert len(items) > 0

    def test_get_menu_categories(self, client):
        """GET /api/menu/categories returns categories."""
        resp = client.get("/api/menu/categories")
        assert resp.status_code == 200
        categories = resp.json()
        assert len(categories) > 0


class TestMenuCRUD:
    """Menu CRUD tests (admin only)."""

    def test_create_menu_item_admin(self, client, admin_headers):
        """Admin can create a menu item."""
        resp = client.post("/api/menu", json={
            "name": "Test Dish",
            "category": "veg",
            "price": 199.0,
            "available": True,
            "description": "A test dish",
            "is_vegetarian": True,
            "is_featured": False,
            "spice_level": 1,
            "prep_time": 15,
        }, headers=admin_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "Test Dish"

    def test_create_menu_item_customer_forbidden(self, client, customer_headers):
        """Customer cannot create menu items."""
        resp = client.post("/api/menu", json={
            "name": "Test Dish",
            "category": "veg",
            "price": 199.0,
        }, headers=customer_headers)
        assert resp.status_code == 403

    def test_update_menu_item_admin(self, client, admin_headers):
        """Admin can update a menu item."""
        # First create
        create_resp = client.post("/api/menu", json={
            "name": "To Update",
            "category": "veg",
            "price": 100.0,
            "available": True,
        }, headers=admin_headers)
        item_id = create_resp.json()["id"]

        resp = client.put(f"/api/menu/{item_id}", json={
            "name": "Updated Dish",
            "category": "veg",
            "price": 250.0,
            "available": True,
        }, headers=admin_headers)
        assert resp.status_code == 200
        assert resp.json()["name"] == "Updated Dish"

    def test_delete_menu_item_admin(self, client, admin_headers):
        """Admin can delete a menu item."""
        create_resp = client.post("/api/menu", json={
            "name": "To Delete",
            "category": "veg",
            "price": 100.0,
            "available": True,
        }, headers=admin_headers)
        item_id = create_resp.json()["id"]

        resp = client.delete(f"/api/menu/{item_id}", headers=admin_headers)
        assert resp.status_code == 200

    def test_toggle_menu_availability_admin(self, client, admin_headers):
        """Admin can toggle menu item availability."""
        create_resp = client.post("/api/menu", json={
            "name": "Toggle Test",
            "category": "veg",
            "price": 100.0,
            "available": True,
        }, headers=admin_headers)
        item_id = create_resp.json()["id"]

        resp = client.patch(f"/api/menu/{item_id}/availability", headers=admin_headers)
        assert resp.status_code == 200
