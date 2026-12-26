import re

# "3 Jahre Berufserfahrung", "3-5 Jahren relevanter Erfahrung", ...
YEARS = re.compile(
    r"\b(\d{1,2})\s*\+?\s*(?:(?:-|–|bis)\s*\d{1,2}\s*)?Jahren?\s+(?:\S+\s+){0,3}?\S*erfahrung",
    re.IGNORECASE,
)
# "mehrjährige Berufserfahrung", "langjährige praktische Erfahrung", ...
MANY_YEARS = re.compile(r"\b(?:mehr|lang)jährige\w*\s+(?:\S+\s+){0,3}?\S*erfahrung", re.IGNORECASE)


def contains(text, term):
    """Prüft auf ganze Wörter: 'Java' passt nicht auf 'JavaScript'."""
    if term.endswith("*"):
        pattern = r"(?<!\w)" + re.escape(term[:-1])
    else:
        pattern = r"(?<!\w)" + re.escape(term) + r"(?!\w)"
    return re.search(pattern, text, re.IGNORECASE) is not None


def add_bonus(text, bonus):
    points = 0
    reasons = []
    for term, value in bonus.items():
        if contains(text, term):
            points += value
            reasons.append(f"{term.rstrip('*')} +{value}")
    return points, reasons


def score_title(title, base_points, config):
    """Stufe 1: Gibt (Punkte, Gründe) zurück. 0 Punkte = ausgeschlossen."""
    for term in config["exclude_title"]:
        if contains(title, term):
            return 0, [f"ausgeschlossen: {term}"]
    points, reasons = add_bonus(title, config["title_bonus"])
    return base_points + points, reasons


def needs_experience(text):
    if MANY_YEARS.search(text):
        return True
    # Über 10 Jahre ist meist Werbung: "Wir haben 30 Jahre Erfahrung"
    return any(3 <= int(years) <= 10 for years in YEARS.findall(text))


def get_work_time(title, text, details):
    if contains(title, "Werkstudent*"):
        return "Werkstudent"
    # Das Feld ist nicht immer gesetzt, deshalb auch im Text suchen.
    if details.get("arbeitszeitVollzeit") or contains(f"{title} {text}", "Vollzeit"):
        return "Vollzeit"
    if contains(f"{title} {text}", "Teilzeit") or any(
        value is True for key, value in details.items() if key.startswith("arbeitszeitTeilzeit")
    ):
        return "Teilzeit"
    return "unbekannt"


def score_details(title, details, config):
    """Stufe 2: Gibt (Punkte, Gründe, Arbeitszeit) zurück."""
    text = details.get("stellenangebotsBeschreibung") or ""
    work_time = get_work_time(title, text, details)

    points, reasons = add_bonus(text, config["text_bonus"])
    points += config["work_time_bonus"].get(work_time, 0)
    if needs_experience(text):
        points += config["experience_penalty"]
        reasons.append(f"Erfahrung verlangt {config['experience_penalty']}")
    if details.get("istArbeitnehmerUeberlassung") or details.get("istPrivateArbeitsvermittlung"):
        points += config["agency_penalty"]
        reasons.append(f"Vermittlung {config['agency_penalty']}")
    return points, reasons, work_time