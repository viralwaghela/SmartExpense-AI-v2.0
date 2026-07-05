import json

DATA_FILE = "expenses.json"


def load_expenses(path=DATA_FILE):
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
            if isinstance(data, list):
                return data
            return []
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []


def save_expenses(expenses, path=DATA_FILE):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(expenses, file, indent=4)
