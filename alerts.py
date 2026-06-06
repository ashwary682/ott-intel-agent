"""
alerts.py — Alert Storage and Retrieval
Uses Pandas to read/write alerts from a local CSV file.
"""

import pandas as pd
import os
from datetime import datetime

ALERTS_FILE = "data/alerts.csv"

COLUMNS = [
    "id", "platform", "title", "summary", "impact",
    "category", "action", "confidence", "time", "read"
]


def load_alerts():
    """Load all alerts from CSV into a Pandas DataFrame."""
    os.makedirs("data", exist_ok=True)
    if os.path.exists(ALERTS_FILE):
        df = pd.read_csv(ALERTS_FILE)
        df["read"] = df["read"].astype(bool)
        return df
    return pd.DataFrame(columns=COLUMNS)


def save_alert(alert_dict):
    """Save a new alert to the CSV file."""
    df = load_alerts()

    new_row = pd.DataFrame([{
        "id":         len(df) + 1,
        "platform":   alert_dict.get("platform", "Unknown"),
        "title":      alert_dict.get("title", ""),
        "summary":    alert_dict.get("summary", ""),
        "impact":     alert_dict.get("impact", "low"),
        "category":   alert_dict.get("category", "Other"),
        "action":     alert_dict.get("action", ""),
        "confidence": alert_dict.get("confidence", "medium"),
        "time":       datetime.now().strftime("%Y-%m-%d %H:%M"),
        "read":       False
    }])

    # New alert appears at the top
    df = pd.concat([new_row, df], ignore_index=True)
    df.to_csv(ALERTS_FILE, index=False)
    return df


def mark_as_read(alert_id):
    """Mark a specific alert as read."""
    df = load_alerts()
    df.loc[df["id"] == alert_id, "read"] = True
    df.to_csv(ALERTS_FILE, index=False)


def get_stats():
    """Return summary statistics for the dashboard metrics row."""
    df = load_alerts()
    if df.empty:
        return {"total": 0, "unread": 0, "high_impact": 0, "platforms": 5}
    return {
        "total":       len(df),
        "unread":      int((df["read"] == False).sum()),
        "high_impact": int((df["impact"] == "high").sum()),
        "platforms":   df["platform"].nunique()
    }
