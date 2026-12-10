# validation.py - CSV load panni, bad data irundha error kaattum
import pandas as pd

TEST_COLUMNS = ["test1", "test2", "test3", "test4"]
REQUIRED_COLUMNS = ["student_id", "name", "attendance_pct"] + TEST_COLUMNS


class DataValidationError(Exception):
    """Bad data irundha idhu raise aagum. errors list la ella problems irukkum."""

    def __init__(self, errors):
        self.errors = errors
        super().__init__("; ".join(errors))


def validate_dataframe(df):
    """DataFrame ah check panni, clean aana copy return pannum."""
    if df is None or df.empty:
        raise DataValidationError(["File is empty (no student rows)."])

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise DataValidationError([f"Missing columns: {', '.join(missing_cols)}"])

    df = df[REQUIRED_COLUMNS].copy()
    errors = []

    # Numeric columns: text irundha NaN aagum
    for col in ["attendance_pct"] + TEST_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    for idx, row in df.iterrows():
        line = idx + 2  # CSV la header line 1, so first student line 2
        sid = row["student_id"]

        if pd.isna(sid) or str(sid).strip() == "":
            errors.append(f"Line {line}: student_id is blank")
        if pd.isna(row["name"]) or str(row["name"]).strip() == "":
            errors.append(f"Line {line}: name is blank")

        for col in ["attendance_pct"] + TEST_COLUMNS:
            val = row[col]
            if pd.isna(val):
                errors.append(f"Line {line}: {col} is missing or not a number")
            elif val < 0 or val > 100:
                errors.append(f"Line {line}: {col}={val} must be between 0 and 100")

    dupes = df[df["student_id"].duplicated(keep=False) & df["student_id"].notna()]
    for sid in dupes["student_id"].unique():
        errors.append(f"Duplicate student_id: {sid}")

    if errors:
        raise DataValidationError(errors)

    df["student_id"] = df["student_id"].astype(str).str.strip()
    df["name"] = df["name"].astype(str).str.strip()
    return df


def load_and_validate(source):
    """CSV path (or uploaded file) padichu validate pannum."""
    try:
        df = pd.read_csv(source)
    except pd.errors.EmptyDataError:
        raise DataValidationError(["File is empty."])
    except Exception as e:
        raise DataValidationError([f"Could not read file: {e}"])
    return validate_dataframe(df)