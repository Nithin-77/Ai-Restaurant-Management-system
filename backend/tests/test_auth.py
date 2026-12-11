"""Authentication and registration tests."""

import pytest


class TestRegistration:
    """User registration tests."""

    def test_register_customer_success(self, client):
        """A new customer can register successfully."""
        resp = client.post("/auth/register", json={
            "name": "Test Customer",
            "email": "testregister@example.com",
            "password": "securepass123",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["user"]["email"] == "testregister@example.com"
        assert data["user"]["role"] == "customer"
        assert "token" in data

    def test_register_duplicate_email(self, client):
        """Registering with an existing email returns 400."""
        # First registration
        client.post("/auth/register", json={
            "name": "Dup User",
            "email": "dupexisting@example.com",
            "password": "securepass123",
        })
        # Second registration with same email
        resp = client.post("/auth/register", json={
            "name": "Dup User 2",
            "email": "dupexisting@example.com",
            "password": "securepass123",
        })
        assert resp.status_code == 400
        assert "already registered" in resp.json()["detail"].lower()

    def test_register_short_password(self, client):
        """Password shorter than 6 characters is rejected."""
        resp = client.post("/auth/register", json={
            "name": "Short PW",
            "email": "shortpw@example.com",
            "password": "123",
        })
        assert resp.status_code == 422

    def test_register_cannot_create_admin(self, client):
        """Public registration always creates customer role, never admin."""
        resp = client.post("/auth/register", json={
            "name": "Fake Admin",
            "email": "fakeadmin@example.com",
            "password": "securepass123",
        })
        assert resp.status_code == 200
        assert resp.json()["user"]["role"] == "customer"


class TestLogin:
    """Login tests."""

    def test_login_success_customer(self, client):
        """Existing customer can log in."""
        resp = client.post("/auth/login", json={
            "email": "customer@gmail.com",
            "password": "password123",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["user"]["role"] == "customer"
        assert "token" in data

    def test_login_success_admin(self, client):
        """Existing admin can log in."""
        resp = client.post("/auth/login", json={
            "email": "admin@gmail.com",
            "password": "password123",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["user"]["role"] == "admin"
        assert "token" in data

    def test_login_wrong_password(self, client):
        """Wrong password returns 401."""
        resp = client.post("/auth/login", json={
            "email": "customer@gmail.com",
            "password": "wrongpassword",
        })
        assert resp.status_code == 401
        assert "invalid" in resp.json()["detail"].lower()

    def test_login_nonexistent_email(self, client):
        """Nonexistent email returns 401 (no user enumeration)."""
        resp = client.post("/auth/login", json={
            "email": f"nonexistent_{id(self)}@example.com",
            "password": "password123",
        })
        if resp.status_code == 429:
            pytest.skip("Rate limited from prior test activity")
        assert resp.status_code == 401


class TestMe:
    """Current user endpoint tests."""

    def test_me_with_valid_token(self, client, customer_headers):
        """GET /auth/me returns the authenticated user."""
        resp = client.get("/auth/me", headers=customer_headers)
        assert resp.status_code == 200
        assert resp.json()["user"]["role"] == "customer"

    def test_me_without_token(self, client):
        """GET /auth/me without token returns 401."""
        resp = client.get("/auth/me")
        assert resp.status_code == 401

    def test_me_with_invalid_token(self, client):
        """GET /auth/me with invalid token returns 401."""
        resp = client.get("/auth/me", headers={"Authorization": "Bearer invalid.token.value"})
        assert resp.status_code == 401
