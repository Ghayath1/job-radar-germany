import re


def contains(text, term):
    """Prüft auf ganze Wörter: 'Java' passt nicht auf 'JavaScript'."""
    if term.endswith("*"):
        pattern = r"(?<!\w)" + re.escape(term[:-1])
    else:
        pattern = r"(?<!\w)" + re.escape(term) + r"(?!\w)"
    return re.search(pattern, text, re.IGNORECASE) is not None


def score_job(title, company, base_points, config):
    """Gibt (Punkte, Gründe) zurück. 0 Punkte = ausgeschlossen."""
    for term in config["exclude_title"]:
        if contains(title, term):
            return 0, [f"ausgeschlossen: {term}"]

    score = base_points
    reasons = []
    for term, points in config["title_bonus"].items():
        if contains(title, term):
            score += points
            reasons.append(f"{term.rstrip('*')} +{points}")
    for name, points in config["company_penalty"].items():
        if contains(company, name):
            score += points
            reasons.append(f"{name} {points}")
    return max(0, min(score, 100)), reasons