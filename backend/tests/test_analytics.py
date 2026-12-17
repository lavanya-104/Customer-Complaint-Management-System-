import pytest

def test_analytics_overview_as_admin(client, admin_headers, customer_headers):
    # Customer creates a complaint first so analytics has data
    client.post(
        "/api/complaints",
        json={"category": "Delivery Issue", "description": "Delivery delayed by 5 days without any tracking update."},
        headers=customer_headers
    )
    
    res = client.get("/api/analytics/overview", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()
    assert "kpis" in data or "totalComplaints" in data or "total_complaints" in data
    kpis = data.get("kpis", data)
    assert "totalComplaints" in kpis or "total_complaints" in kpis
    assert "resolvedComplaints" in kpis or "resolved_complaints" in kpis


def test_analytics_overview_customer_forbidden(client, customer_headers):
    res = client.get("/api/analytics/overview", headers=customer_headers)
    assert res.status_code == 403


def test_analytics_sentiment(client, admin_headers):
    res = client.get("/api/analytics/sentiment", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, (dict, list))


def test_analytics_categories(client, admin_headers):
    res = client.get("/api/analytics/categories", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, (dict, list))


def test_analytics_voc(client, admin_headers):
    # Test both /api/analytics/voc and /api/analytics/voice-of-customer
    res1 = client.get("/api/analytics/voc", headers=admin_headers)
    assert res1.status_code == 200
    data1 = res1.json()
    assert "frequentKeywords" in data1 or "trendingTopics" in data1 or "aiExecutiveSummary" in data1 or "keywords" in data1

    res2 = client.get("/api/analytics/voice-of-customer", headers=admin_headers)
    assert res2.status_code == 200
