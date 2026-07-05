from datetime import datetime
from docx import Document
from docx.shared import Pt


def add_heading(document, text, level=1):
    document.add_heading(text, level=level)


def add_list(document, title, items):
    document.add_heading(title, level=2)

    if items:
        for item in items:
            document.add_paragraph(str(item), style="List Bullet")
    else:
        document.add_paragraph("No data available.")


def add_expense_table(document, expenses):
    document.add_heading("Expense Table", level=1)

    if not expenses:
        document.add_paragraph("No expenses available.")
        return

    table = document.add_table(rows=1, cols=5)
    table.style = "Table Grid"

    headers = ["Description", "Amount", "Category", "Payment Method", "Recurring"]

    for index, header in enumerate(headers):
        table.rows[0].cells[index].text = header

    for expense in expenses:
        row = table.add_row().cells
        row[0].text = str(expense.get("description", ""))
        row[1].text = f"₹{float(expense.get('amount', 0)):.2f}"
        row[2].text = str(expense.get("category", ""))
        row[3].text = str(expense.get("payment_method", ""))
        row[4].text = "Yes" if expense.get("is_recurring") else "No"


def create_financial_report(expenses, ai_data=None):
    file_name = "SmartExpense_Financial_Report.docx"

    total_spent = sum(float(expense.get("amount", 0)) for expense in expenses)
    total_expenses = len(expenses)
    recurring_total = sum(
        float(expense.get("amount", 0))
        for expense in expenses
        if expense.get("is_recurring")
    )

    document = Document()

    document.add_heading("SmartExpense AI Financial Report", 0)
    document.add_paragraph(f"Generated At: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    add_heading(document, "Executive Summary", 1)
    document.add_paragraph(f"Total Expenses Tracked: {total_expenses}")
    document.add_paragraph(f"Total Amount Spent: ₹{total_spent:.2f}")
    document.add_paragraph(f"Recurring Expense Total: ₹{recurring_total:.2f}")

    if ai_data:
        summary = ai_data.get("summary", {})

        add_heading(document, "AI Summary", 1)
        document.add_paragraph(f"AI Total Expense: ₹{float(summary.get('total_expense', 0)):.2f}")
        document.add_paragraph(f"Highest Category: {summary.get('highest_category', 'N/A')}")
        document.add_paragraph(f"Largest Expense: {summary.get('largest_expense', 'N/A')}")
        document.add_paragraph(f"Recurring Total: ₹{float(summary.get('recurring_total', 0)):.2f}")

        add_list(document, "Spending Patterns", ai_data.get("spending_patterns", []))
        add_list(document, "Risk Areas", ai_data.get("risk_areas", []))
        add_list(document, "Recommendations", ai_data.get("recommendations", []))

        budget_suggestions = ai_data.get("budget_suggestions", [])

        document.add_heading("Budget Suggestions", level=2)

        if budget_suggestions:
            table = document.add_table(rows=1, cols=3)
            table.style = "Table Grid"

            table.rows[0].cells[0].text = "Category"
            table.rows[0].cells[1].text = "Suggested Budget"
            table.rows[0].cells[2].text = "Reason"

            for suggestion in budget_suggestions:
                row = table.add_row().cells
                row[0].text = str(suggestion.get("category", ""))
                row[1].text = str(suggestion.get("suggested_budget", ""))
                row[2].text = str(suggestion.get("reason", ""))
        else:
            document.add_paragraph("No budget suggestions available.")

    add_expense_table(document, expenses)

    for paragraph in document.paragraphs:
        for run in paragraph.runs:
            run.font.size = Pt(10.5)

    document.save(file_name)

    return file_name