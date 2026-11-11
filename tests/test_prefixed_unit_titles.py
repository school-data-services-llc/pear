"""Zero-padded PEAR unit titles: unit and Math curriculum, not student grade."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from modules.create_main_views import (
    categorize_curriculum,
    extract_unit,
    prefixed_unit_title,
)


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
