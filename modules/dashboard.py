import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database.db_manager import DatabaseManager

# Initialize DB
db = DatabaseManager()

def render_dashboard():
    st.header("📊 Spending Analytics")

    # Fetch data
    df_exp = db.get_records("expenses")
    df_inc = db.get_records("income")

    # 1. KPIs Calculation
    total_income = df_inc['amount'].sum() if not df_inc.empty else 0.0
    total_expenses = df_exp['amount'].sum() if not df_exp.empty else 0.0
    balance = total_income - total_expenses

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Balance", f"${balance:,.2f}", delta=None)
    col2.metric("Total Income", f"${total_income:,.2f}")
    col3.metric("Total Expenses", f"${total_expenses:,.2f}", delta=f"-{total_expenses:,.2f}", delta_color="inverse")

    st.divider()

    # 2. Charts Row 1: Pie and Line
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Category Distribution")
        if not df_exp.empty:
            cat_df = df_exp.groupby('category')['amount'].sum().reset_index()
            fig_pie = px.pie(cat_df, values='amount', names='category',
                             hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
            fig_pie.update_layout(margin=dict(t=0, b=0, l=0, r=0))
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("Add expenses to see the distribution.")

    with chart_col2:
        st.subheader("Daily Spending Trend")
        if not df_exp.empty:
            df_exp['date'] = pd.to_datetime(df_exp['date'])
            daily_df = df_exp.groupby('date')['amount'].sum().reset_index()
            fig_line = px.line(daily_df, x='date', y='amount',
                               labels={'amount': 'Daily Spend ($)', 'date': 'Date'},
                               markers=True)
            fig_line.update_layout(margin=dict(t=0, b=0, l=0, r=0))
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.info("Add expenses to see the trend.")

    st.divider()

    # 3. Monthly Comparison (Bar Chart)
    st.subheader("Monthly Income vs Expenses")
    if not df_exp.empty or not df_inc.empty:
        # Prepare monthly data
        if not df_exp.empty:
            df_exp['month'] = pd.to_datetime(df_exp['date']).dt.to_period('M').astype(str)
            exp_monthly = df_exp.groupby('month')['amount'].sum().reset_index()
            exp_monthly.columns = ['Month', 'Expenses']
        else:
            exp_monthly = pd.DataFrame(columns=['Month', 'Expenses'])

        if not df_inc.empty:
            df_inc['month'] = pd.to_datetime(df_inc['date']).dt.to_period('M').astype(str)
            inc_monthly = df_inc.groupby('month')['amount'].sum().reset_index()
            inc_monthly.columns = ['Month', 'Income']
        else:
            inc_monthly = pd.DataFrame(columns=['Month', 'Income'])

        # Merge for comparison
        comparison_df = pd.merge(inc_monthly, exp_monthly, on='Month', how='outer').fillna(0)

        fig_bar = go.Figure(data=[
            go.Bar(name='Income', x=comparison_df['Month'], y=comparison_df['Income'], marker_color='#2ecc71'),
            go.Bar(name='Expenses', x=comparison_df['Month'], y=comparison_df['Expenses'], marker_color='#e74c3c')
        ])
        fig_bar.update_layout(barmode='group', margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("No data available for monthly comparison.")
