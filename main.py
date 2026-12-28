import re
import sqlite3
import time
import os
import yaml

from fetch_jobs import fetch_details, fetch_jobs, get_city, get_link
from scoring import score_details, score_title
from notify import format_job, send_message


def load_config(path="config.yaml"):
    with open(path, encoding="utf-8") as file:
        return yaml.safe_load(file)


def open_db(path="jobs.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY,
            dedup_key TEXT,
            title TEXT,
            company TEXT,
            city TEXT,
            link TEXT,
            work_time TEXT,
            score INTEGER,
            reasons TEXT,
            checked INTEGER DEFAULT 0,
            sent INTEGER DEFAULT 0,
            found_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    return db


def make_dedup_key(title, company):
    """Gleiche Stelle, leicht anderer Titel -> gleicher Schlüssel."""
    title = re.sub(r"\([^)]*\)|\bin (voll|teil)zeit\b", " ", title.lower())
    return " ".join(re.findall(r"[\w+#]+", f"{title} {company.lower()}"))


def save_job(db, job, base_points, config):
    """Speichert den Job mit Titel-Punkten. Gibt True zurück, wenn er neu ist."""
    title = job.get("stellenangebotsTitel") or ""
    company = job.get("firma") or ""
    score, reasons = score_title(title, base_points, config)
    cursor = db.execute(
        """INSERT OR IGNORE INTO jobs (id, dedup_key, title, company, city, link, score, reasons)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            job.get("referenznummer"),
            make_dedup_key(title, company),
            title,
            company,
            get_city(job),
            get_link(job),
            score,
            ", ".join(reasons),
        ),
    )
    return cursor.rowcount == 1


def collect_jobs(db, config):
    # Beste Gruppe zuerst: Ein Job behält die Punkte der ersten Gruppe.
    groups = sorted(config["search_groups"].values(), key=lambda g: -g["points"])
    for group in groups:
        for keyword in group["keywords"]:
            jobs = fetch_jobs(
                keyword,
                location=config["location"],
                radius_km=config["radius_km"],
                size=config["results_per_keyword"],
            )
            new = sum(save_job(db, job, group["points"], config) for job in jobs)
            db.commit()
            print(f"{keyword}: {len(jobs)} gefunden, {new} neu")
            time.sleep(1)


def check_details(db, config):
    """Liest die ganze Anzeige der besten Jobs und passt die Punkte an."""
    rows = db.execute(
        """SELECT * FROM jobs WHERE checked = 0 AND score >= ?
           ORDER BY score DESC LIMIT ?""",
        (config["title_min_score"], config["max_details_per_run"]),
    ).fetchall()
    print(f"\nLese {len(rows)} Anzeigen ...")
    for row in rows:
        details = fetch_details(row["id"])
        time.sleep(0.5)
        if details is None:
            continue  # nächstes Mal noch einmal versuchen
        points, reasons, work_time = score_details(row["title"], details, config)
        score = max(0, min(100, row["score"] + points))
        all_reasons = ", ".join(filter(None, [row["reasons"], *reasons]))
        db.execute(
            "UPDATE jobs SET checked = 1, score = ?, reasons = ?, work_time = ? WHERE id = ?",
            (score, all_reasons, work_time, row["id"]),
        )
        db.commit()


def best_unsent_jobs(db, config):
    """Die besten neuen Jobs, jede Stelle nur einmal."""
    rows = db.execute(
        """SELECT * FROM jobs
           WHERE checked = 1 AND sent = 0 AND score >= ?
             AND dedup_key NOT IN (SELECT dedup_key FROM jobs WHERE sent = 1)
           ORDER BY score DESC""",
        (config["min_score"],),
    ).fetchall()
    unique = {}
    for row in rows:
        unique.setdefault(row["dedup_key"], row)
    return list(unique.values())[: config["max_per_day"]]

def send_jobs(db, jobs):
    """Schickt die Jobs an Telegram und merkt sich, was gesendet wurde."""
    sent = 0
    for job in jobs:
        if send_message(format_job(job)):
            db.execute("UPDATE jobs SET sent = 1 WHERE dedup_key = ?", (job["dedup_key"],))
            db.commit()
            sent += 1
        time.sleep(1)
    return sent

def already_done_today(db):
    """Nur geplante Läufe prüfen. Ein manueller Start läuft immer."""
    db.execute("CREATE TABLE IF NOT EXISTS runs (day TEXT PRIMARY KEY)")
    if os.environ.get("GITHUB_EVENT_NAME") != "schedule":
        return False
    return db.execute("SELECT 1 FROM runs WHERE day = date('now')").fetchone() is not None


def run(db, config):
    """Ein kompletter Lauf. Gibt False zurück, wenn Telegram nicht klappt."""
    if already_done_today(db):
        print("Heute schon gelaufen.")
        return True

    collect_jobs(db, config)
    check_details(db, config)
    jobs = best_unsent_jobs(db, config)
    sent = send_jobs(db, jobs)
    print(f"\n{sent} von {len(jobs)} Jobs an Telegram gesendet.")

    if jobs:
        summary = f"📬 Heute {sent} neue Jobs."
    else:
        summary = "😴 Heute keine neuen Jobs. Das Radar läuft."
    if not send_message(summary) or sent < len(jobs):
        return False

    db.execute("INSERT OR IGNORE INTO runs (day) VALUES (date('now'))")
    db.commit()
    return True


if __name__ == "__main__":
    db = open_db()
    success = run(db, load_config())
    db.close()
    if not success:
        raise SystemExit("Fehler: Telegram hat nicht alles angenommen.")