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
    try:
        df = load_data(uploaded_file)
        st.write("Sample Data", df.head())
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.stop()

    # Create tabs
    tabs = st.tabs([
        "Overall Financial Health",
        "Top Expense Categories",
        "Monthly Trends",
        "Risky Patterns Detection",
        "Simulation",
        "Personalized Advice"
    ])

    # Tab 1: Overall Financial Health
    with tabs[0]:
        summary = get_income_expense_summary(df)
        savings_rate = get_savings_rate(df)
        st.write(f"**Total Income:** ${summary['total_income']:,.2f}")
        st.write(f"**Total Expenses:** ${summary['total_expenses']:,.2f}")
        st.write(f"**Net Savings:** ${summary['net_savings']:,.2f}")
        st.write(f"**Savings Rate:** {savings_rate:.2f}%")

    # Tab 2: Top Expense Categories
    with tabs[1]:
        exp_cats = get_expense_categories(df)
        st.bar_chart(exp_cats)

    # Tab 3: Monthly Trends
    with tabs[2]:
        trends = get_monthly_trends(df)
        st.line_chart(trends.set_index('month')[['income', 'expenses']])

    # Tab 4: Risky Patterns Detection
    with tabs[3]:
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
    # Tab 5: Simulation
    with tabs[4]:
        st.subheader("Simulate Savings Increase")
        percent_increase = st.slider("Increase monthly savings by (%)", min_value=0, max_value=50, value=10, step=1)

        # Simulate scenario: increase savings by user input
        # Assume savings = income - expenses
        summary = get_income_expense_summary(df)
        monthly_income = summary['total_income'] / len(df['date'].dt.month.unique())
        monthly_expenses = summary['total_expenses'] / len(df['date'].dt.month.unique())
        current_savings = monthly_income - monthly_expenses

        # Calculate new savings
        new_savings = current_savings * (1 + percent_increase / 100)
        new_expenses = monthly_income - new_savings
        new_savings_rate = (new_savings / monthly_income) * 100

        st.write(f"**If you save {percent_increase}% more each month:**")
        st.write(f"- New Monthly Savings: ${new_savings:,.2f}")
        st.write(f"- New Monthly Expenses: ${new_expenses:,.2f}")
        st.write(f"- New Savings Rate: {new_savings_rate:.2f}%")

        # Optionally, show impact over a year
        st.write(f"- Projected Annual Savings: ${new_savings * 12:,.2f}")

        st.info("This simulation assumes your income remains constant and you reduce expenses to increase savings.")
    

else:
    st.info("Please upload a CSV file to begin analysis.")

   


