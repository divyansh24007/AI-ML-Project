from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from src.core.config import OUTPUT_DIR
from src.core.errors import DatasetSetupError
from src.db.catalog_repo import get_user_profile_summary, resolve_movie_query
from src.db.dataset_loader import load_dataset
from src.services.prediction import predict_user_movie
from src.services.recommendation import recommend_for_user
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
        .stApp { background: #101216; color: #f4f6f8; }
        .metric-card { background:#1a1f27; border:1px solid rgba(255,255,255,.11); padding:1rem; border-radius:12px; }
        .metric-label { color:#b7c0cc; font-size:.75rem; text-transform:uppercase; letter-spacing:.08em; }
        .metric-value { color:#f4f6f8; font-size:1.65rem; font-weight:700; margin-top:.25rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    @st.cache_data(show_spinner="Loading MovieLens data...")
    def get_dataset():
        return load_dataset(download=True)

    @st.cache_resource(show_spinner="Loading or training ML models...")
    def get_bundle():
        return train_and_save(force=False)

    try:
        ds = get_dataset()
    except DatasetSetupError as exc:
        st.error("The MovieLens dataset is unavailable.")
        st.code("python scripts/download_dataset.py\npython main.py --train\npython main.py --serve", language="powershell")
        st.write(str(exc))
        st.stop()

    bundle = get_bundle()

    with st.sidebar:
        st.markdown("## CineRate")
        st.caption("Streamlit Compatibility UI (Primary 3D UI runs via `python main.py --serve`)")
        page = st.radio(
            "Navigate",
            ["Movie Predictor", "For You", "Data & Insights", "Model Evaluation", "About & Scope"],
            label_visibility="collapsed",
        )
        st.divider()
        selected_user = st.selectbox("MovieLens User ID", bundle["user_ids"], index=0)
        profile_res = get_user_profile_summary(int(selected_user), ds.ratings, ds.movies)
        if profile_res.ok and profile_res.value is not None:
            p = profile_res.value
            st.caption(
                f"User #{p.user_id} · {p.rating_count} ratings · Mean ★ {p.mean_rating:.2f} · "
                f"Top: {', '.join(p.top_genres) or 'N/A'}"
            )

    if page == "Movie Predictor":
        st.header("Find a Movie & Predict Rating")
        with st.form("movie_search_form"):
            query = st.text_input("Search title, MovieLens ID, or IMDb ID", placeholder="e.g. Shawshank or tt0111161")
            chosen_model = st.selectbox(
                "Prediction model",
                ["Matrix Factorization (SVD)", "Ridge Regression", "Random Forest Regressor", "Global Mean Baseline"],
            )
            submitted = st.form_submit_button("Search & Predict", type="primary", width="stretch")

        if submitted:
            found = resolve_movie_query(query, ds.movies, ds.links, limit=25)
            st.session_state["st_search_results"] = found
            st.session_state["st_query_model"] = chosen_model

        found = st.session_state.get("st_search_results")
        if found is not None and not found.empty:
            if len(found) > 1:
                opts = {f"{r.title} · ID {int(r.movieId)} · {int(r.movie_count)} ratings": int(r.movieId) for r in found.itertuples()}
                chosen = st.selectbox("Choose match", list(opts.keys()))
                selected_movie = ds.movies[ds.movies["movieId"] == opts[chosen]].iloc[0]
            else:
                selected_movie = found.iloc[0]

            pred_res = predict_user_movie(
                bundle,
                int(selected_user),
                selected_movie,
                ratings=ds.ratings,
                model_name=st.session_state.get("st_query_model", "Matrix Factorization (SVD)"),
            )
            if pred_res.ok and pred_res.value is not None:
                val = pred_res.value
                c1, c2, c3 = st.columns(3)
                c1.metric(f"Model Estimate ({val.model_name})", f"{val.estimate:.2f} / 5")
                if val.actual_rating is not None:
                    c2.metric("Actual Historical Rating", f"{val.actual_rating:.1f} / 5", val.actual_rating_source)
                else:
                    c2.metric("Actual Historical Rating", "Not rated")
                c3.metric("MovieLens Community Avg", f"{float(selected_movie['movie_mean']):.2f} / 5", f"{int(selected_movie['movie_count']):,} ratings")
        elif submitted:
            st.warning("No matching movie found in MovieLens latest-small.")

    elif page == "For You":
        st.header(f"Personalized Recommendations for User #{selected_user}")
        st.caption("Ranked via Matrix Factorization (SVD). Already-rated titles are excluded.")
        genre_choice = st.selectbox("Filter by genre", ["All"] + ds.genre_names)
        rec_res = recommend_for_user(bundle, int(selected_user), ds.movies, ds.ratings, limit=12, genre=genre_choice)
        if rec_res.ok and rec_res.value:
            cols = st.columns(4)
            for idx, item in enumerate(rec_res.value):
                with cols[idx % 4]:
                    st.markdown(f"**{html.escape(item.movie.title)}**")
                    st.caption(f"{item.movie.year} · {' · '.join(item.movie.genres)}")
                    st.metric("SVD Est", f"{item.score:.2f} / 5")
        else:
            st.info("No matching unseen recommendations.")

    elif page == "Data & Insights":
        st.header("Dataset Overview & Exploratory Analysis")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Valid Ratings", f"{ds.report.ratings_valid_rows:,}")
        k2.metric("Movies", f"{ds.report.movies_count:,}")
        k3.metric("Users", f"{ds.report.users_count:,}")
        k4.metric("Community Tags", f"{ds.report.tags_rows:,}")
        st.dataframe(ds.merged[["userId", "movieId", "title", "genres", "year", "rating"]].head(12), width="stretch", hide_index=True)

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
        st.info("CineRate uses MovieLens latest-small ratings only. It does not scrape IMDb or fetch live IMDb scores.")
