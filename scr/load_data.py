"""
load_data.py

Function(s) to load sensor CSV data into a pandas DataFrame.
"""

from typing import Optional
import pandas as pd


def load_csv(filepath: str) -> Optional[pd.DataFrame]:
    """
    Load CSV file located at filepath into a pandas DataFrame.
    Returns the DataFrame or None if loading fails.
    """
    try:
        df = pd.read_csv(filepath)
        return df
    except FileNotFoundError:
        print(f"[load_csv] Error: file not found -> {filepath}")
    except pd.errors.EmptyDataError:
        print(f"[load_csv] Error: file is empty -> {filepath}")
    except Exception as e:
        print(f"[load_csv] Unexpected error while loading CSV: {e}")
    return None
