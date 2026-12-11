import pandas as pd
import streamlit as st

from html import escape

# ============================================================
# 1. FORMAT VALUES
# ============================================================

def format_number(value):

    if pd.isna(value):
        return "N/A"

    return f"{int(value):,}"


def format_percentage(value):

    if pd.isna(value):
        return "N/A"

    return f"{float(value):.2f}%"


# ============================================================
# 2. KPI CARD
# ============================================================

def render_kpi(
    label,
    value,
    description=None,
    delta=None
):

    delta_html = ""

    if delta is not None:
        delta_html = (
            f'<div class="kpi-delta">'
            f'{escape(str(delta))}'
            f'</div>'
        )

    html = (
        '<div class="dashboard-kpi">'
        f'<div class="kpi-label">{escape(str(label))}</div>'
        f'<div class="kpi-value">{escape(str(value))}</div>'
        f'<div class="kpi-description">'
        f'{escape(str(description or ""))}'
        f'</div>'
        f'{delta_html}'
        '</div>'
    )

    st.html(html)


# ============================================================
# 3. SECTION HEADER
# ============================================================

def render_section_header(title, description=None):

    st.subheader(title)

    if description:

        st.caption(description)


# ============================================================
# 4. METRIC EXECUTION DETAILS
# ============================================================

def render_metric_details(result):

    with st.expander("Query execution details"):

        col1, col2 = st.columns(2)

        col1.metric(
            "Execution time",
            f"{result['execution_time']:.3f}s"
        )

        col2.metric(
            "Rows returned",
            result["rows_returned"]
        )

        st.code(
            result["sql"],
            language="sql"
        )

def apply_chart_theme(fig):

    fig.update_layout(
        template="plotly_white",

        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Arial",
            color="#252334",
            size=13
        ),

        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),

        margin=dict(
            l=20,
            r=20,
            t=45,
            b=20
        ),

        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_color="#252334"
        )
    )

    fig.update_xaxes(
        gridcolor="#ECEAF2",
        linecolor="#DCDCE3"
    )

    fig.update_yaxes(
        gridcolor="#ECEAF2",
        linecolor="#DCDCE3"
    )

    return fig