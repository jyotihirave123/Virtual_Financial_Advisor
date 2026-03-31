import streamlit as st
import pandas as pd
from src.data_loader import load_data
from src.trend_detection import (
    get_income_expense_summary,
    get_savings_rate,
    get_monthly_trends,
    get_expense_categories,
    detect_overspending,
    detect_idle_savings,
    detect_large_expenses
)

st.title("Virtual Financial Advisor")

uploaded_file = st.file_uploader("Upload your transaction CSV", type="csv")

if uploaded_file:
    df = load_data(uploaded_file)
    st.write("Sample Data", df.head())

    # Analysis
    summary = get_income_expense_summary(df)
    savings_rate = get_savings_rate(df)
    st.subheader("Overall Financial Health")
    st.write(f"**Total Income:** ${summary['total_income']:.2f}")
    st.write(f"**Total Expenses:** ${summary['total_expenses']:.2f}")
    st.write(f"**Net Savings:** ${summary['net_savings']:.2f}")
    st.write(f"**Savings Rate:** {savings_rate}%")

    # Expense Categories
    st.subheader("Top Expense Categories")
    exp_cats = get_expense_categories(df)
    st.bar_chart(exp_cats)

    # Monthly Trends
    st.subheader("Monthly Income & Expenses")
    trends = get_monthly_trends(df)
    st.line_chart(trends.set_index('month')[['income', 'expenses']])

    # Risky Patterns Detection
    st.subheader("Risky Patterns Detection")

    # Overspending
    overspending, percent = detect_overspending(df)
    if overspending:
        st.warning(f"Overspending detected! Expenses are {percent}% of your income.")
    else:
        st.success(f"No overspending detected. Expenses are {percent}% of your income.")

    # Idle Savings
    idle, amount = detect_idle_savings(df)
    if idle:
        st.warning(f"Idle savings detected: ${amount:.2f} not moved for several months.")
    else:
        st.success("No idle savings detected.")

    # Large Expenses
    large_exp = detect_large_expenses(df)
    if not large_exp.empty:
        st.warning("Unusually large expenses detected:")
        st.dataframe(large_exp[['date', 'category', 'amount', 'merchant', 'description']])
    else:
        st.success("No unusually large expenses detected.")

else:
    st.info("Please upload a CSV file to begin analysis.")