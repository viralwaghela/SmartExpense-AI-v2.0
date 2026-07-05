import json


def build_expense_analysis_prompt(expenses):
    return f"""
You are a practical personal finance advisor.

Return ONLY valid JSON.
Do NOT wrap the JSON in markdown.
Do NOT explain anything outside the JSON.

Analyze these expenses:

{json.dumps(expenses, indent=2)}

Return exactly this JSON structure:

{{
    "summary": {{
        "total_expense": 0,
        "highest_category": "Category name",
        "largest_expense": "Expense description",
        "recurring_total": 0
    }},
    "category_breakdown": [
        {{
            "category": "Food",
            "amount": 1000
        }}
    ],
    "spending_patterns": [
        "Pattern 1",
        "Pattern 2"
    ],
    "risk_areas": [
        "Risk 1",
        "Risk 2"
    ],
    "recommendations": [
        "Recommendation 1",
        "Recommendation 2",
        "Recommendation 3"
    ],
    "budget_suggestions": [
        {{
            "category": "Food",
            "suggested_limit": 5000,
            "reason": "Reason here"
        }}
    ]
}}

Rules:
- Use INR context.
- Be realistic and practical.
- Do not shame the user.
- Focus on actionable improvements.
- Return ONLY JSON.
"""
