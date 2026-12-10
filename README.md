# SewCAD-Zim - Desktop CAD for Zimbabwean Tailors

> Desktop CAD that turns body measurements into printable sewing patterns for Zimbabwean tailors.

SewCAD is a hybrid desktop application that helps tailors in Zimbabwe generate accurate sewing patterns from client body measurements, instead of drafting by hand on brown paper.

A tailor enters a client's measurements once, selects a style (Bodice, Trouser, Dress or Shirt), and SewCAD instantly generates a precise, printable pattern with correct seam allowances.

It also manages clients, measurement history, fabric stock and orders in one place, so a small tailoring shop can work faster, waste less fabric and keep professional records.

---

## ✨ Features

- **Enter Measurements:** Bust, waist, hip, shoulder, arm length, inseam
- **Generate Patterns:** Bodice, Trouser, Dress and Shirt with one click
- **Edit with Bézier Curves:** Drag points to adjust fit (Qt canvas)
- **Add Seam Allowance:** Automatic 1.5 cm, adjustable per piece
- **Manage Clients:** Full client list and measurement history over time
- **Manage Fabrics:** Track fabric type, colour, width, price and stock
- **Manage Projects / Orders:** Draft → Cutting → Sewing → Done, with due date and cost
- **Export & Print:** Print pattern pieces to A4 / A0, export to PDF / SVG
- **Offline-First:** Works without internet, syncs when online

## 🏗️ Hybrid Architecture

Each technology does what it is best at. The components communicate via JSON over a REST API.

```
[ Python + Qt (PySide6) ]  <--JSON / REST-->  [ Java + Spring Boot ]  <--->  [ PostgreSQL ]
   (Frontend / Drawing)                          (Backend API / Security)
                                                        |
                                                        +--> [ Python Pattern Engine (FastAPI) ]
                                                               (Bézier maths)
```

| Layer | Technology | Why This Choice? |
| --- | --- | --- |
| **Frontend / Drawing** | Python + Qt (PySide6) | Best for CAD drawing, dragging Bézier points, zoom and print |
| **Backend API** | Java 21 + Spring Boot | Strong for enterprise backends, security, validation and DB rules |
| **Pattern Engine** | Python + FastAPI | Best for maths, quick prototyping and Bézier calculations |
| **Database** | PostgreSQL 15 | Relational, with JSONB for Bézier points |
| **Container** | Docker + Docker Compose | Run DB + Backend + Engine with one command |
| **CI/CD** | GitHub Actions | Auto test and build on every push |
| **Testing** | JUnit 5 (Java) + pytest (Python) | Test both backends |

### Real Flow: Tailor Clicks "Generate Bodice"

1. **Qt (Python)** collects the measurements:
   ```json
   { "bust": 100, "waist": 80, "hip": 110 }
   ```
2. **Qt sends them to Spring Boot:**
   `POST http://localhost:8080/api/patterns/generate`
3. **Spring Boot saves to Postgres**, then calls the Python Engine:
   `POST http://localhost:5000/generate-bodice`
4. **Python Engine calculates the Bézier points** and returns:
   ```json
   { "piece": "Front", "bezier_points": [[0,0],[10,20],[30,40]], "seam": 1.5 }
   ```
5. **Spring Boot saves the pieces to the DB** and returns them to Qt
6. **Qt draws the pattern** on screen

## 🛠️ Tech Stack

- **Frontend:** Python 3.11+ and PySide6 (Qt)
- **Backend:** Java 21, Spring Boot 3, Spring Data JPA
- **Pattern Engine:** Python, FastAPI, NumPy
- **Database:** PostgreSQL 15 (JSONB for Bézier points)
- **Container:** Docker and Docker Compose
- **CI/CD:** GitHub Actions
- **Build Tools:** Maven (Java) and pip (Python)
- **Testing:** JUnit 5 and Mockito (Java), pytest (Python)

## 📁 Project Structure

```
SewCAD-Zim/
├── frontend-qt/          -> Python + PySide6 desktop app
│   ├── main.py           -> Qt app entry
│   ├── ui/               -> Qt .ui files / windows
│   ├── canvas/           -> Pattern drawing canvas
│   └── api_client.py     -> Talks to Spring Boot via REST
├── backend-java/         -> Java + Spring Boot REST API
│   ├── src/main/java/com/sewcad/
│   │   ├── controller/   -> REST controllers
│   │   ├── service/      -> Business logic
│   │   ├── model/        -> JPA entities (7 tables)
│   │   └── repository/   -> JPA repositories
│   └── application.properties
├── engine-python/        -> Python pattern engine
│   ├── main.py           -> FastAPI app (port 5000)
│   ├── bodice.py         -> Bodice Bézier maths
│   ├── trouser.py        -> Trouser Bézier maths
│   └── tests/            -> pytest
├── docs/                 -> ER diagram, SQL schema, dissertation Chapter 3
├── docker-compose.yml    -> Postgres + Backend + Engine
├── .github/workflows/    -> CI/CD
└── README.md
```

## 🗄️ Database Design

### Tables

The database has 7 tables:

- **users:** The tailor who owns the shop
- **clients:** Customers of the tailor
- **measurement_profiles:** Bust, waist, hip, etc. One client can have many profiles over time
- **patterns:** The design itself (Bodice, Trouser, Dress, Shirt)
- **pattern_pieces:** Front, Back, Sleeve. Bézier points are stored as JSONB
- **fabrics:** Fabric stock in the shop
- **projects:** The actual job. Links Client + Pattern + Fabric

