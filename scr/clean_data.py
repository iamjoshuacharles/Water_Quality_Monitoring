"""
clean_data.py

Functions to clean and normalize the raw sensor data.
- convert numeric columns to numeric types
- trim whitespace from strings
- keep missing values as NaN (we want to detect missing sensor readings)
"""

import pandas as pd


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean the sensor data DataFrame and return a new DataFrame:
    - Ensure expected columns exist.
    - Strip whitespace from string columns.
    - Convert ph, turbidity, temperature to numeric (coerce invalid -> NaN).
    - Keep missing values as NaN so evaluation can flag them.
    """
    df = df.copy()

    # Ensure expected columns exist (this raises a helpful error if not)
    expected_cols = {"sensor_id", "location", "ph", "turbidity", "temperature"}
    if not expected_cols.issubset(set(df.columns)):
        missing = expected_cols - set(df.columns)
        raise ValueError(f"[clean_data] Missing expected columns: {missing}")

    # Trim whitespace in string columns like location
    df["location"] = df["location"].astype(str).str.strip()

    # Convert numeric columns safely; invalid values become NaN
    df["ph"] = pd.to_numeric(df["ph"], errors="coerce")
    df["turbidity"] = pd.to_numeric(df["turbidity"], errors="coerce")
    df["temperature"] = pd.to_numeric(df["temperature"], errors="coerce")

    # Optionally convert sensor_id to int (if it is numeric)
    df["sensor_id"] = pd.to_numeric(df["sensor_id"], errors="coerce").astype("Int64")

    return df
