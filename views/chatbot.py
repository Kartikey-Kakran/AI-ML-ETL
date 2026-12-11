import streamlit as st

from src.database import (
    register_tables,
    get_tables
)

from src.metadata_validator import validate_metadata
from src.analytics_engine import analyze_question
from src.insight_engine import generate_insights

from config import MODEL_NAME

import pandas as pd

from src.visualization import (
    detect_chart,
    create_chart
)

from uuid import uuid4

from src.export_engine import (
    export_csv,
    export_excel
)

from src.chart_recommender import recommend_chart
from src.conversation_engine import rewrite_question

import traceback

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

# st.set_page_config(
#     page_title="AI Analytics Assistant",
#     page_icon="📊",
#     layout="wide"
# )


# ============================================================
# 2. INITIALIZE DATABASE
# ============================================================
#
# @st.cache_resource
# def initialize_database():
#
#     register_tables()
#
#     validate_metadata()
#
#     allowed_tables = get_tables()["name"].tolist()
#
#     return allowed_tables
#

# try:
#
#     allowed_tables = initialize_database()
#
# except Exception as e:
#
#     st.error(f"Database initialization failed: {e}")
#
#     st.stop()

allowed_tables = get_tables()["name"].tolist()

# ============================================================
# 3. SESSION STATE
# ============================================================

if "messages" not in st.session_state:

    st.session_state.messages = []


# ============================================================
# 4. SIDEBAR
# ============================================================

with st.sidebar:

    st.header("System Information")

    st.success("Database connected")

    st.write("**LLM Model:**")
    st.code(MODEL_NAME)

    st.write("**Query Engine:** DuckDB")

    st.metric(
        "Available Tables",
        len(allowed_tables)
    )

    with st.expander("Database Tables"):

        for table in allowed_tables:

            st.write(table)

    st.divider()

    st.header("AI Settings")

    use_conversation_context = st.checkbox(
        "Conversational memory",
        value=True
    )

    use_ai_charts = st.checkbox(
        "AI-powered chart selection",
        value=False
    )

    st.divider()

    if st.button(
        "Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()

# ============================================================
# 5. APPLICATION HEADER
# ============================================================

st.title("📊 AI Analytics Assistant")

st.caption(
    "Ask questions about your data using natural language."
)

# ============================================================
# 6. RENDER ASSISTANT RESPONSE
# ============================================================

def render_response(message):

    # --------------------------------------------------------
    # 6.1 Display AI insights
    # --------------------------------------------------------

    st.markdown(message["content"])

    # Error messages do not contain query results
    if "data" not in message:
        return

    df = message["data"]
    message_id = message["message_id"]

    # --------------------------------------------------------
    # 6.2 Display interpreted question
    # --------------------------------------------------------

    if (
        message.get("standalone_question")
        and message.get("original_question")
        != message.get("standalone_question")
    ):

        with st.expander("Interpreted Question"):

            st.write(
                message["standalone_question"]
            )

    # --------------------------------------------------------
    # 6.3 Handle empty results
    # --------------------------------------------------------

    if df.empty:

        st.info("No records found.")

    # --------------------------------------------------------
    # 6.4 Determine chart configuration
    # --------------------------------------------------------

    chart_config = message.get("chart_config")

    if chart_config is None:

        chart_config = detect_chart(df)

    # --------------------------------------------------------
    # 6.5 Display KPI or Plotly visualization
    # --------------------------------------------------------

    try:

        if chart_config["type"] == "kpi":

            metric = chart_config["y"]

            value = df[metric].iloc[0]

            if pd.isna(value):

                display_value = "N/A"

            elif float(value).is_integer():

                display_value = f"{int(value):,}"

            else:

                display_value = f"{value:,.2f}"

            st.metric(
                label=metric.replace("_", " ").title(),
                value=display_value
            )

        else:

            fig = create_chart(
                df,
                chart_config
            )

            if fig is not None:

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    key=f"chart_{message_id}"
                )

    except Exception as e:

        st.warning(
            f"Visualization unavailable: {e}"
        )

    # --------------------------------------------------------
    # 6.6 Display query results
    # --------------------------------------------------------

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    if message.get("truncated"):

        st.warning(
            "Query results have been truncated. "
            "Downloads contain only the returned rows."
        )

    # --------------------------------------------------------
    # 6.7 Export query results
    # --------------------------------------------------------

    if not df.empty:

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                label="Download CSV",
                data=export_csv(df),
                file_name=f"query_result_{message_id}.csv",
                mime="text/csv",
                key=f"csv_{message_id}",
                use_container_width=True
            )

        with col2:

            try:

                excel_data = export_excel(df)

                st.download_button(
                    label="Download Excel",
                    data=excel_data,
                    file_name=(
                        f"query_result_{message_id}.xlsx"
                    ),
                    mime=(
                        "application/vnd.openxmlformats-"
                        "officedocument.spreadsheetml.sheet"
                    ),
                    key=f"excel_{message_id}",
                    use_container_width=True
                )

            except Exception as e:

                st.warning(
                    f"Excel export unavailable: {e}"
                )

    # --------------------------------------------------------
    # 6.8 Display generated SQL
    # --------------------------------------------------------

    with st.expander("Generated SQL"):

        st.code(
            message["sql"],
            language="sql"
        )

    # --------------------------------------------------------
    # 6.9 Display performance metrics
    # --------------------------------------------------------

    with st.expander("Performance Metrics"):

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Execution Time",
            f'{message["execution_time"]:.2f}s'
        )

        col2.metric(
            "Generation + Execution",
            f'{message["total_time"]:.2f}s'
        )

        col3.metric(
            "Rows Returned",
            message["rows_returned"]
        )

        col4.metric(
            "SQL Retries",
            message["retry_count"]
        )

    # --------------------------------------------------------
    # 6.10 Display chart recommendation details
    # --------------------------------------------------------

    with st.expander("Chart Recommendation"):

        source = chart_config.get(
            "source",
            "rule_based"
        )

        if source == "ai":

            st.success("AI-generated chart recommendation")

        elif source == "rule_based_fallback":

            st.warning(
                "AI recommendation failed. "
                "Using rule-based visualization."
            )

        else:

            st.info("Rule-based chart recommendation")

        st.write(
            "**Chart type:**",
            chart_config.get("type", "table")
        )

        if chart_config.get("title"):
            st.write(
                "**Recommended title:**",
                chart_config["title"]
            )

        if chart_config.get("x"):
            st.write(
                "**X-axis:**",
                chart_config["x"]
            )

        if chart_config.get("y"):
            st.write(
                "**Y-axis / Metric:**",
                chart_config["y"]
            )

        if chart_config.get("explanation"):
            st.write(
                "**AI explanation:**",
                chart_config["explanation"]
            )

        if chart_config.get("fallback_reason"):
            st.write(
                "**Fallback reason:**",
                chart_config["fallback_reason"]
            )

        st.metric(
            "Recommendation Time",
            f'{chart_config.get("recommendation_time", 0):.2f}s'
        )

        with st.expander("Raw Chart Configuration"):

            st.json(chart_config)


