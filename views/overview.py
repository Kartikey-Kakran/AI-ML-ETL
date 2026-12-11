from datetime import datetime
from zoneinfo import ZoneInfo
from src.dashboard_components import apply_chart_theme
import pandas as pd
import plotly.express as px
import streamlit as st

from src.metric_engine import execute_metric

from src.dashboard_components import (
    format_number,
    format_percentage,
    render_kpi,
    render_section_header,
    render_metric_details
)


# ============================================================
# 1. PAGE HEADER
# ============================================================

st.title("Survey Operations Overview")

st.caption(
    "Monitor survey collection, validity, "
    "hourly performance and geographical coverage."
)

IST = ZoneInfo("Asia/Kolkata")


# ============================================================
# 2. EXECUTE METRICS
# ============================================================

try:

    with st.spinner("Loading survey metrics..."):

        summary_result = execute_metric(
            "survey_summary"
        )

        daily_result = execute_metric(
            "daily_counts"
        )

        district_result = execute_metric(
            "district_coverage"
        )

    summary_df = summary_result["data"]

    daily_df = daily_result["data"]

    district_df = district_result["data"]

except Exception as e:

    st.error(f"Unable to load dashboard: {e}")

    st.stop()


# ============================================================
# 3. DASHBOARD REFRESH INFORMATION
# ============================================================

col1, col2 = st.columns([4, 1])

with col1:

    st.caption(
        "Dashboard calculated at: "
        + datetime.now(IST).strftime(
            "%d %b %Y, %I:%M:%S %p IST"
        )
    )

with col2:

    if st.button(
        "Refresh data",
        width="stretch"
    ):

        st.rerun()


# ============================================================
# 4. KPI CARDS
# ============================================================

if summary_df.empty:

    st.warning("Survey summary is unavailable.")

    st.stop()

summary = summary_df.iloc[0]

col1, col2, col3 = st.columns(3)

with col1:

    render_kpi(
        label="Total surveys",
        value=format_number(
            summary["total_surveys"]
        ),
        description="All distinct survey IDs"
    )

with col2:

    render_kpi(
        label="Valid surveys",
        value=format_number(
            summary["valid_surveys"]
        ),
        description="Ready for survey = Yes"
    )

with col3:

    render_kpi(
        label="Valid survey rate",
        value=format_percentage(
            summary["valid_survey_percentage"]
        ),
        description="Valid surveys / Total surveys"
    )


# ============================================================
# 5. DAILY SURVEY COLLECTION
# ============================================================

st.divider()

render_section_header(
    "Daily Survey Collection",
    "Date-wise total and valid survey counts"
)

if not daily_df.empty:

    daily_df["survey_date"] = pd.to_datetime(
        daily_df["survey_date"]
    )

    daily_df = daily_df.sort_values(
        "survey_date"
    )

    available_periods = {
        "Last 7 days": 7,
        "Last 15 days": 15,
        "Last 30 days": 30,
        "All time": None
    }

    selected_period = st.segmented_control(
        "Select period",
        options=list(available_periods.keys()),
        default="Last 7 days",
        key="overview_daily_period"
    )

    days = available_periods.get(
        selected_period
    )

    filtered_daily_df = daily_df.copy()

    if days is not None:

        latest_date = daily_df["survey_date"].max()

        start_date = (
            latest_date
            - pd.Timedelta(days=days - 1)
        )

        filtered_daily_df = daily_df[
            daily_df["survey_date"] >= start_date
        ].copy()

    # Friendly chart labels
    chart_df = filtered_daily_df.rename(
        columns={
            "total_surveys": "Total surveys",
            "valid_surveys": "Valid surveys"
        }
    )

    # Create chart
    fig = px.line(
        chart_df,
        x="survey_date",
        y=[
            "Total surveys",
            "Valid surveys"
        ],
        markers=True,
        color_discrete_sequence=[
            "#523694",
            "#299D8F"
        ],
        labels={
            "survey_date": "Survey date",
            "value": "Survey count",
            "variable": ""
        }
    )

    fig = apply_chart_theme(fig)

    fig.update_layout(
        height=350,
        hovermode="x unified",
        legend_title_text=""
    )

    fig.update_traces(
        line=dict(width=2.5),
        marker=dict(size=6)
    )

    # Render the chart only once
    st.plotly_chart(
        fig,
        theme=None,
        width="stretch",
        key="overview_daily_chart"
    )

    with st.expander("View daily survey data"):

        st.dataframe(
            filtered_daily_df,
            hide_index=True,
            width="stretch"
        )

