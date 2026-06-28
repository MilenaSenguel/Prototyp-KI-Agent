# KI-Agenten-Prototyp für Onboarding-Schulungsempfehlungen

Interaktive Unterstützung für HR beim Erstellen eines nachvollziehbaren Onboarding-Plans.

## Projektbeschreibung

Der Prototyp ist ein webbasiertes Multi-Agenten-System für den Onboarding-Prozess neuer Mitarbeitender.
HR erfasst grundlegende Mitarbeiterdaten, eine Rolle, vorhandene Fähigkeiten und Kompetenzlücken. Danach erstellt das System einen strukturierten Onboarding-Plan mit passenden Schulungsempfehlungen.

Die Empfehlung basiert auf:

- Rollen- und Kompetenzprofilen aus der Datenbank
- einem Schulungskatalog mit bereits gekauften und noch nicht gekauften Schulungen
- vorhandenen Skills der Person
- explizit eingegebenen Kompetenzlücken
- einer Review-Prüfung, ob es für Kompetenzlücken passende Schulungen im Katalog gibt
- einer menschlichen Entscheidung durch HR

Der Prototyp ist bewusst reduziert aufgebaut. Aktuell stehen zwei Rollen im Fokus:

- Recruiter
- IT Support Specialist

## Zielsetzung

Ziel des Projekts ist ein transparenter, überprüfbarer Onboarding-Prozess, bei dem KI-Agenten HR bei der Auswahl sinnvoller Schulungen unterstützen.

Das System soll:

- passende Schulungen aus einem vorhandenen Katalog empfehlen
- vorhandene Skills berücksichtigen, damit Schulungen nicht unnötig erneut empfohlen werden
- Kompetenzlücken erkennen, für die es noch keine passende Schulung gibt
- keine Schulungen erfinden
- jede Empfehlung begründen
- HR als finale Entscheidungsinstanz beibehalten
- Empfehlungen und Prüfhinweise auditierbar speichern

## Systemarchitektur

Das Projekt besteht aus drei zentralen Ebenen:

1. Frontend mit Next.js
2. Backend mit FastAPI
3. SQLite-Datenbank mit Rollen, Kompetenzen, Schulungen, Mitarbeitenden und Prüfmarkierungen

Das Frontend läuft standardmäßig auf:

```bash
http://localhost:3001
```

Das Backend läuft standardmäßig auf:

```bash
http://localhost:8001
```

## Multi-Agenten-Workflow

Die Onboarding-Empfehlung wird über eine koordinierte Agenten-Kette erstellt.

### Agentenübersicht

| Agent | Aufgabe |
| --- | --- |
| CoordinatorAgent | Koordiniert den gesamten Ablauf, speichert Mitarbeitende und führt die Agentenergebnisse zusammen. |
| RoleProfileAgent | Lädt das Rollen- und Kompetenzprofil aus der Datenbank. |
| LearningMatchingAgent | Vergleicht Rolle, Kompetenzprofil, vorhandene Skills und Kompetenzlücken mit dem Schulungskatalog. |
| OnboardingPlanAgent | Erstellt daraus einen strukturierten Onboarding-Plan. |
| ReviewAgent | Prüft Transparenz, Datenqualität, Katalogbindung und fehlende Schulungen für Kompetenzlücken. |

## Ablauf der Entscheidungslogik

1. HR gibt Mitarbeiterdaten, Rolle, Abteilung, Startdatum, vorhandene Fähigkeiten und Kompetenzlücken ein.
2. Der CoordinatorAgent speichert die Person in der Datenbank.
3. Der RoleProfileAgent lädt die zur Rolle gehörenden Kompetenzen.
4. Der LearningMatchingAgent sucht passende Schulungen im Katalog.
5. Bereits vorhandene Fähigkeiten werden berücksichtigt, damit passende Schulungen nicht automatisch erneut empfohlen werden.
6. Noch nicht gekaufte Schulungen werden als prüfungsrelevant angezeigt.
7. Der OnboardingPlanAgent erstellt einen Wochenplan.
8. Der ReviewAgent prüft, ob es Kompetenzlücken gibt, zu denen keine passende Schulung im Katalog existiert.
9. HR prüft das Ergebnis und entscheidet final über Einladungen oder Vormerkungen.

## Rollen- und Kompetenzprofile

Rollen enthalten keine fest hinterlegten Schulungen.
Stattdessen sind Rollen mit Kompetenzen verbunden, die für die Rolle wichtig sind.

Beispiel:

