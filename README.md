# job-radar-germany# Job Radar Germany

![Tests](https://github.com/Ghayath1/job-radar-germany/actions/workflows/tests.yml/badge.svg)

Ein Job-Radar für Deutschland: Das Programm sammelt jeden Morgen neue Stellenanzeigen, bewertet sie mit 0 bis 100 Punkten und schickt die besten 10 per Telegram.


![Telegram-Nachrichten](<img width="648" height="911" alt="screenshot" src="https://github.com/user-attachments/assets/2eb27755-43b2-4116-83c6-aae9aa2c22ac" />
)
## So funktioniert es

```mermaid
flowchart LR
    A[Jobsuche der Bundesagentur] --> B[Titel bewerten]
    B --> C[(SQLite)]
    C --> D[Ganze Anzeige lesen]
    D --> E[Punkte anpassen]
    E --> F[Telegram]
```

1. **Sammeln:** 17 Suchbegriffe im Umkreis von 50 km um Mannheim.
2. **Titel bewerten:** Senior- und Leitungsstellen fallen raus.
3. **Anzeige lesen:** Das Programm erkennt Vollzeit, verlangte Berufserfahrung, Zeitarbeit und passende Skills.
4. **Senden:** Jede Stelle kommt nur einmal, mit Punkten, Gründen und Link.

## Technik

Python, SQLite, Telegram Bot API, GitHub Actions, pytest

## Entscheidungen

- **Regeln statt KI:** Jede Punktzahl ist nachvollziehbar, und die Regeln stehen in `config.yaml`.
- **Zwei Stufen:** Nur Stellen mit gutem Titel werden ganz gelesen. Das spart Anfragen.
- **Warnung bei Ausfall:** Die API ist nicht offiziell dokumentiert und kann sich ändern. Schlägt ein Lauf fehl, kommt eine Telegram-Nachricht.

## Selbst starten

```bash
git clone https://github.com/Ghayath1/job-radar-germany.git
cd job-radar-germany
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python setup_telegram.py
.venv\Scripts\python main.py
```

Vorher einen Bot bei `@BotFather` anlegen und ihm eine Nachricht schicken.

## Nächste Schritte

- Weitere Quellen, zum Beispiel Arbeitnow
- Entwürfe für Anschreiben, die vor dem Senden geprüft werden
