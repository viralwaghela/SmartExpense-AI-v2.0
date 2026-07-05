import json
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from ai_client import generate_ai_response
from expense_parser import load_expenses, save_expenses
from prompts import build_expense_analysis_prompt
from bank_import import load_bank_file, normalize_transactions
from expense_categorizer import categorize_transactions
from report_generator import create_financial_report
from excel_manager import (
    setup_workbook,
    save_expense_to_excel,
    save_bulk_expenses_to_excel,
    save_ai_insights_to_excel,
)


setup_workbook()


CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Entertainment",
    "Bills",
    "Health",
    "Education",
    "Subscriptions",
    "Other",
]

PAYMENT_METHODS = [
    "UPI",
    "Cash",
    "Credit Card",
    "Debit Card",
    "Net Banking",
    "Bank",
]


def parse_ai_response(response):
    try:
        return json.loads(response)
    except Exception:
        return None


def display_list(title, items):
    st.subheader(title)

    if items:
        for item in items:
            st.write(f"• {item}")
    else:
        st.info("No items found.")


def normalize_expenses(expenses):
    normalized = []

    for expense in expenses:
        normalized.append({
            "description": expense.get("description", ""),
            "amount": float(expense.get("amount", 0) or 0),
            "category": expense.get("category", "Other"),
            "payment_method": expense.get("payment_method", "UPI"),
            "is_recurring": bool(expense.get("is_recurring", False)),
            "created_at": expense.get("created_at", ""),
        })

    return normalized


def prepare_dataframe(expenses):
    df = pd.DataFrame(expenses)

    if df.empty:
        return df

    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["date"] = df["created_at"].dt.date
    df["month"] = df["created_at"].dt.strftime("%Y-%m")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)

    return df


def is_duplicate(existing_expenses, new_expense):
    for expense in existing_expenses:
        if (
            expense.get("description", "").lower().strip()
            == new_expense.get("description", "").lower().strip()
            and float(expense.get("amount", 0)) == float(new_expense.get("amount", 0))
            and str(expense.get("created_at", "")) == str(new_expense.get("created_at", ""))
        ):
            return True

    return False


def show_metric_cards(df):
    total_spent = df["amount"].sum()
    total_expenses = len(df)
    average_expense = df["amount"].mean()
    recurring_total = df[df["is_recurring"] == True]["amount"].sum()

    highest_expense = df["amount"].max()
    lowest_expense = df["amount"].min()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Spent", f"₹{total_spent:.2f}")
    col2.metric("Total Expenses", total_expenses)
    col3.metric("Average Expense", f"₹{average_expense:.2f}")
    col4.metric("Recurring Total", f"₹{recurring_total:.2f}")

    col5, col6 = st.columns(2)

    col5.metric("Highest Expense", f"₹{highest_expense:.2f}")
    col6.metric("Lowest Expense", f"₹{lowest_expense:.2f}")


def show_financial_dashboard(df):
    st.subheader("📊 Financial Dashboard")

    show_metric_cards(df)

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs([
        "📂 Category Analysis",
        "💳 Payment Analysis",
        "📅 Daily Trend",
        "🏆 Top Categories"
    ])

    with tab1:
        category_summary = df.groupby("category")["amount"].sum().reset_index()

        col1, col2 = st.columns(2)

        with col1:
            fig_bar = px.bar(
                category_summary,
                x="category",
                y="amount",
                title="Category-wise Spending"
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        with col2:
            fig_pie = px.pie(
                category_summary,
                names="category",
                values="amount",
                title="Expense Distribution"
            )
            st.plotly_chart(fig_pie, use_container_width=True)

    with tab2:
        payment_summary = df.groupby("payment_method")["amount"].sum().reset_index()

        payment_fig = px.pie(
            payment_summary,
            names="payment_method",
            values="amount",
            title="Spending by Payment Method"
        )

        st.plotly_chart(payment_fig, use_container_width=True)

    with tab3:
        daily_summary = df.groupby("date")["amount"].sum().reset_index()

        daily_fig = px.line(
            daily_summary,
            x="date",
            y="amount",
            markers=True,
            title="Daily Spending Trend"
        )

        st.plotly_chart(daily_fig, use_container_width=True)

    with tab4:
        top_categories = (
            df.groupby("category")["amount"]
            .sum()
            .reset_index()
            .sort_values(by="amount", ascending=False)
            .head(5)
        )

        st.dataframe(top_categories, use_container_width=True)

        top_fig = px.bar(
            top_categories,
            x="category",
            y="amount",
            title="Top 5 Expense Categories"
        )

        st.plotly_chart(top_fig, use_container_width=True)


st.set_page_config(
    page_title="SmartExpense AI",
    page_icon="💰",
    layout="wide"
)

st.title("💰 SmartExpense AI")
st.caption("Track. Analyze. Improve your spending with AI.")

expenses = normalize_expenses(load_expenses())

if "latest_ai_data" not in st.session_state:
    st.session_state.latest_ai_data = None

left, right = st.columns([1, 2])

with left:
    st.subheader("➕ Add Expense")

    with st.form("expense_form"):
        description = st.text_input("Description")
        amount = st.number_input("Amount", min_value=0.0, step=10.0)
        category = st.selectbox("Category", CATEGORIES)
        payment_method = st.selectbox("Payment Method", PAYMENT_METHODS)
        is_recurring = st.checkbox("Recurring Expense")

        submitted = st.form_submit_button("Add Expense", use_container_width=True)

        if submitted:
            if description.strip() == "":
                st.error("Please enter a description.")
            elif amount <= 0:
                st.error("Please enter an amount greater than 0.")
            else:
                expense = {
                    "description": description.strip(),
                    "amount": amount,
                    "category": category,
                    "payment_method": payment_method,
                    "is_recurring": is_recurring,
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }

                expenses.append(expense)
                save_expenses(expenses)
                save_expense_to_excel(expense)

                st.success("Expense added successfully!")
                st.rerun()

    st.divider()

    st.subheader("📥 Import Bank Statement")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx"]
    )

    st.caption("Required columns: date, description, amount")

    if uploaded_file is not None:
        if st.button("Import Transactions", use_container_width=True):
            try:
                bank_df = load_bank_file(uploaded_file)
                imported_transactions = normalize_transactions(bank_df)
                categorized_transactions = categorize_transactions(imported_transactions)

                new_count = 0
                duplicate_count = 0
                new_transactions = []

                for transaction in categorized_transactions:
                    if is_duplicate(expenses, transaction):
                        duplicate_count += 1
                    else:
                        expenses.append(transaction)
                        new_transactions.append(transaction)
                        new_count += 1

                save_expenses(expenses)
                save_bulk_expenses_to_excel(new_transactions)

                st.success(f"Imported {new_count} new transactions.")
                if duplicate_count > 0:
                    st.warning(f"Skipped {duplicate_count} duplicate transactions.")

                st.rerun()

            except Exception as error:
                st.error(f"Import failed: {error}")

    st.divider()

    st.subheader("🤖 AI Analysis")
    analyze_ai = st.button("Generate AI Spending Insights", use_container_width=True)

    st.subheader("📄 Report")
    generate_report = st.button("Generate Financial Report", use_container_width=True)