| Rolle | Beispielkompetenzen |
| --- | --- |
| Recruiter | Bewerber gut ansprechen, Interviews vorbereiten und führen, Bewerberdaten sorgfältig behandeln |
| IT Support Specialist | Tickets aufnehmen und bearbeiten, Anwender freundlich unterstützen, einfache Fehleranalyse |

Die Schulungen sind separat im Schulungskatalog gespeichert und werden über ihre zugeordneten Kompetenzen gematcht.

## Schulungskatalog

Der Katalog unterscheidet zwischen:

- verfügbaren Schulungen, die bereits gekauft wurden
- noch nicht gekauften Schulungen, die HR zur Prüfung vormerken kann

Schulungen besitzen kein Pflichtschulungs-Attribut und keinen Typ.
Der Prototyp bewertet Schulungen nicht als Pflicht oder optional, sondern als passend, nicht passend, bereits durch vorhandene Skills abgedeckt oder prüfungsrelevant.

Aktuelle verfügbare Schulungen:

- Bewerberdaten sicher bearbeiten
- Bewerberkommunikation Basics
- Freundliche IT-Support-Kommunikation
- Interviewführung Grundlagen
- Tickets bearbeiten Grundlagen

Aktuelle noch nicht gekaufte Schulungen:

- IT-Fehleranalyse Praxis
- IT-Sicherheit für Support-Teams
- Stellenanzeigen klar formulieren
- Wissensdatenbank und Dokumentation
- Zusammenarbeit mit Fachabteilungen

## Review-Logik

Der ReviewAgent dient nicht dazu, HR zu ersetzen.
Er prüft, ob die erzeugten Empfehlungen nachvollziehbar und kataloggebunden sind.

Er berücksichtigt folgende Aspekte:

| Bewertungsaspekt | Umsetzung im Prototyp |
| --- | --- |
| Transparenz | Jede Empfehlung braucht eine Begründung. |
| Datenschutz | Es werden nur notwendige Mitarbeiterdaten verwendet. |
| Sensible Daten | Gesundheitsdaten, Leistungsdefizite oder Persönlichkeitsbewertungen sollen nicht verwendet werden. |
| Menschliche Verantwortung | HR muss den Plan prüfen und freigeben. |
| Datenqualität | Agenten dürfen nur Schulungen aus der Datenbank empfehlen. |
| Fallback | Wenn keine passende Schulung gefunden wird, wird keine Schulung erfunden. |
| Auditierbarkeit | Empfehlungen und Prüfhinweise werden mit Quelle und Begründung gespeichert. |

Wenn für eine Kompetenzlücke keine passende Schulung existiert, zeigt der Prototyp:

```text
Für diese Kompetenz wurde keine passende Schulung im Katalog gefunden.
Eine manuelle Prüfung durch HR ist erforderlich.
```

## Datenbank

Die Daten werden in einer lokalen SQLite-Datenbank gespeichert:

```text
backend/data/learning_onboarding.sqlite3
```

Darin liegen unter anderem:

- Mitarbeitende
- Rollen
- Kompetenzen
- Rollenzuordnungen
- Schulungen
- Schulungszuordnungen zu Kompetenzen
- Onboarding-Pläne
- Einladungen
- zur Prüfung vorgemerkte Schulungen
- Audit-Logs

Die Startdaten werden in folgender Datei definiert:

```text
backend/learning_db.py
```

## Frontend

Die Benutzeroberfläche ist mit Next.js umgesetzt.
Sie enthält:

- Formular für neue Mitarbeitende
- Rollenauswahl
- Abteilungsauswahl
- Eingabefelder für vorhandene Fähigkeiten und Kompetenzlücken
- Anzeige empfohlener Schulungen
- Anzeige durch Skills übersprungener Schulungen
- Button für trotzdem zu sendende Einladungen
- Bereich für noch nicht gekaufte Schulungen
- Review-Ergebnis mit Kataloglücken

Das Design orientiert sich am dunklen Lechler-AI-Chat-Stil.

## Backend

Das Backend ist mit FastAPI umgesetzt.
Es stellt REST-Endpunkte für Rollen, Schulungen, Mitarbeitende, Empfehlungen, Einladungen und Prüfmarkierungen bereit.

Wichtige Endpunkte:

