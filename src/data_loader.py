import pandas as pd

def load_data(filepath):
    df = pd.read_csv(filepath, parse_dates=['date'])
    # Add preprocessing steps as needed
    return df