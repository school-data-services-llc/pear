"""Zero-padded PEAR unit titles: unit and Math curriculum, not student grade."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from modules.create_main_views import (
    categorize_curriculum,
    extract_unit,
    fluency_challenge_unit,
    prefixed_unit_title,
)
from modules.transforming_assignment_summaries import transform_assignment_summaries


CASES = [
    ("07 Unit 4 Assessment", 7, "Unit 4"),
    ("08 Unit 3 End of Unit Assessment", 8, "Unit 3"),
    ("07 Unit 2 Test", 7, "Unit 2"),
]


def test_prefixed_titles_set_unit_and_math_curriculum():
    for title, title_grade, unit in CASES:
        assert prefixed_unit_title(title) == (title_grade, unit)
        assert extract_unit(title) == unit
        assert categorize_curriculum(title) == "Math"


def test_end_of_unit_does_not_replace_numbered_unit():
    title = "08 Unit 3 End of Unit Assessment"
    assert extract_unit(title) == "Unit 3"
    assert "End of Unit" not in extract_unit(title)


def test_roster_grade_is_not_taken_from_the_title():
    """Title prefix is metadata only. View builders still attach roster grade later."""
    title = "07 Unit 4 Assessment"
    roster_grade = 8
    assert prefixed_unit_title(title)[0] == 7
    assert extract_unit(title) == "Unit 4"
    assert categorize_curriculum(title) == "Math"
    assert roster_grade == 8


def test_subject_word_still_wins_over_prefix():
    title = "07 Unit 4 Science Assessment"
    assert extract_unit(title) == "Unit 4"
    assert categorize_curriculum(title) == "Science"


def test_standard_grade_word_titles_are_unchanged():
    title = "Grade 6 Math Unit 3 Assessment"
    assert prefixed_unit_title(title) is None
    assert extract_unit(title) == "Unit 3"
    assert categorize_curriculum(title) == "Math"


FLUENCY_CASES = [
    ("Grade 6 Fluency Challenge #3 (6.RP.3)", "Fluency Challenge 3"),
    ("Grade 7 Fluency Challenge #3 (7.RP.1 and 7.RP.2)", "Fluency Challenge 3"),
    ("Grade 8 Fluency Challenge #3 (8.EE.6)", "Fluency Challenge 3"),
]


def test_fluency_challenge_titles_set_unit_and_math_curriculum():
    for title, unit in FLUENCY_CASES:
        assert fluency_challenge_unit(title) == unit
        assert extract_unit(title) == unit
        assert categorize_curriculum(title) == "Math"


def test_fluency_challenge_titles_pass_summaries_name_filter():
    """Summaries transform keeps fluency titles (not only test/assessment/interim)."""
    import pandas as pd

    class _DummyClient:
        pass

    df = pd.DataFrame(
        [
            {
                "assignment_name": "Grade 6 Fluency Challenge #3 (6.RP.3)",
                "assessment_id": "6aea3daeec4785ca0a51b73e",
                "total_points": 8,
                "max_points": 10,
                "submitted_date": "2026-11-03",
                "studentsisid": "12345",
                "status": "GRADED",
            },
            {
                "assignment_name": "Something Review Packet",
                "assessment_id": "deadbeef",
                "total_points": 1,
                "max_points": 1,
                "submitted_date": "2026-11-03",
                "studentsisid": "12345",
                "status": "GRADED",
            },
        ]
    )

    # swap_student_ids hits BigQuery — stub it for this unit test
    import modules.transforming_assignment_summaries as mod

    original = mod.swap_student_ids
    mod.swap_student_ids = lambda frame, col, client: frame.assign(**{col: frame[col]})
    try:
        out = transform_assignment_summaries(df, _DummyClient())
    finally:
        mod.swap_student_ids = original

    assert len(out) == 1
    assert "Fluency Challenge" in out.iloc[0]["assignment_name"]
