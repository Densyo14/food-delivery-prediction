from __future__ import annotations

import streamlit as st
from datetime import datetime

from controllers.prediction_controller import get_prediction_options, make_prediction


def show_predict_view() -> None:
    meta = get_prediction_options()
    options = meta["select_options"]
    defaults = meta["defaults"]

    st.markdown(
        """
        <div class="hero-card">
            <h1 style="margin-bottom:8px;">Predict Delivery Delay</h1>
            <p style="margin:0;">Fill in order details to predict if delivery will be delayed.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("prediction_form"):
        col1, col2 = st.columns(2)

        with col1:
            city = st.selectbox("City", options["city"])
            restaurant_name = st.selectbox("Restaurant", options["restaurant_name"])
            dish_name = st.selectbox("Dish Name", options["dish_name"])

        with col2:
            quantity = st.number_input("Quantity", min_value=1, max_value=50, value=max(1, defaults["quantity"]))
            # Date input – user picks a date
            today = datetime.now().date()
            order_date = st.date_input("Order Date", value=today)

        submitted = st.form_submit_button("Run Prediction", use_container_width=True)

    if not submitted:
        return

    # Derive month and weekday from the chosen date
    order_month = order_date.month
    order_dayofweek = order_date.weekday()  # Monday=0, Sunday=6

    input_data = {
        "city": city,
        "restaurant_name": restaurant_name,
        "dish_name": dish_name,
        "quantity": int(quantity),
        "order_month": order_month,
        "order_dayofweek": order_dayofweek,
    }

    prediction, probability = make_prediction(input_data)
    risk = "High" if probability >= 0.70 else "Medium" if probability >= 0.40 else "Low"

    if prediction == "Delayed":
        st.error(f"Prediction Result: {prediction}")
    else:
        st.success(f"Prediction Result: {prediction}")

    st.caption(f"Prediction made using the **{meta['best_model_name']}** model (selected based on F1 score).")

    r1, r2, r3 = st.columns(3)
    with r1:
        st.metric("Delayed Probability", f"{probability * 100:.2f}%")
    with r2:
        st.metric("On-Time Probability", f"{(1 - probability) * 100:.2f}%")
    with r3:
        st.metric("Risk Level", risk)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Submitted Order Profile")
    st.json(input_data)
    st.markdown('</div>', unsafe_allow_html=True)