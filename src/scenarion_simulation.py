def simulate_savings(df, increase_percent):
    df_copy = df.copy()
    df_copy.loc[df_copy['amount'] > 0, 'amount'] *= (1 + increase_percent / 100)
    return df_copy