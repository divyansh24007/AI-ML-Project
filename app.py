"""Thin Streamlit compatibility entrypoint delegating to src.frontend.streamlit_app."""
from __future__ import annotations

from src.frontend.streamlit_app import run_streamlit_app

if __name__ == "__main__":
    run_streamlit_app()
