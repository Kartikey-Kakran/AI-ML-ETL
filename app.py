import streamlit as st
from config import BASE_DIR

from src.database import (
    register_tables,
    get_tables
)

from src.metadata_validator import (
    validate_metadata
)




# ============================================================
# 1. APPLICATION CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Survey Operations Portal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# LOAD GLOBAL STYLESHEET
# ============================================================

def load_css():

    css_path = BASE_DIR / "assets" / "style.css"

    if css_path.exists():

        css = css_path.read_text(
            encoding="utf-8"
        )

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )


load_css()

# ============================================================
# 2. INITIALIZE DATABASE
# ============================================================

@st.cache_resource
def initialize_database():

    register_tables()

    validate_metadata()

    tables = get_tables()["name"].tolist()

    return tables


try:

    allowed_tables = initialize_database()

except Exception as e:

    st.error(
        f"Database initialization failed: {e}"
    )

    st.stop()


# ============================================================
# 3. DEFINE APPLICATION PAGES
# ============================================================

overview_page = st.Page(
    "views/overview.py",
    title="Overview",
    icon=":material/dashboard:",
    default=True
)

sync_page = st.Page(
    "views/sync_monitor.py",
    title="Data Sync Monitor",
    icon=":material/sync:"
)

coverage_page = st.Page(
    "views/survey_coverage.py",
    title="Survey Coverage",
    icon=":material/monitoring:"
)

qc_page = st.Page(
    "views/manual_qc.py",
    title="Manual QC",
    icon=":material/fact_check:"
)

chatbot_page = st.Page(
    "views/chatbot.py",
    title="AI Chatbot",
    icon=":material/smart_toy:"
)


# ============================================================
# 4. NAVIGATION
# ============================================================

navigation = st.navigation(
    {
        "Operations": [
            overview_page,
            sync_page,
            coverage_page,
            qc_page
        ],

        "Advanced Analytics": [
            chatbot_page
        ]
    }
)


# ============================================================
# 5. SHARED SIDEBAR
# ============================================================

with st.sidebar:

    st.divider()

    st.subheader("System Information")

    st.caption("Analytics engine: DuckDB")

    st.caption("Storage: Parquet")

    st.caption(
        f"Registered tables: {len(allowed_tables)}"
    )

    st.success("Database initialized")

    with st.expander("Available tables"):

        for table in allowed_tables:

            st.text(table)


# ============================================================
# 6. RUN SELECTED PAGE
# ============================================================

navigation.run()