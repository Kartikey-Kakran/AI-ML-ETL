import streamlit as st

st.title("Data Sync Monitor")

st.caption(
    "Monitor synchronization between "
    "Tech DB and Analytics DB."
)

collection_tab, qc_tab = st.tabs([
    "Survey Collection",
    "Survey Manual QC"
])

with collection_tab:

    st.info(
        "Survey Collection reconciliation "
        "will be available after registering "
        "Tech DB metrics."
    )

with qc_tab:

    st.info(
        "Manual QC reconciliation "
        "will be implemented separately."
    )