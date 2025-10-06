"""
evaluate.py

Contains a SensorReading class and an evaluator that checks safety of each reading.

Rules used:
- Safe pH range: 6.5 <= pH <= 8.5
- Safe turbidity: turbidity <= 1.0 (NTU)  (adjustable)
- Missing values are considered 'Unsafe' with a clear reason.
"""

from dataclasses import dataclass, asdict
from typing import Dict, List, Any
import pandas as pd


@dataclass
class SensorReading:
    sensor_id: int
    location: str
    ph: float  # could be None / NaN
    turbidity: float  # could be None / NaN
    temperature: float  # could be None / NaN

    def evaluate(self, ph_min=6.5, ph_max=8.5, max_turbidity=1.0) -> Dict[str, Any]:
        """
        Evaluate the sensor reading and return a dictionary with:
        - status: "Safe" / "Unsafe"
        - reason: explanation if unsafe (or "OK" if safe)
        - total: not applicable here but kept for compatibility
        """
        # Handle missing pH
        if pd.isna(self.ph):
            return {"status": "Unsafe", "reason": "missing pH"}

        # Handle pH out of bounds
        if self.ph < ph_min:
            return {"status": "Unsafe", "reason": "pH too low"}
        if self.ph > ph_max:
            return {"status": "Unsafe", "reason": "pH too high"}

        # Handle missing turbidity
        if pd.isna(self.turbidity):
            return {"status": "Unsafe", "reason": "missing turbidity"}

        # Handle turbidity too high
        if self.turbidity > max_turbidity:
            return {"status": "Unsafe", "reason": "turbidity too high"}

        # If all checks pass
        return {"status": "Safe", "reason": "OK"}


def evaluate_dataframe(df: pd.DataFrame,
                       ph_min=6.5,
                       ph_max=8.5,
                       max_turbidity=1.0) -> pd.DataFrame:
    """
    Given a cleaned DataFrame, evaluate every row and return a results DataFrame
    with columns:
      sensor_id, location, ph, turbidity, temperature, status, reason
    """
    results: List[Dict[str, Any]] = []

    for _, row in df.iterrows():
        sr = SensorReading(
            sensor_id=int(row["sensor_id"]) if not pd.isna(row["sensor_id"]) else None,
            location=row["location"],
            ph=row["ph"],
            turbidity=row["turbidity"],
            temperature=row["temperature"],
        )
        evaluation = sr.evaluate(ph_min=ph_min, ph_max=ph_max, max_turbidity=max_turbidity)
        entry = {
            "sensor_id": sr.sensor_id,
            "location": sr.location,
            "ph": sr.ph,
            "turbidity": sr.turbidity,
            "temperature": sr.temperature,
            "status": evaluation["status"],
            "reason": evaluation["reason"],
        }
        results.append(entry)

    results_df = pd.DataFrame(results)
    # keep columns ordered and reset index
    results_df = results_df[["sensor_id", "location", "ph", "turbidity", "temperature", "status", "reason"]]
    return results_df
