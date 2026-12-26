"""Erstellt die .env-Datei mit Bot-Token und Chat-ID."""
import requests

token = input("Token einfügen und Enter drücken: ").strip()
try:
    data = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=20).json()
except (requests.RequestException, ValueError):
    raise SystemExit("Telegram ist nicht erreichbar. Bitte noch einmal versuchen.")

if not data.get("ok"):
    raise SystemExit("Token ist falsch. Bitte noch einmal kopieren.")

chats = [
    update["message"]["chat"]
    for update in data["result"]
    if update.get("message", {}).get("chat", {}).get("type") == "private"
]
if not chats:
    raise SystemExit("Keine Nachricht gefunden. Schick dem Bot 'hallo' und starte neu.")

chat = chats[-1]
with open(".env", "w", encoding="utf-8") as file:
    file.write(f"TELEGRAM_TOKEN={token}\nTELEGRAM_CHAT_ID={chat['id']}\n")
print(f"Fertig! .env wurde erstellt für: {chat.get('first_name')}")