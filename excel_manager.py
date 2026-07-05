from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment
from datetime import datetime
import os


EXCEL_FILE = "SmartExpense_DB.xlsx"


def setup_workbook():
    if os.path.exists(EXCEL_FILE):
        return

    workbook = Workbook()

    expenses_sheet = workbook.active
    expenses_sheet.title = "Expenses"
    expenses_sheet.append([
        "Description",
        "Amount",
        "Category",
        "Payment Method",
        "Recurring",
        "Created At"
    ])

    insights_sheet = workbook.create_sheet("AI Insights")
    insights_sheet.append([
        "Total Expense",
        "Highest Category",
        "Largest Expense",
        "Recurring Total",
        "Spending Patterns",
        "Risk Areas",
        "Recommendations",
        "Created At"
    ])

    budget_sheet = workbook.create_sheet("Budget Recommendations")
    budget_sheet.append([
        "Category",
        "Suggested Budget",
        "Reason",
        "Created At"
    ])

    for sheet in workbook.worksheets:
        format_sheet(sheet)

    workbook.save(EXCEL_FILE)


def save_expense_to_excel(expense):
    setup_workbook()

    workbook = load_workbook(EXCEL_FILE)
    sheet = workbook["Expenses"]

    sheet.append([
        expense.get("description", ""),
        float(expense.get("amount", 0)),
        expense.get("category", ""),
        expense.get("payment_method", ""),
        "Yes" if expense.get("is_recurring") else "No",
        expense.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    ])

    format_sheet(sheet)
    workbook.save(EXCEL_FILE)


def save_bulk_expenses_to_excel(expenses):
    for expense in expenses:
        save_expense_to_excel(expense)


def save_ai_insights_to_excel(ai_data):
    setup_workbook()

    workbook = load_workbook(EXCEL_FILE)

    summary = ai_data.get("summary", {})
    insights_sheet = workbook["AI Insights"]

    insights_sheet.append([
        summary.get("total_expense", 0),
        summary.get("highest_category", "N/A"),
        summary.get("largest_expense", "N/A"),
        summary.get("recurring_total", 0),
        "\n".join(ai_data.get("spending_patterns", [])),
        "\n".join(ai_data.get("risk_areas", [])),
        "\n".join(ai_data.get("recommendations", [])),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ])

    budget_sheet = workbook["Budget Recommendations"]

    for item in ai_data.get("budget_suggestions", []):
        budget_sheet.append([
            item.get("category", ""),
            item.get("suggested_budget", ""),
            item.get("reason", ""),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ])

    for sheet in workbook.worksheets:
        format_sheet(sheet)

    workbook.save(EXCEL_FILE)


def format_sheet(sheet):
    for cell in sheet[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")

    sheet.freeze_panes = "A2"

    for column in sheet.columns:
        max_length = 0
        column_letter = column[0].column_letter

        for cell in column:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))

            cell.alignment = Alignment(wrap_text=True, vertical="top")

        sheet.column_dimensions[column_letter].width = min(max_length + 2, 55)