

import os
import sys
import streamlit as st
from openai import AzureOpenAI
import pandas as pd
import openai
from langchain_openai import ChatOpenAI
from langchain_community.tools import Tool
#from langchain.agents import AgentExecutor
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from langchain.agents import create_agent
from langchain_community.llms import OpenAI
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

# Set your OpenAI API key
openai_api_key = st.secrets["openai_api_key"]  # or use openai.api_key = "YOUR_KEY"

st.title("Virtual Financial Advisor")

client = AzureOpenAI(
  api_key = openai_api_key,  # Put your DIAL API Key here
  api_version = "2024-12-01-preview",
  azure_endpoint = "https://genai-enabler-program123.openai.azure.com/"
)

deployment_name = "gpt-4o-mini-2024-07-18"

uploaded_file = st.file_uploader("Upload your transaction CSV", type="csv")

#Wrap your functions as agent tools

def summary_tool(df):
        summary = get_income_expense_summary(df)
        return f"Total income: {summary['total_income']}, Total expenses: {summary['total_expenses']}, Net savings: {summary['net_savings']}"

def trend_tool(df):
    trends = get_monthly_trends(df)
    return trends.to_string()

tools = [
    Tool(
        name="Financial Summary",
        func=lambda x: summary_tool(x),
        description="Provides a summary of income, expenses, and savings from a DataFrame."
    ),
    Tool(
        name="Monthly Trends",
        func=lambda x: trend_tool(x),
        description="Shows monthly income and expense trends from a DataFrame."
    ),
    # Add more tools as needed
]

#Initialized the Agent
llm = ChatOpenAI(temperature=0)
#from langchain.agents import initialize_agent

agent = create_agent(llm, tools)

if uploaded_file:
    df = load_data(uploaded_file)
    st.write("Sample Data", df.head())

    tabs = st.tabs([
        "Overall Financial Health",
        "Top Expense Categories",
        "Monthly Trends",
        "Risky Patterns Detection",
        "Simulation",
        "Personalized Advice",
        "Autonomous Agent"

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
        overspending, percent = detect_overspending(df)
        if overspending:
            st.warning(f"Overspending detected! Expenses are {percent}% of your income.")
        else:
            st.success(f"No overspending detected. Expenses are {percent}% of your income.")

        idle, amount = detect_idle_savings(df)
        if idle:
            st.warning(f"Idle savings detected: ${amount:.2f} not moved for several months.")
        else:
            st.success("No idle savings detected.")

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

        summary = get_income_expense_summary(df)
        months = len(df['date'].dt.month.unique())
        monthly_income = summary['total_income'] / months
        monthly_expenses = summary['total_expenses'] / months
        current_savings = monthly_income - monthly_expenses

        new_savings = current_savings * (1 + percent_increase / 100)
        new_expenses = monthly_income - new_savings
        new_savings_rate = (new_savings / monthly_income) * 100

        st.write(f"**If you save {percent_increase}% more each month:**")
        st.write(f"- New Monthly Savings: ${new_savings:,.2f}")
        st.write(f"- New Monthly Expenses: ${new_expenses:,.2f}")
        st.write(f"- New Savings Rate: {new_savings_rate:.2f}%")
        st.write(f"- Projected Annual Savings: ${new_savings * 12:,.2f}")
        st.info("This simulation assumes your income remains constant and you reduce expenses to increase savings.")

    # Tab 6: Personalized Advice (GenAI)
    def generate_financial_summary(df,client):
        summary = get_income_expense_summary(df)
        savings_rate = get_savings_rate(df)
        overspending, percent = detect_overspending(df)
        idle, amount = detect_idle_savings(df)
        large_exp = detect_large_expenses(df
)
        summary_text = (
            f"Total income: ${summary['total_income']:.2f}\n"
            f"Total expenses: ${summary['total_expenses']:.2f}\n"
            f"Net savings: ${summary['net_savings']:.2f}\n"
            f"Savings rate: {savings_rate:.2f}%\n"
            f"Overspending: {'Yes' if overspending else 'No'} (Expenses are {percent}% of income)\n"
            f"Idle savings: {'Yes' if idle else 'No'} (Amount: ${amount:.2f})\n"
            f"Large expenses detected: {not large_exp.empty}\n"
        )
        return summary_text

    # def get_personalized_advice(summary_text):
    #     prompt = (
    #         "You are a helpful financial advisor. Based on the following user's financial summary, "
    #         "provide 3 personalized, actionable pieces of advice to improve their financial health. "
    #         "Be specific and encouraging.\n\n"
    #         f"User's financial summary:\n{summary_text}"
    #     )

    #     client = openai.OpenAI(api_key=openai.api_key)  # or just openai.OpenAI() if api_key is set in env/secrets

    #     response = client.chat.completions.create(
    #     model="gpt-3.5-turbo",
    #     messages=[{"role": "user", "content": prompt}],
    #     max_tokens=300,
    #     temperature=0.7,
    #    )
    #     return response.choices[0].message.content




    def generate_advice(summary,client=client):
        # openai.api_type = "azure"
        # openai.api_base = "https://ai-proxy.lab.epam.com"  # e.g., "https://<your-resource-name>.openai.azure.com/"
        # openai.api_key = "dial-nconbmeh0rjh9ur6wnbmnrq5z20"
        # openai.api_version = "2024-02-01"
        

        prompt = f"Given this financial summary: {summary}, provide personalized advice."
        try:
            response = client.chat.completions.create(
                model="gpt-4o",  # This is your Azure deployment name
                temperature=0,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error: {e}"

    with tabs[5]:
        st.subheader("GenAI-Powered Personalized Advice")
        if st.button("Generate Advice"):
            with st.spinner("Generating advice..."):
                summary_text = generate_financial_summary(df,client)
                advice = generate_advice(summary_text,client)
                st.write(advice)

    with tabs[6]:  # Index 6 for the 7th tab
        st.subheader("Autonomous Financial Agent")
    user_query = st.text_area("Ask the agent a financial question or give a task:")

    if st.button("Run Agent"):
        with st.spinner("Agent is reasoning..."):
            try:
                # Pass DataFrame as input to agent tools
                    result = agent.invoke({"input": user_query, "df": df})                 
                    st.write(result)
            except Exception as e:
                st.error(f"Agent error: {e}")

else:
    st.info("Please upload a CSV file to begin analysis.")