import streamlit as st
import pandas as pd
from database.db_manager import DatabaseManager
from datetime import date

# Initialize DB
db = DatabaseManager()

def render_expenses_page():
    st.header("💸 Manage Expenses")

    # --- Form to Add Expense ---
    with st.form("add_expense_form", clear_on_submit=True):
        st.subheader("Add New Expense")
        col1, col2 = st.columns(2)
        with col1:
            exp_date = st.date_input("Date", value=date.today())
            category = st.selectbox("Category", ["Food", "Travel", "Bills", "Shopping", "Others"])
        with col2:
            amount = st.number_input("Amount", min_value=0.0, step=0.01, format="%.2f")
            description = st.text_input("Description")

        submit = st.form_submit_button("Save Expense")
        if submit:
            if amount <= 0:
                st.error("Amount must be greater than zero.")
            else:
                data = {
                    "date": exp_date.strftime("%Y-%m-%d"),
                    "category": category,
                    "amount": amount,
                    "description": description
                }
                db.add_record("expenses", data)
                st.success("Expense saved successfully!")

    st.divider()

    # --- Manage Existing Expenses ---
    st.subheader("Recent Expenses")
    df = db.get_records("expenses")

    if not df.empty:
        # Use data_editor for modern management (available in newer Streamlit)
        edited_df = st.data_editor(
            df,
            num_rows="dynamic",
            key="expenses_editor",
            hide_index=False
        )

        # Check for deletions/updates if needed (Streamlit data_editor makes this easy)
        # However, for direct DB updates from data_editor, we need to handle changes.
        # For simplicity in this version, we provide a delete button per row.

        st.markdown("### Quick Delete")
        record_to_delete = st.selectbox("Select ID to delete", options=df['id'].tolist(), index=None, placeholder="Choose an ID")
        if st.button("Delete Selected Expense"):
            if record_to_delete:
                db.delete_record("expenses", record_to_delete)
                st.success(f"Expense ID {record_to_delete} deleted.")
                st.rerun()
            else:
                st.warning("Please select a valid ID.")
    else:
        st.info("No expenses recorded yet.")
