import json
import time
import ollama

from config import MODEL_NAME
from src.schemas import ChartResponse

from src.visualization import (
    detect_chart,
    is_identifier
)

from pandas.api.types import (
    is_numeric_dtype,
    is_datetime64_any_dtype,
    is_bool_dtype
)


def recommend_chart(question, df):

    start_time = time.perf_counter()

    fallback = detect_chart(df)

    # --------------------------------------------------------
    # Fallback with diagnostic information
    # --------------------------------------------------------

    def use_fallback(reason):

        print(f"AI chart fallback: {reason}")

        return {
            **fallback,
            "source": "rule_based_fallback",
            "fallback_reason": reason,
            "recommendation_time": (
                time.perf_counter() - start_time
            )
        }

    if df.empty:

        return use_fallback("No records available")

    # --------------------------------------------------------
    # Prepare result metadata
    # --------------------------------------------------------

    metadata = {
        "row_count": len(df),
        "columns": [
            {
                "name": col,
                "dtype": str(df[col].dtype),
                "unique_values": int(df[col].nunique()),
                "is_identifier": is_identifier(col)
            }
            for col in df.columns
        ]
    }

    prompt = f"""
You are a data visualization expert.

Recommend a suitable chart for the analytical question.

QUESTION:
{question}

RESULT METADATA:
{json.dumps(metadata)}

RULES:
- Use only the provided column names.
- Do not invent columns.
- Never use identifier columns as numeric metrics.
- Use KPI for a single numeric result.
- Use bar charts for category comparisons.
- Use line charts for chronological data.
- Use scatter plots for numeric relationships.
- Use table for detailed records.
- The y field must be a list of column names.
- Provide a meaningful title.
- Explain why the chart is appropriate.
- Do not generate Python code.
"""

    try:

        # ----------------------------------------------------
        # LLM recommendation
        # ----------------------------------------------------

        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": prompt
                }
            ],
            format=ChartResponse.model_json_schema(),
            options={
                "temperature": 0,
                "num_ctx": 4096,
                "num_predict": 512
            }
        )

        raw_response = response["message"]["content"]

        print("\nRaw AI chart recommendation:")
        print(raw_response)

        result = ChartResponse.model_validate_json(
            raw_response
        )

        # ----------------------------------------------------
        # Validate recommendation
        # ----------------------------------------------------

        config = {
            "type": result.chart_type,
            "title": result.title,
            "explanation": result.explanation,
            "source": "ai",
            "recommendation_time": (
                time.perf_counter() - start_time
            )
        }

        if result.chart_type == "table":

            return config

        if not result.y:

            return use_fallback(
                "No metric columns recommended"
            )

        for col in result.y:

            if col not in df.columns:

                return use_fallback(
                    f"Unknown metric column: {col}"
                )

            if (
                is_identifier(col)
                or not is_numeric_dtype(df[col])
                or is_bool_dtype(df[col])
            ):

                return use_fallback(
                    f"Invalid metric column: {col}"
                )

        # ----------------------------------------------------
        # KPI
        # ----------------------------------------------------

        if result.chart_type == "kpi":

            if len(df) != 1 or len(result.y) != 1:

                return use_fallback(
                    "KPI requires one row and one metric"
                )

            config["y"] = result.y[0]

            return config

        # ----------------------------------------------------
        # Validate X axis
        # ----------------------------------------------------

        if result.x not in df.columns:

            return use_fallback(
                f"Unknown X-axis column: {result.x}"
            )

        if result.x in result.y:

            return use_fallback(
                "X and Y columns overlap"
            )

        config["x"] = result.x

        # ----------------------------------------------------
        # Chart-specific validation
        # ----------------------------------------------------

        if result.chart_type == "bar":

            if len(df) > 50:

                return use_fallback(
                    "Too many categories for bar chart"
                )

            if not df[result.x].is_unique:

                return use_fallback(
                    "Category column contains duplicates"
                )

            config["y"] = result.y[:3]

        elif result.chart_type == "line":

            if not is_datetime64_any_dtype(df[result.x]):

                return use_fallback(
                    "X-axis is not a datetime column"
                )

            if not df[result.x].is_unique:

                return use_fallback(
                    "Time axis contains duplicate values"
                )

            config["y"] = result.y[:3]

        elif result.chart_type == "scatter":

            if (
                not is_numeric_dtype(df[result.x])
                or is_identifier(result.x)
                or is_bool_dtype(df[result.x])
            ):

                return use_fallback(
                    "Scatter plot requires a numeric X-axis"
                )

            config["y"] = result.y[0]

        print("\nValidated AI chart configuration:")
        print(config)

        return config

    except Exception as e:

        return use_fallback(
            f"{type(e).__name__}: {e}"
        )