**Key relationships:**

- 1 User → many Clients, Patterns and Fabrics
- 1 Client → many MeasurementProfiles and many Projects
- 1 Pattern → many PatternPieces
- 1 Project = 1 Client + 1 Pattern + 1 Fabric

### SQL: Create the Database

```sql
CREATE DATABASE sewcaddb;
\c sewcaddb;

CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    shop_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE clients (
    client_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    notes TEXT
);

CREATE TABLE measurement_profiles (
    profile_id SERIAL PRIMARY KEY,
    client_id INT REFERENCES clients(client_id) ON DELETE CASCADE,
    bust NUMERIC(5,1),
    waist NUMERIC(5,1),
    hip NUMERIC(5,1),
    shoulder NUMERIC(5,1),
    arm_length NUMERIC(5,1),
    inseam NUMERIC(5,1),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE patterns (
    pattern_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    profile_id INT REFERENCES measurement_profiles(profile_id),
    pattern_name VARCHAR(100) NOT NULL,
    pattern_type VARCHAR(20) CHECK (pattern_type IN ('Bodice','Trouser','Dress','Shirt')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE pattern_pieces (
    piece_id SERIAL PRIMARY KEY,
    pattern_id INT REFERENCES patterns(pattern_id) ON DELETE CASCADE,
    piece_name VARCHAR(50) NOT NULL,
    bezier_points JSONB,
    seam_allowance NUMERIC(4,1) DEFAULT 1.5
);

CREATE TABLE fabrics (
    fabric_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    fabric_name VARCHAR(100) NOT NULL,
    fabric_type VARCHAR(50),
    colour VARCHAR(30),
    width_cm NUMERIC(5,1),
    price_per_metre NUMERIC(8,2),
    stock_metres NUMERIC(8,2) DEFAULT 0
);

CREATE TABLE projects (
    project_id SERIAL PRIMARY KEY,
    client_id INT REFERENCES clients(client_id),
    pattern_id INT REFERENCES patterns(pattern_id),
    fabric_id INT REFERENCES fabrics(fabric_id),
    status VARCHAR(20) DEFAULT 'Draft'
        CHECK (status IN ('Draft','Cutting','Sewing','Done')),
    due_date DATE,
    total_cost NUMERIC(10,2)
);
```

## 🐳 Docker: Run Everything With One Command

### docker-compose.yml

```yaml
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: sewcaddb
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend-java:
    build: ./backend-java
    ports:
      - "8080:8080"
    depends_on:
      - db
    environment:
      SPRING_DATASOURCE_URL: jdbc:postgresql://db:5432/sewcaddb

  engine-python:
    build: ./engine-python
    ports:
      - "5000:5000"
    depends_on:
      - backend-java

volumes:
  postgres_data:
```

### Run

```bash
docker compose up --build
```

- **Frontend (Qt):** Run locally with `python frontend-qt/main.py`
- **Backend API:** `http://localhost:8080`
- **Engine API:** `http://localhost:5000`
- **Database:** `localhost:5432`

## 🔄 CI/CD: GitHub Actions

Every push and pull request automatically runs the workflow below.

```yaml
# .github/workflows/ci.yml
name: SewCAD CI

on: [push, pull_request]

jobs:
  test-java:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          java-version: '21'
          distribution: 'temurin'
      - run: cd backend-java && mvn test

  test-python:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: |
          pip install -r engine-python/requirements.txt
          pip install pytest
          pytest engine-python/tests/

  docker-build:
    needs: [test-java, test-python]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker compose build
```


## 🚀 How To Run

### 1. Prerequisites

Python 3.11+, Java 21+, PostgreSQL 15+, Docker, Maven

### 2. Clone

```bash
git clone https://github.com/devel0per-code/SewCAD-Zim.git
cd SewCAD-Zim
```

### 3. With Docker (Recommended)

```bash
docker compose up --build
python frontend-qt/main.py
```

### 4. Without Docker (Manual)

```bash
# Database
psql -U postgres -f docs/schema.sql

# Backend (Java)
cd backend-java && mvn spring-boot:run

# Engine (Python), in a new terminal
cd engine-python && pip install -r requirements.txt && uvicorn main:app --port 5000

# Frontend (Qt), in a new terminal
cd frontend-qt && pip install -r requirements.txt && python main.py
```

## 📝 Example JSON

### Measurement Profile

```json
{
  "profile_id": 1,
  "client_id": 2,
  "bust": 100,
  "waist": 80,
  "hip": 110,
  "shoulder": 40,
  "arm_length": 60,
  "inseam": 75
}
```

### Pattern Piece (from the Python Engine)

```json
{
  "piece": "Front",
  "bezier_points": [[0,0],[10,20],[30,40],[50,60]],
  "seam_allowance": 1.5
}
```

## 🎯 Roadmap

- [ ] Phase 1: Python + Qt window, Client and Measurement CRUD
- [ ] Phase 2: Python Pattern Engine (Bodice) + pytest
- [ ] Phase 3: Java + Spring Boot API + Postgres
- [ ] Phase 4: Connect Qt → Java → Python Engine via REST
- [ ] Phase 5: Bézier editor, seam allowance, fabrics and projects
- [ ] Phase 6: Docker, CI/CD, print and export to PDF / SVG

## 👤 Author

**Farai Mthabisi Mhindurwa**
Computer Science Student | Harare, Zimbabwe
Building tools for local tailors and farmers.

## 📄 License

MIT License. Free for tailors and students to use and learn from.