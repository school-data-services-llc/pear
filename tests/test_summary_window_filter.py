"""Summary window filter keeps unsubmitted (IN PROGRESS / NA) rows for in-window assignments."""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from modules.get_assignment_summaries import filter_summaries_to_window  # noqa: E402

START = datetime(2026, 8, 1)
END = datetime(2026, 12, 9, 12, 0)


def _frame(rows):
    df = pd.DataFrame(rows)
    df["submitted_date"] = pd.to_datetime(df["submitted_date"], utc=True, errors="coerce")
    df["opendate"] = pd.to_datetime(df["opendate"], utc=True, errors="coerce")
    return df


def test_blank_submission_kept_when_assignment_opened_in_window():
    df = _frame(
        [
            {"user_id": "a", "submitted_date": "2026-12-08T10:00:00Z", "opendate": "2026-11-20T00:00:00Z"},
            {"user_id": "b", "submitted_date": None, "opendate": "2026-11-20T00:00:00Z"},
        ]
    )
    out = filter_summaries_to_window(df, START, END)
    assert set(out["user_id"]) == {"a", "b"}


def test_blank_submission_dropped_when_assignment_opened_before_window():
    df = _frame(
        [
            {"user_id": "old", "submitted_date": None, "opendate": "2025-10-01T00:00:00Z"},
            {"user_id": "new", "submitted_date": "2026-12-08T10:00:00Z", "opendate": "2025-10-01T00:00:00Z"},
        ]
    )
    out = filter_summaries_to_window(df, START, END)
    assert list(out["user_id"]) == ["new"]


def test_submitted_before_window_is_dropped():
    df = _frame(
        [
            {"user_id": "early", "submitted_date": "2026-06-01T10:00:00Z", "opendate": "2026-05-01T00:00:00Z"},
            {"user_id": "in", "submitted_date": "2026-12-08T10:00:00Z", "opendate": "2026-11-20T00:00:00Z"},
        ]
    )
    out = filter_summaries_to_window(df, START, END)
    assert list(out["user_id"]) == ["in"]


def test_empty_frame_passthrough():
    df = pd.DataFrame(columns=["user_id", "submitted_date", "opendate"])
    out = filter_summaries_to_window(df, START, END)
    assert out.empty