| Endpoint | Zweck |
| --- | --- |
| `GET /health` | Prüft, ob das Backend läuft. |
| `GET /roles` | Liefert verfügbare Rollen. |
| `GET /roles/{role_id}/competency-profile` | Liefert das Kompetenzprofil einer Rolle. |
| `GET /trainings` | Liefert den Schulungskatalog. |
| `POST /onboarding-plan/generate` | Erstellt einen Onboarding-Plan. |
| `POST /employees/{employee_id}/trainings/{training_id}/invite` | Sendet bzw. simuliert eine Schulungseinladung. |
| `POST /trainings/{training_id}/mark-for-review` | Merkt eine noch nicht gekaufte Schulung zur Prüfung vor. |
| `GET /training-review-marks` | Zeigt zur Prüfung vorgemerkte Schulungen. |

## Projektstruktur

```text
Prototyp/
├── app/
│   ├── page.tsx
│   ├── layout.tsx
│   └── globals.css
├── backend/
│   ├── onboarding_api.py
│   ├── recommendation_agents.py
│   ├── learning_db.py
│   ├── data/
│   │   └── learning_onboarding.sqlite3
│   ├── mcp_tools/
│   │   └── cornerstone_mock.py
│   ├── services/
│   │   ├── audit_log_service.py
│   │   ├── learning_matcher.py
│   │   ├── onboarding_plan_service.py
│   │   ├── profile_service.py
│   │   └── review_service.py
│   └── tests/
│       └── test_learning_onboarding.py
├── package.json
├── tsconfig.json
└── README.md
```

## Installation

### Voraussetzungen

- Node.js
- Python 3.11 oder kompatibel
- virtuelle Python-Umgebung für das Backend
- optional: eigener OpenAI API Key in `backend/.env`

### Frontend-Abhängigkeiten installieren

```bash
npm install
```

### Backend-Abhängigkeiten installieren

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install fastapi uvicorn openai python-dotenv
```

Je nach lokaler Umgebung können weitere Pakete bereits installiert sein.

### OpenAI API Key eintragen

Für die LLM-basierte Bewertung benötigt jede Person einen eigenen OpenAI API Key.
Der Key wird nicht auf GitHub hochgeladen, sondern lokal in einer `.env`-Datei gespeichert.

Beispieldatei kopieren:

```bash
cd backend
cp .env.example .env
```

Danach in `backend/.env` den eigenen Key eintragen:

```text
OPENAI_API_KEY=sk-dein-openai-api-key-hier
```

Die Datei `backend/.env` ist in `.gitignore` ausgeschlossen und soll nicht committed werden.
Ohne API Key kann der Prototyp mit lokaler Fallback-Logik laufen, die LLM-Begründungen sind dann jedoch eingeschränkt.

## Projekt starten

### Backend starten

```bash
cd /Applications/UNI/Prototyp/Prototyp/backend
.venv/bin/python -m uvicorn onboarding_api:app --reload --port 8001 --app-dir /Applications/UNI/Prototyp/Prototyp/backend
```

### Frontend starten

```bash
cd /Applications/UNI/Prototyp/Prototyp
npm run dev -- -p 3001
```

Danach im Browser öffnen:

```bash
http://localhost:3001
```

## Tests und Prüfung

### Backend-Tests

```bash
cd /Applications/UNI/Prototyp/Prototyp
python3 -m unittest discover -s backend/tests
```

### TypeScript-Prüfung

```bash
cd /Applications/UNI/Prototyp/Prototyp
npx tsc --noEmit --incremental false
```

## Technologiestack

- Next.js
- React
- TypeScript
- FastAPI
- Python
- SQLite
- OpenAI API optional
- lokaler Cornerstone-Mock als simulierte MCP-Anbindung

## Besonderheiten

- Fokus auf Onboarding statt allgemeiner Weiterbildung
- reduzierte Rollenbasis für bessere Nachvollziehbarkeit
- klare Trennung zwischen Kompetenzprofilen und Schulungen
- keine erfundenen Schulungen
- Review-Ergebnis für Kataloglücken
- HR bleibt finale Entscheidungsinstanz
- Empfehlungen sind begründet und auditierbar

## Zusammenfassung

Der Prototyp zeigt, wie KI-Agenten HR beim Onboarding unterstützen können, ohne die Entscheidung vollständig zu automatisieren.
Die Agenten analysieren Rolle, Kompetenzen, vorhandene Fähigkeiten und Kompetenzlücken, gleichen diese mit dem Schulungskatalog ab und erzeugen einen nachvollziehbaren Onboarding-Plan.
Wenn keine passende Schulung existiert, wird dies transparent als manueller Prüfpunkt für HR angezeigt.
