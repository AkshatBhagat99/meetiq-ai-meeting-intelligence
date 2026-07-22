from datetime import date

from meetiq.extraction import analyze_lines
from meetiq.preprocessing import parse_speaker_lines


def test_extract_action_owner_and_deadline():
    raw = "Michael: I will review the SQL calculation by Friday."
    items = analyze_lines(parse_speaker_lines(raw), date(2026, 7, 22))
    assert len(items) == 1
    assert items[0]["item_type"] == "action"
    assert items[0]["owner"] == "Michael"
    assert items[0]["due_date"] == "2026-07-24"
    assert "review the SQL calculation" in items[0]["text"]


def test_extract_multiple_item_types():
    raw = """Sarah: What is the final definition?
David: There is a risk that approval may delay the release.
Mia: We agreed to use the Finance definition."""
    items = analyze_lines(parse_speaker_lines(raw), date(2026, 7, 22))
    assert {item["item_type"] for item in items} == {"question", "risk", "decision"}
