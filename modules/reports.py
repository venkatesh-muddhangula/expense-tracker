import streamlit as st
import pandas as pd
from database.db_manager import DatabaseManager
from datetime import date

# Initialize DB
db = DatabaseManager()

def render_reports_page():
    st.header("📋 Financial Reports")

    # --- Filters ---
    st.subheader("Filter Data")
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=date(2024, 1, 1))
    with col2:
        end_date = st.date_input("End Date", value=date.today())

    # Fetch data
    df_exp = db.get_records("expenses")
    df_inc = db.get_records("income")

    # Standardize dataframes for reports
    if not df_exp.empty:
        df_exp['type'] = 'Expense'
        df_exp = df_exp.rename(columns={'category': 'source_category'})
    else:
        df_exp = pd.DataFrame(columns=['id', 'date', 'source_category', 'amount', 'description', 'type'])

    if not df_inc.empty:
        df_inc['type'] = 'Income'
        df_inc = df_inc.rename(columns={'source': 'source_category'})
    else:
        df_inc = pd.DataFrame(columns=['id', 'date', 'source_category', 'amount', 'description', 'type'])

    # Combine and Filter
    full_df = pd.concat([df_inc, df_exp], ignore_index=True)

    if not full_df.empty:
        full_df['date'] = pd.to_datetime(full_df['date']).dt.date
        mask = (full_df['date'] >= start_date) & (full_df['date'] <= end_date)
        filtered_df = full_df.loc[mask].sort_values(by='date', ascending=False)

        st.dataframe(filtered_df, use_container_width=True)

        # --- Export to CSV ---
        csv = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Report as CSV",
            data=csv,
            file_name=f"expense_report_{start_date}_to_{end_date}.csv",
            mime="text/csv",
        )
    else:
        st.info("No transactions found for the selected range.")
