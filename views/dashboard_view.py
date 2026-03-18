from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from controllers.dashboard_controller import get_dashboard_data


DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def show_dashboard_view() -> None:
    data = get_dashboard_data()
    dataset_df = data["dataset_df"]
    history_df = data["history_df"]

    st.markdown(
        """
        <div class="hero-card">
            <h1 style="margin-bottom:8px;">Food Delivery Prediction Dashboard</h1>
            <p style="margin:0;">Study-aligned dashboard for order behavior, delivery status analysis, and machine-learning prediction performance.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Metric cards (unchanged)
    c1, c2, c3, c4 = st.columns(4)
    for col, label, value in [
        (c1, "Dataset Orders", data["total_dataset_orders"]),
        (c2, "Delayed Orders", data["delayed_orders"]),
        (c3, "Delivered Orders", data["delivered_orders"]),
        (c4, "Cancelled Orders", data["cancelled_orders"]),
    ]:
        col.markdown(f'<div class="metric-card"><div class="small-label">{label}</div><div class="big-value">{value:,}</div></div>', unsafe_allow_html=True)

    a1, a2, a3 = st.columns(3)
    a1.markdown(f'<div class="metric-card"><div class="small-label">Delay Rate</div><div class="big-value">{data["delay_rate"]:.2f}%</div></div>', unsafe_allow_html=True)
    a2.markdown(f'<div class="metric-card"><div class="small-label">Saved Predictions</div><div class="big-value">{data["total_predictions"]:,}</div></div>', unsafe_allow_html=True)
    a3.markdown(f'<div class="metric-card"><div class="small-label">Best Model</div><div class="big-value" style="font-size:1.3rem;">{data["best_model_name"]}</div></div>', unsafe_allow_html=True)

    left, right = st.columns(2)

    # --- Left column charts ---
    with left:
        # Pie chart: multiple colors (qualitative palette)
        status_df = dataset_df["delivery_status"].value_counts().reset_index()
        status_df.columns = ["Delivery Status", "Count"]
        fig = px.pie(
            status_df,
            names="Delivery Status",
            values="Count",
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Set3  # distinct colors
        )
        fig.update_layout(
            title=dict(text="Delivery Status Distribution", font=dict(size=16, color="#1e1e1e")),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", size=12),
            margin=dict(l=20, r=20, t=40, b=20),
            showlegend=False  # legend not needed because slices are labelled
        )
        st.plotly_chart(fig, use_container_width=True)

        # Top cities bar chart: each city gets its own color
        city_counts = dataset_df["city"].value_counts().head(10).reset_index()
        city_counts.columns = ["City", "Orders"]
        fig = px.bar(
            city_counts,
            x="City",
            y="Orders",
            color="City",                     # color by city
            color_discrete_sequence=px.colors.qualitative.Pastel  # nice palette
        )
        fig.update_layout(
            title=dict(text="Top Cities by Orders", font=dict(size=16, color="#1e1e1e")),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", size=12),
            margin=dict(l=20, r=20, t=40, b=20),
            showlegend=False                  # legend would be long; use x‑axis labels
        )
        fig.update_xaxes(showgrid=False)
        fig.update_yaxes(showgrid=True, gridcolor='#f0f0f0')
        st.plotly_chart(fig, use_container_width=True)

    # --- Right column charts ---
    with right:
        # Food category bar chart: each category gets its own color
        category_df = dataset_df["category"].value_counts().reset_index()
        category_df.columns = ["Category", "Count"]
        fig = px.bar(
            category_df,
            x="Category",
            y="Count",
            color="Category",                  # color by category
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig.update_layout(
            title=dict(text="Orders by Food Category", font=dict(size=16, color="#1e1e1e")),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", size=12),
            margin=dict(l=20, r=20, t=40, b=20),
            showlegend=False                  # use x‑axis labels
        )
        fig.update_xaxes(showgrid=False)
        fig.update_yaxes(showgrid=True, gridcolor='#f0f0f0')
        st.plotly_chart(fig, use_container_width=True)

        # Orders by day of week line chart (still single color – sequential)
        daily = dataset_df["order_dayofweek"].value_counts().sort_index().reset_index()
        daily.columns = ["Day Index", "Orders"]
        daily["Day"] = daily["Day Index"].apply(lambda x: DAYS[int(x)] if int(x) < len(DAYS) else str(x))
        fig = px.line(
            daily,
            x="Day",
            y="Orders",
            markers=True,
            color_discrete_sequence=['#2563eb']
        )
        fig.update_layout(
            title=dict(text="Orders by Day of Week", font=dict(size=16, color="#1e1e1e")),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", size=12),
            margin=dict(l=20, r=20, t=40, b=20)
        )
        fig.update_xaxes(showgrid=False)
        fig.update_yaxes(showgrid=True, gridcolor='#f0f0f0')
        st.plotly_chart(fig, use_container_width=True)

    # Model performance table (wrapped in a card)
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Model Performance Comparison")
    metrics_df = pd.DataFrame(data["metrics"]).T.reset_index().rename(columns={"index": "Model"})
    metric_cols = ["accuracy", "precision", "recall", "f1", "roc_auc"]
    metrics_df[metric_cols] = metrics_df[metric_cols].round(4)
    st.dataframe(metrics_df, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Top restaurants and city summary (two columns, each in a card)
    p1, p2 = st.columns(2)
    with p1:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Top Restaurants")
        st.dataframe(data["top_restaurants"], use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with p2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("City Summary")
        st.dataframe(data["city_summary"], use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Recent predictions if available
    if not history_df.empty:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Recent Prediction Records")
        st.dataframe(history_df.head(10), use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)