import pandas as pd
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CASES_PATH = DATA_DIR / "cases.csv"
AUDIT_PATH = DATA_DIR / "audit_log.csv"
REVIEWERS_PATH = DATA_DIR / "reviewers.csv"


def _safe_read_csv(path: Path, columns: list[str] | None = None) -> pd.DataFrame:
    if not path.exists():
        df = pd.DataFrame(columns=columns or [])
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False)
        return df
    return pd.read_csv(path)


def load_cases(path: str | Path = CASES_PATH) -> pd.DataFrame:
    df = _safe_read_csv(Path(path))

    if df.empty:
        return df

    if "created_at" in df.columns:
        df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")

    text_defaults = {
        "reviewer_notes": "",
        "final_decision": "",
        "policy_tag": "",
        "signals": "",
        "assigned_reviewer": "",
    }
    for col, default in text_defaults.items():
        if col not in df.columns:
            df[col] = default
        df[col] = df[col].fillna(default)

    bool_defaults = {
        "is_repeat_offender": False,
        "appeal_flag": False,
    }
    for col, default in bool_defaults.items():
        if col not in df.columns:
            df[col] = default
        df[col] = df[col].fillna(default).astype(bool)

    numeric_defaults = {
        "risk_score": 0,
        "model_confidence": 0,
        "review_time_mins": 0,
    }
    for col, default in numeric_defaults.items():
        if col not in df.columns:
            df[col] = default
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(default)

    return df


def save_cases(df: pd.DataFrame, path: str | Path = CASES_PATH) -> None:
    save_df = df.copy()
    if "created_at" in save_df.columns:
        save_df["created_at"] = pd.to_datetime(save_df["created_at"], errors="coerce").dt.strftime("%Y-%m-%d %H:%M")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    save_df.to_csv(path, index=False)



def load_reviewers(path: str | Path = REVIEWERS_PATH) -> pd.DataFrame:
    expected_cols = [
        "reviewer_name",
        "team",
        "specialization",
        "shift",
        "active_cases",
        "capacity",
        "utilization_pct",
        "assigned_queue",
        "region_focus",
        "status",
    ]
    df = _safe_read_csv(Path(path), expected_cols)
    for col in expected_cols:
        if col not in df.columns:
            df[col] = "" if col not in {"active_cases", "capacity", "utilization_pct"} else 0

    for col in ["active_cases", "capacity", "utilization_pct"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    return df[expected_cols]



def load_audit_log(path: str | Path = AUDIT_PATH) -> pd.DataFrame:
    expected_cols = [
        "audit_id",
        "case_id",
        "action",
        "status",
        "reviewer",
        "reviewer_notes",
        "timestamp",
    ]
    df = _safe_read_csv(Path(path), expected_cols)
    if not df.empty and "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    return df



def append_audit_log(
    case_id: str,
    action: str,
    status: str,
    reviewer: str,
    reviewer_notes: str,
    path: str | Path = AUDIT_PATH,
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
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    updated_df.to_csv(path, index=False)
