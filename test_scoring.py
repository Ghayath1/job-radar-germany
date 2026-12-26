import pytest

from main import make_dedup_key
from scoring import contains, get_work_time, needs_experience, score_details, score_title

CONFIG = {
    "title_bonus": {"Junior": 25, "Java": 15, "Software*": 15},
    "exclude_title": ["Senior", "Teamleiter*"],
    "text_bonus": {"Einarbeitung": 5},
    "work_time_bonus": {"Vollzeit": 15},
    "experience_penalty": -30,
    "agency_penalty": -15,
}


def test_contains_matches_whole_words_only():
    assert contains("Junior Java Entwickler", "java")
    assert not contains("JavaScript Entwickler", "Java")
    assert contains("Softwareentwickler (m/w/d)", "Software*")


def test_title_bonus_is_added():
    score, reasons = score_title("Junior Java Entwickler", 40, CONFIG)
    assert score == 80
    assert reasons == ["Junior +25", "Java +15"]


def test_excluded_title_gets_zero_points():
    score, _ = score_title("Senior Java Entwickler", 40, CONFIG)
    assert score == 0


@pytest.mark.parametrize("text, expected", [
    ("mind. 3 Jahre Berufserfahrung", True),
    ("3-5 Jahren relevanter Erfahrung", True),
    ("mehrjährige einschlägige Berufserfahrung", True),
    ("erste Berufserfahrung", False),
    ("1 Jahr Erfahrung", False),
    ("Wir haben 30 Jahre Erfahrung", False),
])
def test_needs_experience(text, expected):
    assert needs_experience(text) is expected


def test_work_time_is_found_in_text_if_field_is_missing():
    assert get_work_time("Junior Informatiker", "in Vollzeit", {}) == "Vollzeit"


def test_details_with_agency_and_experience():
    details = {
        "stellenangebotsBeschreibung": "Gute Einarbeitung. Mehrjährige Berufserfahrung nötig.",
        "arbeitszeitVollzeit": True,
        "istArbeitnehmerUeberlassung": True,
    }
    points, _, work_time = score_details("Entwickler", details, CONFIG)
    assert points == 5 + 15 - 30 - 15
    assert work_time == "Vollzeit"


def test_same_job_with_different_title_has_same_key():
    first = make_dedup_key("Junior Informatiker (m/w/d)", "Firma GmbH")
    second = make_dedup_key("Junior Informatiker (m/w/d) in Vollzeit", "Firma GmbH")
    assert first == second