else:

    st.info("No daily survey data available.")


# ============================================================
# 6. HOURLY SURVEY COLLECTION
# ============================================================

st.divider()

render_section_header(
    "Hourly Survey Collection",
    "Monitor survey submissions throughout the day"
)

if not daily_df.empty:

    available_dates = sorted(
        daily_df["survey_date"]
        .dt.date
        .unique(),
        reverse=True
    )

    selected_date = st.selectbox(
        "Select survey date",
        options=available_dates,
        index=0,
        key="overview_hourly_date"
    )

    try:

        hourly_result = execute_metric(
            "hourly_counts",
            {
                "survey_date": selected_date.isoformat()
            }
        )

        hourly_df = hourly_result["data"]

        if not hourly_df.empty:

            fig = px.bar(
                hourly_df,
                x="survey_hour",
                y=[
                    "total_surveys",
                    "valid_surveys"
                ],
                barmode="group",
                labels={
                    "survey_hour": "Hour",
                    "value": "Survey count",
                    "variable": "Metric"
                },
                color_discrete_sequence=[
                    "#523694",
                    "#299D8F"
                ]
            )

            fig.update_layout(
                height=350,
                legend_title_text="",
                margin=dict(
                    l=10,
                    r=10,
                    t=20,
                    b=10
                )
            )
            fig = apply_chart_theme(fig)
            st.plotly_chart(
                fig,
                width="stretch",
                key="overview_hourly_chart",
                theme=None
            )

        else:

            st.info(
                "No hourly data for selected date."
            )

    except Exception as e:

        st.error(
            f"Unable to load hourly metrics: {e}"
        )


# ============================================================
# 7. DISTRICT-WISE COLLECTION
# ============================================================

st.divider()

render_section_header(
    "District-wise Survey Collection",
    "Compare survey counts and validity across districts"
)

if not district_df.empty:

    district_df = district_df.sort_values(
        "valid_surveys",
        ascending=False
    )

    st.dataframe(
        district_df[
            [
                "district_name",
                "total_surveys",
                "valid_surveys",
                "valid_percentage"
            ]
        ],
        column_config={
            "district_name": st.column_config.TextColumn(
                "District"
            ),
            "total_surveys": st.column_config.NumberColumn(
                "Total surveys",
                format="localized"
            ),
            "valid_surveys": st.column_config.NumberColumn(
                "Valid surveys",
                format="localized"
            ),
            "valid_percentage": st.column_config.ProgressColumn(
                "Valid percentage",
                min_value=0,
                max_value=100,
                format="%.2f%%"
            )
        },
        hide_index=True,
        width="stretch"
    )

    fig = px.bar(
        district_df.head(10).sort_values(
            "valid_surveys"
        ),
        x="valid_surveys",
        y="district_name",
        orientation="h",
        labels={
            "valid_surveys": "Valid surveys",
            "district_name": "District"
        },
        color_discrete_sequence=["#523694"]
    )

    fig.update_layout(
        height=400,
        margin=dict(
            l=10,
            r=10,
            t=20,
            b=10
        )
    )
    fig = apply_chart_theme(fig)
    st.plotly_chart(
        fig,
        width="stretch",
        key="overview_district_chart",
        theme=None
    )

else:

    st.info("District data is unavailable.")


# ============================================================
# 8. QUERY OBSERVABILITY
# ============================================================

st.divider()

with st.expander("Dashboard diagnostics"):

    diagnostics = pd.DataFrame([
        {
            "metric": result["metric_id"],
            "execution_time_seconds": result["execution_time"],
            "rows_returned": result["rows_returned"]
        }
        for result in [
            summary_result,
            daily_result,
            district_result
        ]
    ])

    st.dataframe(
        diagnostics,
        hide_index=True,
        width="stretch"
    )

    render_metric_details(summary_result)

    render_metric_details(daily_result)

    render_metric_details(district_result)