import streamlit as st

from src.database import (
    register_tables,
    get_tables
)

from src.metadata_validator import validate_metadata
from src.analytics_engine import analyze_question
from src.insight_engine import generate_insights

from config import MODEL_NAME


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Analytics Assistant",
    page_icon="📊",
    layout="wide"
)


# ============================================================
# 2. INITIALIZE DATABASE
# ============================================================

@st.cache_resource
def initialize_database():

    register_tables()

    validate_metadata()

    allowed_tables = get_tables()["name"].tolist()

    return allowed_tables


try:

    allowed_tables = initialize_database()

except Exception as e:

    st.error(f"Database initialization failed: {e}")

    st.stop()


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

    st.markdown(message["content"])

    if "data" not in message:
        return

    df = message["data"]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    if message.get("truncated"):

        st.warning(
            "Query results have been truncated."
        )

    with st.expander("Generated SQL"):

        st.code(
            message["sql"],
            language="sql"
        )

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

            with st.spinner("Generating and executing SQL..."):

                result = analyze_question(
                    question,
                    allowed_tables
                )

            with st.spinner("Analyzing query results..."):

                try:

                    insights = generate_insights(
                        question,
                        result
                    )

                except Exception:

                    insights = (
                        "Query executed successfully. "
                        "AI summary is unavailable."
                    )

            message = {
                "role": "assistant",
                "content": insights,
                "data": result["data"],
                "sql": result["sql"],
                "execution_time": result["execution_time"],
                "total_time": result["total_time"],
                "rows_returned": result["rows_returned"],
                "retry_count": result["retry_count"],
                "truncated": result["truncated"]
            }

            render_response(message)

            st.session_state.messages.append(message)

        except Exception as e:

            error_message = f"Unable to process question: {e}"

            st.error(error_message)

            st.session_state.messages.append({
                "role": "assistant",
                "content": error_message
            })