from __future__ import annotations

import streamlit as st

from models.db import import_dataset_if_needed, initialize_database
from models.prediction_model import bootstrap_model
from utils.style import apply_global_styles
from views.dashboard_view import show_dashboard_view
from views.history_view import show_history_view
from views.predict_view import show_predict_view


st.set_page_config(
    page_title="Food Delivery Delay Prediction System",
    page_icon="🍱",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    apply_global_styles()
    initialize_database()
    import_dataset_if_needed()
    bootstrap_model()

    st.sidebar.title("Food Delivery MVC System")
    st.sidebar.caption("Study-based analytics, database, and prediction workflow")

    page = st.sidebar.radio(
        "Navigate",
        ["Dashboard", "Predict Delivery", "Prediction History"],
    )

    st.sidebar.markdown("---")
    st.sidebar.info(
        "This build uses the real uploaded CSV columns. "
        "Features mentioned in the paper but missing from the CSV were not invented."
    )

    if page == "Dashboard":
        show_dashboard_view()
    elif page == "Predict Delivery":
        show_predict_view()
    else:
        show_history_view()


if __name__ == "__main__":
    main()