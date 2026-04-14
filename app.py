import streamlit as st
from modules.expenses import render_expenses_page
from modules.income import render_income_page
from modules.dashboard import render_dashboard
from modules.reports import render_reports_page

# --- Page Configuration ---
st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# --- Sidebar Navigation ---
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Go to:",
    ["Dashboard", "Add Expense", "Income Tracker", "Reports"]
)

# --- Routing ---
if page == "Dashboard":
    render_dashboard()
elif page == "Add Expense":
    render_expenses_page()
elif page == "Income Tracker":
    render_income_page()
elif page == "Reports":
    render_reports_page()

# --- Footer ---
st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Quick Tips:**\n"
    "- Use 'Reports' to export CSVs\n"
    "- Total Balance is updated in real-time\n"
    "- Check the charts on the Dashboard"
)
