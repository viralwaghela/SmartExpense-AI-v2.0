import json


def load_expenses():
    file = open("expenses.json", "r")
    expenses = json.load(file)
    file.close()
    return expenses


def save_expenses(expenses):
    file = open("expenses.json", "w")
    json.dump(expenses, file, indent=4)
    file.close()


def add_expense():
    expenses = load_expenses()

    description = input("What did you buy? ")
    amount = float(input("Enter amount: "))
    payment_method = input("Payment method: ")
    recurring_input = input("Is this recurring? (Y/N): ").upper()

    is_recurring = recurring_input == "Y"

    expense = {
        "description": description,
        "amount": amount,
        "payment_method": payment_method,
        "is_recurring": is_recurring
    }

    expenses.append(expense)
    save_expenses(expenses)

    print("Expense saved successfully!")


def view_expenses():
    expenses = load_expenses()

    print("\nExpense History")
    print("----------------")

    for expense in expenses:
        print(
            expense["description"],
            "- ₹", expense["amount"],
            "-", expense["payment_method"]
        )


def search_expenses():
    expenses = load_expenses()

    search = input("Enter description to search: ").lower()
    found = False

    print("\nSearch Results")
    print("----------------")

    for expense in expenses:
        if search in expense["description"].lower():
            print(
                expense["description"],
                "- ₹", expense["amount"],
                "-", expense["payment_method"]
            )
            found = True

    if not found:
        print("No matching expense found.")


def monthly_summary():
    expenses = load_expenses()

    total = 0

    for expense in expenses:
        total = total + expense["amount"]

    print("\nMonthly Summary")
    print("----------------")
    print("Total Spent: ₹", total)


def main_menu():
    while True:
        print("\n===== SmartExpense AI =====")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Search Expenses")
        print("4. Monthly Summary")
        print("5. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            search_expenses()
        elif choice == "4":
            monthly_summary()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid option.")


main_menu()