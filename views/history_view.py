from __future__ import annotations

import streamlit as st

from controllers.history_controller import edit_prediction_record, fetch_prediction_history, remove_prediction_record
from models.prediction_model import load_metadata


def show_history_view() -> None:
    st.markdown(
        """
        <div class="hero-card">
            <h1 style="margin-bottom:8px;">Prediction History</h1>
            <p style="margin:0;">Review, search, edit, delete, and export prediction records saved to SQLite.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    history_df = fetch_prediction_history()
    if history_df.empty:
        st.info("No prediction records yet. Run a prediction first.")
        return

    # Load metadata to get the best model name and options
    meta = load_metadata()
    st.caption(f"All predictions made using the **{meta['best_model_name']}** model (selected based on F1 score).")

    # Filters – only relevant columns
    f1, f2 = st.columns(2)
    prediction_filter = f1.selectbox("Filter by Prediction", ["All"] + sorted(history_df["prediction"].dropna().unique().tolist()))
    keyword = f2.text_input("Search by city, restaurant, or dish")

    filtered_df = history_df.copy()
    if prediction_filter != "All":
        filtered_df = filtered_df[filtered_df["prediction"] == prediction_filter]
    if keyword.strip():
        mask = (
            filtered_df["city"].astype(str).str.contains(keyword, case=False, na=False)
            | filtered_df["restaurant_name"].astype(str).str.contains(keyword, case=False, na=False)
            | filtered_df["dish_name"].astype(str).str.contains(keyword, case=False, na=False)
        )
        filtered_df = filtered_df[mask]

    # Select only the columns we want to display (the five features + prediction results)
    display_columns = [
        "id", "city", "restaurant_name", "dish_name", "quantity",
        "order_month", "order_dayofweek", "prediction", "delayed_probability", "created_at"
    ]
    # Ensure all columns exist (some may be missing in old records)
    existing_cols = [col for col in display_columns if col in filtered_df.columns]
    filtered_df_display = filtered_df[existing_cols]

    st.dataframe(filtered_df_display, use_container_width=True, hide_index=True)

    # Export only the displayed columns (optional)
    csv_data = filtered_df_display.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Export Filtered History to CSV",
        csv_data,
        file_name="prediction_history.csv",
        mime="text/csv",
        use_container_width=True,
    )

    # Edit/delete section (unchanged, already uses only the five features)
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Edit or Delete a Record")

    selectable_ids = filtered_df["id"].tolist()
    if not selectable_ids:
        st.warning("No records match the current filters.")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    selected_id = st.selectbox("Select Record ID", selectable_ids)
    row = history_df[history_df["id"] == selected_id].iloc[0]
    options = meta["select_options"]

    with st.form("edit_prediction_record_form"):
        c1, c2 = st.columns(2)
        with c1:
            city = st.selectbox("City", options["city"],
                                index=options["city"].index(str(row["city"])) if str(row["city"]) in options["city"] else 0)
            restaurant_name = st.selectbox("Restaurant", options["restaurant_name"],
                                           index=options["restaurant_name"].index(str(row["restaurant_name"])) if str(row["restaurant_name"]) in options["restaurant_name"] else 0)
            dish_name = st.selectbox("Dish Name", options["dish_name"],
                                     index=options["dish_name"].index(str(row["dish_name"])) if str(row["dish_name"]) in options["dish_name"] else 0)
            quantity = st.number_input("Quantity", min_value=1, max_value=50, value=int(row["quantity"]))

        with c2:
            order_month = st.selectbox("Order Month", list(range(1, 13)),
                                       index=max(0, int(row["order_month"]) - 1))
            order_dayofweek = st.selectbox("Order Day of Week",
                                           ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                                           index=int(row["order_dayofweek"]))
            # Convert day name back to number
            day_mapping = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}
            order_dayofweek_num = day_mapping[order_dayofweek]

        updated_input = {
            "city": city,
            "restaurant_name": restaurant_name,
            "dish_name": dish_name,
            "quantity": int(quantity),
            "order_month": int(order_month),
            "order_dayofweek": order_dayofweek_num,
        }

        b1, b2 = st.columns(2)
        update_clicked = b1.form_submit_button("Update Selected Record", use_container_width=True)
        delete_clicked = b2.form_submit_button("Delete Selected Record", use_container_width=True)

        if update_clicked:
            prediction, probability = edit_prediction_record(int(selected_id), updated_input)
            st.success(f"Record updated. New prediction: {prediction} ({probability * 100:.2f}%)")
            st.rerun()

        if delete_clicked:
            remove_prediction_record(int(selected_id))
            st.warning("Record deleted successfully.")
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)