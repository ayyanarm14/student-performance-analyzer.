"""loader.py - Part 3: reading/writing files with exception handling."""
import json
import os

import pandas as pd

SUBJECTS = ["Math", "Python", "Statistics", "DBMS", "English"]


def load_csv(path):
    """Read a CSV safely. Returns a DataFrame, or None if loading failed.

    keep_default_na=False stops pandas turning the real category "None"
    (Extracurricular) into NaN; only truly empty cells become missing.
    """
    df = None
    try:
        df = pd.read_csv(path, keep_default_na=False, na_values=[""])
    except FileNotFoundError:
        print(f"[loader] File not found: {path}")
    except pd.errors.EmptyDataError:
        print(f"[loader] File is empty: {path}")
    except ValueError as err:  # bad values / parse problems
        print(f"[loader] Bad values in {path}: {err}")
    else:
        print(f"[loader] Loaded {path}: {df.shape[0]} rows x {df.shape[1]} cols")
    finally:
        print("[loader] load_csv finished")
    return df


def save_csv(df, path):
    try:
        df.to_csv(path, index=False)
    except OSError as err:
        print(f"[loader] Could not write {path}: {err}")
    else:
        print(f"[loader] Saved {path}")


def export_json(data, path):
    """Write a dict to JSON (numpy/pandas scalars are converted)."""
    def convert(o):
        if hasattr(o, "item"):
            return o.item()
        if hasattr(o, "isoformat"):
            return o.isoformat()
        return str(o)

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=convert)
    except OSError as err:
        print(f"[loader] Could not write {path}: {err}")
    else:
        print(f"[loader] Saved {path}")


def to_records(df):
    """DataFrame -> list of dictionaries (used by the menu program)."""
    return df.to_dict(orient="records")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    load_csv(os.path.join(here, "does_not_exist.csv"))   # demo: missing file
    load_csv(os.path.join(here, "student_performance.csv"))
