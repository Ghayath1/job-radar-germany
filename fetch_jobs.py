import base64

import requests

BASE_URL = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service"
HEADERS = {"X-API-Key": "jobboerse-jobsuche"}


def fetch_jobs(keyword, location="Mannheim", radius_km=50, size=10):
    params = {
        "angebotsart": 1,  # 1 = Arbeit
        "was": keyword,
        "wo": location,
        "umkreis": radius_km,
        "page": 1,
        "size": size,
    }
    response = requests.get(f"{BASE_URL}/pc/v6/jobs", headers=HEADERS, params=params, timeout=20)
    response.raise_for_status()
    return response.json().get("ergebnisliste", [])


def fetch_details(job_id):
    """Lädt die ganze Anzeige. Gibt None zurück, wenn sie nicht verfügbar ist."""
    ref = base64.b64encode(job_id.encode()).decode()
    try:
        response = requests.get(f"{BASE_URL}/pc/v4/jobdetails/{ref}", headers=HEADERS, timeout=20)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return None


def get_city(job):
    locations = job.get("stellenlokationen") or [{}]
    address = locations[0].get("adresse") or {}
    return address.get("ort", "?")


def get_link(job):
    return job.get("externeURL") or (
        f"https://www.arbeitsagentur.de/jobsuche/jobdetail/{job.get('referenznummer')}"
    )