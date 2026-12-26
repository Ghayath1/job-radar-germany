import requests

URL = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs"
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
    response = requests.get(URL, headers=HEADERS, params=params, timeout=20)
    response.raise_for_status()
    return response.json().get("ergebnisliste", [])


def get_city(job):
    locations = job.get("stellenlokationen") or [{}]
    address = locations[0].get("adresse") or {}
    return address.get("ort", "?")


if __name__ == "__main__":
    jobs = fetch_jobs("Softwareentwickler")
    print(f"{len(jobs)} Jobs gefunden\n")
    for job in jobs:
        print(f"- {job.get('stellenangebotsTitel')} | {job.get('firma')} | {get_city(job)}")
        print(f"  https://www.arbeitsagentur.de/jobsuche/jobdetail/{job.get('referenznummer')}")