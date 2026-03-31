import pandas as pd
def detect_overspending(df, threshold=0.8):
    """
    Flags if total expenses exceed a percentage of income (default 80%).
    Returns True if overspending detected, else False.
    """
    total_income = df[df['amount'] > 0]['amount'].sum()
    total_expenses = -df[df['amount'] < 0]['amount'].sum()
    if total_income == 0:
        return False, 0
    overspending = total_expenses > threshold * total_income
    return overspending, round(total_expenses / total_income * 100, 2)


def detect_idle_savings(df, idle_threshold=1000, months_idle=3):
    """
    Flags if there are savings transfers not followed by withdrawals for a period.
    Returns True if idle savings detected.
    """
    df['date'] = pd.to_datetime(df['date'], dayfirst=True, errors='coerce')
    savings = df[df['category'].str.lower().str.contains('savings')]
    if savings.empty:
        return False, 0
    last_saving = savings.sort_values('date').iloc[-1]
    months_since = (pd.Timestamp.now() - last_saving['date']) / pd.Timedelta(days=30)
    if last_saving['amount'] > idle_threshold and months_since > months_idle:
        return True, last_saving['amount']
    return False, 0


def detect_large_expenses(df, std_factor=2):
    """
    Returns a DataFrame of expenses greater than mean + std_factor * std.
    """
    expenses = df[df['amount'] < 0]
    mean = expenses['amount'].abs().mean()
    std = expenses['amount'].abs().std()
    threshold = mean + std_factor * std
    large_expenses = expenses[expenses['amount'].abs() > threshold]
    return large_expenses