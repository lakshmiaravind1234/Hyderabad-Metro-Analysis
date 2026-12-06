import streamlit as st

pg = st.navigation([
    st.Page("pages/Metro_Overview_Page.py", title="Metro Overview", icon="🚇"),
    st.Page("pages/Customer_Experience.py", title="Customer Experience", icon="👥"),
    st.Page("pages/Peak_hours_Operations.py", title="Peak Hours & Operations", icon="🚉"),
    st.Page("pages/Revenue_analysis.py", title="Revenue Analysis", icon="💰")
])

pg.run()