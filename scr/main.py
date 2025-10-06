"""
main.py

Top-level pipeline:
- Load raw CSV
- Clean it
- Evaluate safety
- Print human-friendly output per sensor
- Save results.csv
- Optional: filter by location via --location argument
"""

import argparse
import os
import sys
import pandas as pd

from load_data import load_csv
from clean_data import clean_data
from evaluate import evaluate_dataframe


def parse_args():
    p = argparse.ArgumentParser(description="Water Quality Monitoring pipeline")
    p.add_argument(
        "--data",
        type=str,
        default=os.path.join("..", "data", "sensor_data.csv"),
        help="Path to sensor CSV file (default: data/sensor_data.csv relative to src/)",
    )
    p.add_argument(
        "--location",
        type=str,
        default=None,
        help="Optional: supply a location name to filter results (e.g., 'Lake A')",
    )
    p.add_argument(
        "--save",
        action="store_true",
        help="If set, save results to results.csv in project root",
    )
    return p.parse_args()


def main():
    args = parse_args()

    # The default path above is relative to src/ when running from src folder.
    # If user runs python src/main.py from project root, use provided path as-is.
    data_path = args.data
    # allow path that is relative to project root too
    if not os.path.isabs(data_path):
        # try relative to project root (one level up from src/)
        root_relative = os.path.join(os.path.dirname(__file__), data_path)
        if os.path.exists(root_relative):
            data_path = root_relative

    df_raw = load_csv(data_path)
    if df_raw is None:
        print("[main] Failed to load data. Exiting.")
        sys.exit(1)

    try:
        df_clean = clean_data(df_raw)
    except Exception as e:
        print(f"[main] Data cleaning failed: {e}")
        sys.exit(1)

    df_results = evaluate_dataframe(df_clean)

    # Optional location filter
    if args.location:
        df_results = df_results[df_results["location"].str.lower() == args.location.strip().lower()]

    # Print results in required human-readable form
    safe_count = 0
    unsafe_count = 0

    for _, row in df_results.sort_values("sensor_id").iterrows():
        sid = int(row["sensor_id"]) if not pd.isna(row["sensor_id"]) else "Unknown"
        location = row["location"]
        status = row["status"]
        reason = row["reason"]

        if status == "Safe":
            print(f"Sensor {sid} at {location}: ✅ Safe")
            safe_count += 1
        else:
            # form reason with capitalization & parentheses as requested in sample
            # map some reason strings to nicer text
            reason_text = reason
            # if reason is e.g. "missing pH", use "missing pH" as-is
            print(f"Sensor {sid} at {location}: ❌ Unsafe ({reason_text})")
            unsafe_count += 1

    # Print summary counts
    print("\nSummary:")
    print(f" - Safe: {safe_count}")
    print(f" - Unsafe: {unsafe_count}")

    # Save results if requested (bonus)
    if args.save:
        out_path = os.path.join(os.path.dirname(__file__), "..", "results.csv")
        csv_path = os.path.abspath(out_path)
        df_results.to_csv(csv_path, index=False)
        print(f"\nResults saved to: {csv_path}")


if __name__ == "__main__":
    main()
