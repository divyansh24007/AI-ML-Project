from __future__ import annotations

from fastapi.testclient import TestClient

from src.api.app import app

client = TestClient(app)


def test_health_and_root_html_serve_cleanly_without_user_profiles() -> None:
    hz = client.get("/healthz")
    assert hz.status_code == 200
    assert hz.json()["status"] == "ok"

    home = client.get("/")
    assert home.status_code == 200
    assert "CineRate" in home.text
    assert "Libre+Caslon+Display" in home.text
    assert "/static/hero.js" in home.text
    assert "Switch Profile" not in home.text

    css = client.get("/static/styles.css")
    assert css.status_code == 200
    assert "Libre Caslon Display" in css.text

    h = client.get("/api/v1/health")
    assert h.status_code == 200
    payload = h.json()
    assert payload["schema_version"] == 3
    assert payload["ratings_rows"] > 100000
    assert payload["bollywood_movies_count"] >= 25
    assert payload["bollywood_ratings_count"] >= 1000
    assert payload["best_model_name"]

    # User profile routes are intentionally removed
    assert client.get("/api/v1/users/1").status_code == 404
    assert client.get("/api/v1/recommend/1").status_code == 404


def test_posters_include_bollywood_and_realistic_scores() -> None:
    posters = client.get("/api/v1/posters")
    assert posters.status_code == 200
    pdata = posters.json()
    assert len(pdata["items"]) == 32
    bolly_items = [item for item in pdata["items"] if item["movie"]["industry"] == "Bollywood"]
    assert len(bolly_items) == 6
    for item in pdata["items"]:
        score = item["predicted_rating"]
        assert score is not None
        assert 0.5 <= score < 5.0


def test_search_predict_discover_insights_and_evaluation() -> None:
    sr = client.get("/api/v1/movies/search?q=tt0111161")
    assert sr.status_code == 200
    items = sr.json()["items"]
    assert len(items) == 1
    assert items[0]["movie_id"] == 318

    bolly_sr = client.get("/api/v1/movies/search?q=3%20Idiots&industry=Bollywood")
    assert bolly_sr.status_code == 200
    bolly_items = bolly_sr.json()["items"]
    assert any(item["movie_id"] == 73881 for item in bolly_items)

    # Shawshank Redemption (318) & 3 Idiots (73881) predictions stay realistic (not artificially pegged at 5.00)
    for mid in (318, 73881, 200001):
        pred = client.post(
            "/api/v1/predict",
            json={"movie_id": mid, "model_name": "Ensemble Consensus"},
        )
        assert pred.status_code == 200
        pr = pred.json()
        assert 0.5 <= pr["estimate"] < 5.0
        assert 0.5 <= pr["consensus_rating"] < 5.0
        assert len(pr["predictions_by_model"]) == 5
        assert len(pr["model_explanations"]) == 5
        assert pr["confidence_label"]
        assert pr["verdict_tier"]
        assert all(s["movie"]["movie_id"] != mid for s in pr["similar_movies"])

    disc = client.get("/api/v1/discover?industry=Bollywood&limit=12&min_ratings=5&sort_by=consensus")
    assert disc.status_code == 200
    disc_data = disc.json()
    assert disc_data["count"] == 12
    assert all(item["movie"]["industry"] == "Bollywood" for item in disc_data["items"])
    assert all(0.5 <= item["score"] < 5.0 for item in disc_data["items"])

    ins = client.get("/api/v1/insights")
    assert ins.status_code == 200
    ins_data = ins.json()
    assert ins_data["validation_report"]["tags_rows"] > 0
    assert ins_data["validation_report"]["bollywood_movies_count"] >= 25
    assert len(ins_data["bollywood_highlights"]) > 0

    ev = client.get("/api/v1/evaluation")
    assert ev.status_code == 200
    ev_data = ev.json()
    assert len(ev_data["primary_metrics"]) == 4
    assert len(ev_data["secondary_metrics"]) == 8
    assert len(ev_data["charts"]) >= 4
