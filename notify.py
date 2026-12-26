import html
import os

import requests
from dotenv import load_dotenv

load_dotenv()


def send_message(text):
    """Schickt eine Nachricht an Telegram. Gibt True zurück, wenn es geklappt hat."""
    token = os.environ["TELEGRAM_TOKEN"]
    try:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={
                "chat_id": os.environ["TELEGRAM_CHAT_ID"],
                "text": text,
                "parse_mode": "HTML",
                "link_preview_options": {"is_disabled": True},
            },
            timeout=20,
        )
        result = response.json()
    except (requests.RequestException, ValueError):
        # Fehlertext nicht ausgeben: Er kann den Token enthalten.
        print("Telegram ist nicht erreichbar.")
        return False
    if not result.get("ok"):
        print("Telegram-Fehler:", result.get("description"))
        return False
    return True


def format_job(job):
    icon = "🟢" if job["score"] >= 80 else "🟡"
    return (
        f"{icon} <b>{job['score']}</b> | {html.escape(job['work_time'])}\n"
        f"<b>{html.escape(job['title'])}</b>\n"
        f"🏢 {html.escape(job['company'])}\n"
        f"📍 {html.escape(job['city'])}\n"
        f"✅ {html.escape(job['reasons'])}\n"
        f"<a href=\"{html.escape(job['link'])}\">Zur Anzeige</a>"
    )


if __name__ == "__main__":
    if send_message("Hallo! Dein Job-Radar ist verbunden. 🎉"):
        print("Testnachricht gesendet.")