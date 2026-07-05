import pandas as pd


def load_bank_file(uploaded_file):
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    df.columns = [c.strip().lower() for c in df.columns]

    return df


def normalize_transactions(df):
    transactions = []

    for _, row in df.iterrows():

        transaction = {
            "description": str(row.get("description", "")),
            "amount": float(row.get("amount", 0)),
            "category": "Uncategorized",
            "payment_method": "Bank",
            "is_recurring": False,
            "created_at": str(row.get("date", ""))
        }

        transactions.append(transaction)

    return transactions