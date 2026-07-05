def categorize_transaction(description):
    description = description.lower()

    if any(word in description for word in ["swiggy", "zomato", "restaurant", "food", "cafe"]):
        return "Food"

    if any(word in description for word in ["uber", "ola", "fuel", "petrol", "train", "metro"]):
        return "Travel"

    if any(word in description for word in ["amazon", "flipkart", "myntra", "shopping"]):
        return "Shopping"

    if any(word in description for word in ["netflix", "prime", "hotstar", "spotify", "movie"]):
        return "Entertainment"

    if any(word in description for word in ["electricity", "bill", "rent", "wifi", "mobile", "recharge"]):
        return "Bills"

    if any(word in description for word in ["hospital", "doctor", "medicine", "pharmacy"]):
        return "Health"

    if any(word in description for word in ["course", "coursera", "udemy", "school", "college"]):
        return "Education"

    return "Other"


def categorize_transactions(transactions):
    categorized = []

    for transaction in transactions:
        transaction["category"] = categorize_transaction(transaction.get("description", ""))
        categorized.append(transaction)

    return categorized