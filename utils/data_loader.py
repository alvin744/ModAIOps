import pandas as pd
from pathlib import Path
from datetime import datetime


def load_cases(path: str = "data/cases.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    df["created_at"] = pd.to_datetime(df["created_at"])

    if "reviewer_notes" not in df.columns:
        df["reviewer_notes"] = ""

    return df


def save_cases(df: pd.DataFrame, path: str = "data/cases.csv") -> None:
    save_df = df.copy()

    if "created_at" in save_df.columns:
        save_df["created_at"] = pd.to_datetime(save_df["created_at"]).dt.strftime("%Y-%m-%d %H:%M")

    save_df.to_csv(path, index=False)


def load_audit_log(path: str = "data/audit_log.csv") -> pd.DataFrame:
    file_path = Path(path)

    if not file_path.exists():
        empty_df = pd.DataFrame(
            columns=[
                "audit_id",
                "case_id",
                "action",
                "status",
                "reviewer",
                "reviewer_notes",
                "timestamp",
            ]
        )
        empty_df.to_csv(path, index=False)
        return empty_df

    df = pd.read_csv(path)

    if not df.empty and "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    return df


def append_audit_log(
    case_id: str,
    action: str,
    status: str,
    reviewer: str,
    reviewer_notes: str,
    path: str = "data/audit_log.csv",
) -> None:
    audit_df = load_audit_log(path)

    next_id = f"AUD-{len(audit_df) + 1:04d}"
    new_row = pd.DataFrame(
        [
            {
                "audit_id": next_id,
                "case_id": case_id,
                "action": action,
                "status": status,
                "reviewer": reviewer,
                "reviewer_notes": reviewer_notes,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        ]
    )

    updated_df = pd.concat([audit_df, new_row], ignore_index=True)
    updated_df.to_csv(path, index=False)