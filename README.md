# SewCAD-Zim: Desktop CAD for Zimbabwean Tailors

SewCAD turns body measurements into printable sewing patterns. It is a desktop app that works offline, with an optional server mode.

> **Patterns are first drafts.** They have not yet been fit-tested. Sew a test garment before cutting good fabric.

## Features
- Blocks: bodice, skirt, trouser, sleeve, dress, jacket, coat, shirt and jumpsuit
- Drag points to adjust curves
- Seam allowance for all pieces or one piece at a time
- Save and reopen edited patterns
- PDF export at true scale (A3, A4 or A0) and SVG export
- Client records with measurement history
- Order tracking and fabric stock list

## Measurements (cm)
Bust, waist, hip, shoulder, neck, back length, arm length and inseam.

## Run offline
Requires Python 3.11 or newer.

```bash
pip install -r frontend-qt/requirements.txt
python frontend-qt/main.py
```

Data is saved in `sewcad.db` in your user folder. Back it up regularly.

## Run with the server (optional)
Requires Docker Desktop.

```bash
docker compose up --build
```

In a second Command Prompt:

```bat
set SEWCAD_API=http://localhost:8080
python frontend-qt/main.py
```

| Service | Technology | Port |
| --- | --- | --- |
| API | Java 21, Spring Boot | 8080 |
| Pattern engine | Python, FastAPI | 5000 |
| Database | PostgreSQL 15 | 5432 |

In server mode, clients, measurements and pattern previews go through the API. Orders, fabrics and saved patterns stay on the computer.

**Upload offline clients** copies clients and measurements to the server. It is one-way, not full synchronisation.

## Printing
Print at **Actual size (100%)**. Check that the test square measures 5 cm, then join the pages along the frames.

## Tests
```bash
cd engine-python && python -m pytest
cd backend-java && mvn test
```

GitHub Actions runs both sets of tests and builds the Docker images.

## Project structure
```
frontend-qt/     Desktop app (PySide6)
engine-python/   Pattern drafting, PDF export, API for the engine
backend-java/    Spring Boot REST API
docs/            Database schema
```

## Known limitations
- No user login or HTTPS. Do not expose the server to the internet.
- The database password in `docker-compose.yml` is for development only.
- Jacket, coat and shirt drafts have no collar, facing or button stand.
- Edited points do not update matching seams or darts.
- Orders do not reduce fabric stock.

## Planned
- Fit testing with tailors
- Two-way synchronisation and user accounts
- Linking orders to saved clients and fabrics

## Author
**Farai Mthabisi Mhindurwa**, Computer Science student, Harare, Zimbabwe
