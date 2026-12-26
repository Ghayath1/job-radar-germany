import sqlite3
import time

import yaml

from fetch_jobs import fetch_jobs, get_city
from scoring import score_job


def load_config(path="config.yaml"):
    with open(path, encoding="utf-8") as file:
        return yaml.safe_load(file)


def open_db(path="jobs.db"):
    db = sqlite3.connect(path)
    db.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY,
            title TEXT,
            company TEXT,
            city TEXT,
            score INTEGER,
            reasons TEXT,
            sent INTEGER DEFAULT 0,
            found_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    return db


def save_job(db, job, base_points, config):
    """Bewertet und speichert den Job. Gibt True zurück, wenn er neu ist."""
    title = job.get("stellenangebotsTitel") or ""
    company = job.get("firma") or ""
    score, reasons = score_job(title, company, base_points, config)
    cursor = db.execute(
        """INSERT OR IGNORE INTO jobs (id, title, company, city, score, reasons)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (job.get("referenznummer"), title, company, get_city(job), score, ", ".join(reasons)),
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


def best_unsent_jobs(db, config):
    return db.execute(
        """SELECT id, title, company, city, score, reasons FROM jobs
           WHERE sent = 0 AND score >= ? ORDER BY score DESC LIMIT ?""",
        (config["min_score"], config["max_per_day"]),
    ).fetchall()


if __name__ == "__main__":
    config = load_config()
    db = open_db()
    collect_jobs(db, config)
    print("\n--- Top Jobs ---")
    for job_id, title, company, city, score, reasons in best_unsent_jobs(db, config):
        print(f"{score} | {title} | {company} | {city}")
        print(f"     {reasons}")
    db.close()