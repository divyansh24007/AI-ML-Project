from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from src.core.config import OUTPUT_DIR
from src.core.errors import DatasetSetupError
from src.db.catalog_repo import resolve_movie_query
from src.db.dataset_loader import load_dataset
from src.services.prediction import predict_movie
from src.services.recommendation import discover_movies
from src.services.training import train_and_save


def run_streamlit_app() -> None:
    """Render the Streamlit compatibility interface backed by CineRate services."""
    st.set_page_config(
        page_title="CineRate | Movie Rating Intelligence",
        page_icon="🎬",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
        .stApp { background: #0d1015; color: #f5f7fa; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    @st.cache_data(show_spinner="Loading MovieLens + Bollywood data...")
    def get_dataset():
        return load_dataset(download=True)

    @st.cache_resource(show_spinner="Loading or training ML models...")
    def get_bundle():
        return train_and_save(force=False)

    try:
        ds = get_dataset()
    except DatasetSetupError as exc:
        st.error("The dataset is unavailable.")
        st.code("python scripts/download_dataset.py\npython main.py --train\npython main.py --serve", language="powershell")
        st.write(str(exc))
        st.stop()

    bundle = get_bundle()

    with st.sidebar:
        st.markdown("## CineRate")
        st.caption("Streamlit Compatibility UI (Primary 3D UI runs via `python main.py --serve`)")
        page = st.radio(
            "Navigate",
            ["Movie Predictor", "Discover & Rank", "Data & Insights", "Model Evaluation", "About & Scope"],
            label_visibility="collapsed",
        )
        st.divider()
        st.caption(
            f"Movies: {ds.report.movies_count:,} "
            f"(Hollywood: {ds.report.hollywood_movies_count:,} · South: {ds.report.south_movies_count:,} · Bollywood: {ds.report.bollywood_movies_count:,})"
        )
        st.caption(f"Valid Ratings: {ds.report.ratings_valid_rows:,}")

    if page == "Movie Predictor":
        st.header("Movie Rating Predictor")
        with st.form("movie_search_form"):
            query = st.text_input("Search title, MovieLens ID, Bollywood/Hollywood/South Indian movie, or IMDb ID", placeholder="e.g. Oppenheimer, RRR, 3 Idiots, Inception, tt0111161")
            chosen_model = st.selectbox(
                "Prediction model",
                ["Ensemble Consensus", "Matrix Factorization (SVD)", "Ridge Regression", "Random Forest Regressor", "Global Mean Baseline"],
            )
            submitted = st.form_submit_button("Search & Predict", type="primary", width="stretch")

        if submitted:
            found = resolve_movie_query(query, ds.movies, ds.links, limit=25)
            st.session_state["st_search_results"] = found
            st.session_state["st_query_model"] = chosen_model

        found = st.session_state.get("st_search_results")
        if found is not None and not found.empty:
            if len(found) > 1:
                opts = {f"{r.title} · {r.industry} · {int(r.movie_count)} ratings": int(r.movieId) for r in found.itertuples()}
                chosen = st.selectbox("Choose match", list(opts.keys()))
                selected_movie = ds.movies[ds.movies["movieId"] == opts[chosen]].iloc[0]
            else:
                selected_movie = found.iloc[0]

            pred_res = predict_movie(
                bundle,
                selected_movie,
                model_name=st.session_state.get("st_query_model", "Ensemble Consensus"),
                movies_df=ds.movies,
            )
            if pred_res.ok and pred_res.value is not None:
                val = pred_res.value
                c1, c2, c3 = st.columns(3)
                c1.metric(f"Selected Estimate ({val.model_name})", f"{val.estimate:.2f} / 5")
                c2.metric("3-Model Consensus", f"{val.consensus_rating:.2f} / 5", val.verdict_tier)
                c3.metric("Dataset Community Avg", f"{float(selected_movie['movie_mean']):.2f} / 5", f"{int(selected_movie['movie_count']):,} ratings")
        elif submitted:
            st.warning("No matching movie found in catalogue.")

    elif page == "Discover & Rank":
        st.header("Discover & Rank Movies")
        industry_choice = st.selectbox("Industry", ["All", "Hollywood", "South Indian", "Bollywood", "Global"])
        genre_choice = st.selectbox("Genre", ["All"] + ds.genre_names)
        rec_res = discover_movies(bundle, ds.movies, limit=12, industry=industry_choice, genre=genre_choice)
        if rec_res.ok and rec_res.value:
            cols = st.columns(4)
            for idx, item in enumerate(rec_res.value):
                with cols[idx % 4]:
                    st.markdown(f"**{html.escape(item.movie.title)}**")
                    st.caption(f"{item.movie.industry} · {item.movie.year} · {' · '.join(item.movie.genres)}")
                    st.metric("Consensus Est", f"{item.score:.2f} / 5")
        else:
            st.info("No matching movies found.")

    elif page == "Data & Insights":
        st.header("Dataset Overview & Exploratory Analysis")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Valid Ratings", f"{ds.report.ratings_valid_rows:,}")
        k2.metric("New Hollywood / South", f"{ds.report.hollywood_movies_count} / {ds.report.south_movies_count}")
        k3.metric("Bollywood Titles", f"{ds.report.bollywood_movies_count:,}")
        k4.metric("Community Tags", f"{ds.report.tags_rows:,}")
        st.dataframe(ds.merged[["movieId", "title", "industry", "genres", "year", "rating"]].head(12), width="stretch", hide_index=True)

    elif page == "Model Evaluation":
        st.header("Model Training & Evaluation")
        metrics_df = pd.DataFrame(bundle["metrics"]).sort_values("RMSE")
        st.dataframe(metrics_df, width="stretch", hide_index=True)
        sec_df = pd.DataFrame(bundle.get("secondary_metrics", []))
        if not sec_df.empty:
            st.subheader("Secondary Splits (Temporal & Cold-User)")
            st.dataframe(sec_df, width="stretch", hide_index=True)
        for img_name in ("model_comparison.png", "actual_vs_predicted.png", "residual_distribution.png", "feature_importance.png"):
            p = OUTPUT_DIR / img_name
            if p.exists():
                st.image(str(p))

    elif page == "About & Scope":
        st.header("About CineRate")
        st.info("CineRate combines MovieLens latest-small with curated New Hollywood, South Indian, and Bollywood dataset extensions. It does not scrape IMDb or fetch live IMDb scores.")