with right:
    if len(expenses) == 0:
        st.info("No expenses added yet.")
    else:
        df = prepare_dataframe(expenses)

        show_financial_dashboard(df)

        st.divider()

        st.subheader("🔍 Search Expenses")
        search = st.text_input("Search by description")

        if search:
            filtered_df = df[df["description"].str.lower().str.contains(search.lower(), na=False)]
        else:
            filtered_df = df

        st.subheader("📋 Expense History")
        st.dataframe(filtered_df, use_container_width=True)

if analyze_ai:
    st.divider()

    if len(expenses) == 0:
        st.error("Add at least one expense before generating AI insights.")
    else:
        prompt = build_expense_analysis_prompt(expenses)

        with st.spinner("Analyzing your spending with AI..."):
            ai_output = generate_ai_response(
                prompt,
                "You are a practical personal finance advisor."
            )

        ai_data = parse_ai_response(ai_output)

        st.session_state.latest_ai_data = ai_data

        st.subheader("🤖 AI Spending Insights")

        if ai_data:
            save_ai_insights_to_excel(ai_data)

            summary = ai_data.get("summary", {})

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("AI Total Expense", f"₹{float(summary.get('total_expense', 0)):.2f}")
            col2.metric("Highest Category", summary.get("highest_category", "N/A"))
            col3.metric("Largest Expense", summary.get("largest_expense", "N/A"))
            col4.metric("Recurring Total", f"₹{float(summary.get('recurring_total', 0)):.2f}")

            st.divider()

            tab1, tab2, tab3, tab4 = st.tabs([
                "📌 Insights",
                "⚠️ Risk Areas",
                "💡 Recommendations",
                "📊 Budget Suggestions"
            ])

            with tab1:
                display_list("Spending Patterns", ai_data.get("spending_patterns", []))

            with tab2:
                display_list("Risk Areas", ai_data.get("risk_areas", []))

            with tab3:
                display_list("Recommendations", ai_data.get("recommendations", []))

            with tab4:
                budget_suggestions = ai_data.get("budget_suggestions", [])

                if budget_suggestions:
                    budget_df = pd.DataFrame(budget_suggestions)
                    st.dataframe(budget_df, use_container_width=True)
                else:
                    st.info("No budget suggestions generated.")

            st.download_button(
                label="Download AI Spending Analysis JSON",
                data=json.dumps(ai_data, indent=4),
                file_name="smart_expense_ai_analysis.json",
                mime="application/json",
                use_container_width=True
            )

            st.success("AI insights saved to SmartExpense_DB.xlsx.")

        else:
            st.error("AI returned an invalid response. Showing raw output below.")

            st.text_area(
                "Raw AI Output",
                value=ai_output,
                height=400
            )

if generate_report:
    st.divider()

    if len(expenses) == 0:
        st.error("Add at least one expense before generating a report.")
    else:
        report_path = create_financial_report(
            expenses,
            st.session_state.latest_ai_data
        )

        with open(report_path, "rb") as file:
            st.download_button(
                label="Download Financial Report",
                data=file,
                file_name="SmartExpense_Financial_Report.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )

        st.success("Financial report generated successfully.")