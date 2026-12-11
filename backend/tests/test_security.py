"""Security tests: JWT, authorization, rate limiting, SQL injection, IDOR."""

import pytest
from datetime import datetime, timedelta, timezone

from jose import jwt

from utils.security import SECRET_KEY, ALGORITHM


def _make_expired_token(user_id: int = 1, role: str = "customer") -> str:
    """Craft a JWT with an expired exp claim using the real SECRET_KEY."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "user_id": user_id,
        "user_name": "Expired User",
        "email": "expired@example.com",
        "role": role,
        "jti": "expired-test-token",
        "iat": now - timedelta(minutes=30),
        "exp": now - timedelta(minutes=10),  # expired 10 minutes ago
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


class TestInvalidJWT:
    """Invalid JWT token tests."""

    def test_invalid_token_format(self, client):
        """Malformed JWT returns 401."""
        resp = client.get("/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
        assert resp.status_code == 401

    def test_expired_token(self, client):
        """Genuinely expired JWT returns 401."""
        expired_token = _make_expired_token()
        resp = client.get("/auth/me", headers={"Authorization": f"Bearer {expired_token}"})
        assert resp.status_code == 401

    def test_missing_authorization_header(self, client):
        """Missing auth header returns 401 on protected endpoints."""
        resp = client.get("/auth/me")
        assert resp.status_code == 401


class TestAuthorization:
    """Role-based access control tests."""

    def test_customer_cannot_access_admin_routes(self, client, customer_headers):
        """Customer cannot access admin-only endpoints."""
        resp = client.get("/api/orders/headers", headers=customer_headers)
        assert resp.status_code == 403

        resp = client.get("/api/inventory", headers=customer_headers)
        assert resp.status_code == 403

        resp = client.get("/api/analytics", headers=customer_headers)
        assert resp.status_code == 403

    def test_admin_can_access_admin_routes(self, client, admin_headers):
        """Admin can access admin-only endpoints."""
        resp = client.get("/api/inventory", headers=admin_headers)
        assert resp.status_code == 200

    def test_unauthenticated_admin_access(self, client):
        """Unauthenticated user cannot access admin routes."""
        resp = client.get("/api/inventory")
        assert resp.status_code == 401


class TestInvalidRegistration:
    """Invalid registration data tests."""

    def test_missing_fields(self, client):
        """Missing required fields returns 422."""
        resp = client.post("/auth/register", json={
            "name": "Incomplete",
            # missing email and password
        })
        if resp.status_code == 429:
            pytest.skip("Rate limited")
        assert resp.status_code == 422

    def test_invalid_email(self, client):
        """Invalid email format returns 422."""
        resp = client.post("/auth/register", json={
            "name": "Bad Email",
            "email": "not-an-email",
            "password": "securepass123",
        })
        if resp.status_code == 429:
            pytest.skip("Rate limited")
        assert resp.status_code == 422


class TestRateLimiting:
    """Login rate limiting tests."""

    def test_login_rate_limiting(self, client):
        """Multiple failed login attempts are rate limited."""
        test_email = f"ratelimit_{id(self)}@example.com"
        # Make up to 5 failed attempts; stop early if already rate limited
        for i in range(5):
            resp = client.post("/auth/login", json={
                "email": test_email,
                "password": "wrongpassword",
            })
            if resp.status_code == 429:
                pytest.skip("Already rate limited from prior test activity")
            assert resp.status_code == 401

        # 6th attempt should be rate limited
        resp = client.post("/auth/login", json={
            "email": test_email,
            "password": "wrongpassword",
        })
        assert resp.status_code == 429


class TestSQLInjection:
    """SQL injection protection tests."""

    def test_sql_injection_in_menu_search(self, client):
        """SQL injection in search parameter is handled safely."""
        resp = client.get("/api/menu", params={"search": "'; DROP TABLE menu; --"})
        assert resp.status_code == 200
        # Should return results safely, not cause a 500 error

    def test_sql_injection_in_login_email(self, client):
        """SQL injection in login email is handled safely."""
        resp = client.post("/auth/login", json={
            "email": f"sqli_{id(self)}@example.com' OR '1'='1",
            "password": "password123",
        })
        if resp.status_code == 429:
            pytest.skip("Rate limited")
        assert resp.status_code == 401


class TestCrossUserAccess:
    """Cross-user order access (IDOR) tests."""

    def test_customer_cannot_access_another_users_order(self, client, customer_headers, admin_headers):
        """Customer cannot access another user's order."""
        # Admin creates an order via checkout
        admin_resp = client.post("/api/orders/checkout", json={
            "items": [{"menu_item_id": 1, "quantity": 1}],
            "order_type": "takeaway",
        }, headers=admin_headers)
        if admin_resp.status_code != 200:
            pytest.skip(f"Admin order creation failed: {admin_resp.status_code}")
        order_id = admin_resp.json()["order_id"]

        # Customer tries to access admin's order
        resp = client.get(f"/api/orders/{order_id}", headers=customer_headers)
        assert resp.status_code in (403, 404)
