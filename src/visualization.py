import pandas as pd
import plotly.express as px

from pandas.api.types import (
    is_numeric_dtype,
    is_datetime64_any_dtype,
    is_bool_dtype
)


def is_identifier(column):

    name = column.lower()

    return (
        name == "id"
        or name.endswith("_id")
        or name.endswith("_index")
    )


def detect_chart(df):

    if df.empty:
        return {"type": "none"}

    numeric_columns = [
        col for col in df.columns
        if is_numeric_dtype(df[col])
        and not is_bool_dtype(df[col])
        and not is_identifier(col)
    ]

    date_columns = [
        col for col in df.columns
        if is_datetime64_any_dtype(df[col])
    ]

    categorical_columns = [
        col for col in df.columns
        if not is_numeric_dtype(df[col])
        and col not in date_columns
        and not is_identifier(col)
    ]

    # Single value result
    if len(df) == 1 and len(numeric_columns) == 1:

        return {
            "type": "kpi",
            "y": numeric_columns[0]
        }

    # Time series
    if date_columns and numeric_columns:

        return {
            "type": "line",
            "x": date_columns[0],
            "y": numeric_columns[:3]
        }

    # Category-wise comparison
    if categorical_columns and numeric_columns:

        category = categorical_columns[0]

        if (
            len(df) <= 50
            and df[category].is_unique
        ):

            return {
                "type": "bar",
                "x": category,
                "y": numeric_columns[:3]
            }

    # Two numeric variables
    if (
        len(numeric_columns) == 2
        and not categorical_columns
        and len(df) > 1
    ):

        return {
            "type": "scatter",
            "x": numeric_columns[0],
            "y": numeric_columns[1]
        }

    return {"type": "table"}


def create_chart(df, chart_config):

    chart_type = chart_config["type"]

    if chart_type in ["none", "table", "kpi"]:
        return None

    x = chart_config["x"]
    y = chart_config["y"]

    if chart_type == "bar":

        fig = px.bar(
            df,
            x=x,
            y=y,
            barmode="group",
            title="Category-wise Comparison"
        )

    elif chart_type == "line":

        fig = px.line(
            df.sort_values(x),
            x=x,
            y=y,
            markers=True,
            title="Trend Analysis"
        )

    elif chart_type == "scatter":

        fig = px.scatter(
            df,
            x=x,
            y=y,
            title="Relationship Analysis"
        )

    else:
        return None

    fig.update_layout(
        height=420,
        margin=dict(
            l=20,
            r=20,
            t=50,
            b=20
        ),
        legend_title_text="Metrics",
        hovermode="closest"
    )

    return fig