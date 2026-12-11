"""AI/ML module tests."""

import pytest


class TestAIRecommendations:
    """AI recommendation tests."""

    def test_get_my_recommendations(self, client, customer_headers):
        """Customer can get AI recommendations."""
        resp = client.get("/api/ai/recommend/me", headers=customer_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "has_history" in data or "distinct_dishes_ordered" in data

    def test_get_popular_dishes(self, client):
        """Popular dishes endpoint works."""
        resp = client.get("/api/ai/popular-dishes")
        assert resp.status_code == 200

    def test_recommend_by_customer_name(self, client, admin_headers):
        """Recommendations for a specific customer name."""
        resp = client.get("/api/ai/recommend/customer@gmail.com", headers=admin_headers)
        assert resp.status_code == 200


class TestSentimentAnalysis:
    """Sentiment analysis tests."""

    def test_sentiment_analysis(self, client, admin_headers):
        """Sentiment analysis endpoint works."""
        resp = client.post("/api/ai/sentiment", json={
            "text": "The food was delicious and service was great!",
        }, headers=admin_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "sentiment" in data

    def test_sentiment_summary(self, client, admin_headers):
        """Sentiment summary endpoint works."""
        resp = client.get("/api/ai/sentiment/summary", headers=admin_headers)
        assert resp.status_code == 200


class TestRevenueForecast:
    """Revenue prediction tests."""

    def test_revenue_forecast(self, client, admin_headers):
        """Revenue forecast endpoint works."""
        resp = client.get("/api/ai/revenue-forecast", headers=admin_headers)
        assert resp.status_code == 200


class TestDemandForecast:
    """Demand forecasting tests."""

    def test_demand_forecast(self, client, admin_headers):
        """Demand forecast endpoint works."""
        resp = client.get("/api/ai/demand-forecast", headers=admin_headers)
        assert resp.status_code == 200


class TestDynamicPricing:
    """Dynamic pricing tests."""

    def test_dynamic_pricing(self, client, admin_headers):
        """Dynamic pricing endpoint works."""
        resp = client.get("/api/ai/dynamic-pricing", headers=admin_headers)
        assert resp.status_code == 200


class TestWasteAnalytics:
    """Waste analytics tests."""

    def test_waste_analysis(self, client, admin_headers):
        """Waste analysis endpoint works."""
        resp = client.get("/api/ai/waste-analysis", headers=admin_headers)
        assert resp.status_code == 200
