from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_home_serves_mobile_first_html():
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "city-select" in res.text
    assert "search-input" in res.text


def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "jobs_endpoint": "/jobs"}


def test_jobs_endpoint_filters():
    all_res = client.get("/jobs")
    assert all_res.status_code == 200
    assert len(all_res.json()) == 176

    pune_res = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert pune_res.status_code == 200
    data = pune_res.json()
    assert len(data) == 1
    assert data[0]["id"] == "J156"
