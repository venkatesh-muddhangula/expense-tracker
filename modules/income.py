import streamlit as st
import pandas as pd
from database.db_manager import DatabaseManager
from datetime import date

# Initialize DB
db = DatabaseManager()

def render_income_page():
    st.header("💰 Income Tracker")

    # --- Form to Add Income ---
    with st.form("add_income_form", clear_on_submit=True):
        st.subheader("Add New Income Source")
        col1, col2 = st.columns(2)
        with col1:
            inc_date = st.date_input("Date", value=date.today())
            source = st.text_input("Income Source (e.g. Salary, Freelance)")
        with col2:
            amount = st.number_input("Amount", min_value=0.0, step=0.01, format="%.2f")
            description = st.text_input("Description")

        submit = st.form_submit_button("Save Income")
        if submit:
            if not source:
                st.error("Please enter an income source.")
            elif amount <= 0:
                st.error("Amount must be greater than zero.")
            else:
                data = {
                    "date": inc_date.strftime("%Y-%m-%d"),
                    "source": source,
                    "amount": amount,
                    "description": description
                }
                db.add_record("income", data)
                st.success("Income saved successfully!")

    st.divider()

    # --- Manage Existing Income ---
    st.subheader("Recent Income")
    df = db.get_records("income")

    if not df.empty:
        st.dataframe(df, use_container_width=True)

        st.markdown("### Quick Delete")
        record_to_delete = st.selectbox("Select ID to delete", options=df['id'].tolist(), index=None, placeholder="Choose an ID")
        if st.button("Delete Selected Income"):
            if record_to_delete:
                db.delete_record("income", record_to_delete)
                st.success(f"Income ID {record_to_delete} deleted.")
                st.rerun()
            else:
                st.warning("Please select a valid ID.")
    else:
        st.info("No income recorded yet.")
