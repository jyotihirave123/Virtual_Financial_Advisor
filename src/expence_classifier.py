def classify_transaction(row):
    # Simple rule-based mapping
    category_map = {
        'Salary': 'Income',
        'Bonus': 'Income',
        'Interest': 'Income',
        # Add more mappings as needed
    }
    return category_map.get(row['category'], 'Expense')