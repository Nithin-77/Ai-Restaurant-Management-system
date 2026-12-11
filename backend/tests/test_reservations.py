"""Table reservation tests."""

import pytest


class TestReservations:
    """Reservation tests."""

    def test_create_reservation_customer(self, client, customer_headers):
        """Customer can create a reservation."""
        resp = client.post("/api/reservations", json={
            "customer_name": "Test Customer",
            "table_number": 5,
            "reservation_date": "2026-12-25",
            "reservation_time": "19:00",
            "guests": 4,
        }, headers=customer_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["guests"] == 4

    def test_get_my_reservations(self, client, customer_headers):
        """Customer can view their reservations."""
        resp = client.get("/api/reservations/mine", headers=customer_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_get_all_reservations_admin(self, client, admin_headers):
        """Admin can view all reservations."""
        resp = client.get("/api/reservations", headers=admin_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_reservation_past_date_rejected(self, client, customer_headers):
        """Reservation in the past is rejected."""
        resp = client.post("/api/reservations", json={
            "customer_name": "Past Test",
            "table_number": 1,
            "reservation_date": "2020-01-01",
            "reservation_time": "12:00",
            "guests": 2,
        }, headers=customer_headers)
        assert resp.status_code in (400, 422)