# ============================================================
# 7. DISPLAY CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        if message["role"] == "assistant":

            render_response(message)

        else:

            st.markdown(message["content"])

# ============================================================
# 8. USER INPUT
# ============================================================

question = st.chat_input(
    "Ask a question about your data..."
)


# ============================================================
# 9. PROCESS QUESTION
# ============================================================

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.markdown(question)

    with st.chat_message("assistant"):

        try:

            # ------------------------------------------------
            # 9.1 Understand conversational context
            # ------------------------------------------------

            standalone_question = question

            if use_conversation_context:

                with st.spinner(
                    "Understanding conversation context..."
                ):

                    standalone_question = rewrite_question(
                        question,
                        st.session_state.messages[:-1]
                    )

            # ------------------------------------------------
            # 9.2 Generate and execute SQL
            # ------------------------------------------------

            with st.spinner(
                "Generating and executing SQL..."
            ):

                result = analyze_question(
                    standalone_question,
                    allowed_tables
                )

            # ------------------------------------------------
            # 9.3 Generate AI insights
            # ------------------------------------------------

            with st.spinner(
                "Analyzing query results..."
            ):

                try:

                    insights = generate_insights(
                        standalone_question,
                        result
                    )

                except Exception:

                    insights = (
                        "Query executed successfully. "
                        "AI summary is unavailable."
                    )

            # ------------------------------------------------
            # 9.4 Select visualization
            # ------------------------------------------------

            # ------------------------------------------------
            # 9.4 Select visualization
            # ------------------------------------------------

            if use_ai_charts:

                with st.spinner(
                        "Selecting the best visualization..."
                ):

                    chart_config = recommend_chart(
                        standalone_question,
                        result["data"]
                    )

            else:

                chart_config = {
                    **detect_chart(result["data"]),
                    "source": "rule_based",
                    "recommendation_time": 0
                }

            # ------------------------------------------------
            # 9.5 Prepare assistant response
            # ------------------------------------------------

            message = {
                "message_id": uuid4().hex,
                "role": "assistant",
                "content": insights,

                "original_question": question,
                "standalone_question": standalone_question,

                "data": result["data"],
                "sql": result["sql"],
                "chart_config": chart_config,

                "execution_time": result["execution_time"],
                "total_time": result["total_time"],
                "rows_returned": result["rows_returned"],
                "retry_count": result["retry_count"],
                "truncated": result["truncated"],
            }

            # ------------------------------------------------
            # 9.6 Render and save response
            # ------------------------------------------------

            render_response(message)

            st.session_state.messages.append(message)

        except Exception as e:

            traceback.print_exc()

            error_message = (
                f"Unable to process question: {e}"
            )

            st.error(error_message)

            st.session_state.messages.append({
                "role": "assistant",
                "content": error_message
            })