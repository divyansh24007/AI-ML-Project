from __future__ import annotations

from fastapi.testclient import TestClient

from src.api.app import app

client = TestClient(app)


def test_health_and_root_html_serve_cleanly() -> None:
    hz = client.get("/healthz")
    assert hz.status_code == 200
    assert hz.json()["status"] == "ok"

    home = client.get("/")
    assert home.status_code == 200
    assert "CineRate" in home.text
    assert "Libre+Caslon+Display" in home.text
    assert "/static/hero.js" in home.text

    css = client.get("/static/styles.css")
    assert css.status_code == 200
    assert "Libre Caslon Display" in css.text

    h = client.get("/api/v1/health")
    assert h.status_code == 200
    payload = h.json()
    assert payload["ratings_rows"] > 100000
    assert payload["best_personalization_model"] == "Matrix Factorization (SVD)"


def test_posters_and_user_endpoints() -> None:
    posters = client.get("/api/v1/posters?user_id=1")
    assert posters.status_code == 200
    pdata = posters.json()
    assert len(pdata["items"]) == 32
    assert pdata["items"][0]["predicted_rating"] is not None

    u1 = client.get("/api/v1/users/1")
    assert u1.status_code == 200
    assert u1.json()["rating_count"] > 0

    u_missing = client.get("/api/v1/users/999999")
    assert u_missing.status_code == 404


def test_search_predict_recommend_insights_and_evaluation() -> None:
    sr = client.get("/api/v1/movies/search?q=tt0111161")
    assert sr.status_code == 200
    items = sr.json()["items"]
    assert len(items) == 1
    assert items[0]["movie_id"] == 318

    pred = client.post(
        "/api/v1/predict",
        json={"user_id": 1, "movie_id": 318, "model_name": "Matrix Factorization (SVD)"},
    )
    assert pred.status_code == 200
    pr = pred.json()
    assert 0.5 <= pr["estimate"] <= 5.0
    assert len(pr["predictions_by_model"]) == 4

    rec = client.get("/api/v1/recommend/1?limit=8&min_ratings=5")
    assert rec.status_code == 200
    assert len(rec.json()["items"]) == 8

    ins = client.get("/api/v1/insights")
    assert ins.status_code == 200
    assert ins.json()["validation_report"]["tags_rows"] > 0

    ev = client.get("/api/v1/evaluation")
    assert ev.status_code == 200
    ev_data = ev.json()
    assert len(ev_data["primary_metrics"]) == 4
    assert len(ev_data["secondary_metrics"]) == 8
    assert len(ev_data["charts"]) >= 4
