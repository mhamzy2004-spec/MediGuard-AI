# MediGuard AI

**An intelligent prescription and medication-adherence assistant** for patients in Pakistan and the caregivers who help them.

A patient adds a prescription, and each medicine is matched against a medicine database. Once the prescription is reviewed, the app builds a daily schedule and reminds the patient to take each dose. An AI module can also suggest which medicine is shown in a photo of its box.

> **Safety first.** MediGuard AI never treats its own output as clinically verified. Every OCR, AI or RxNorm match is a *candidate* that a person must review before it can drive a schedule.

---

## Repository layout

| Folder | What it is | Stack | Owner |
| --- | --- | --- | --- |
| [`Hamza_Backend/`](Hamza_Backend/) | REST API: auth, prescriptions, verification, schedules, reminders, medicine lookup | FastAPI, SQLAlchemy 2, PostgreSQL, Alembic, JWT | Hamza |
| [`Laiba_AI_Models/`](Laiba_AI_Models/) | Medicine recognition from a photo of the box (visual similarity + OCR + fuzzy matching) | PyTorch ResNet50, PaddleOCR, RapidFuzz | Laiba |
| [`Mehr_Flutter_App/`](Mehr_Flutter_App/) | The patient and caregiver app | Flutter 3.50 (Android, Windows, Web) | Mehr un Nisa |
| [`Shared_Docs/`](Shared_Docs/) | Shared team documents | n/a | Everyone |

How the parts fit together:

```text
 Flutter app  ──HTTP + JWT──▶  FastAPI backend  ──▶  PostgreSQL
                                     │
                                     └──▶  RxNorm API (US NLM) for medicine lookup

 AI module (command line only for now; not yet called by the backend)
```

## Current status

| Part | Works today | Not yet |
| --- | --- | --- |
| Backend | Register, log in, JWT auth, roles; prescriptions; verification eligibility; schedules; reminders; RxNorm search | An endpoint that returns the patient's ID, endpoints to verify items, activate schedules and record a taken dose, and CORS for the web app |
| AI module | Command-line recognition of a medicine box photo | An HTTP endpoint the app can call |
| Frontend | Login and signup on the live API. Home, Schedule, dose reminder, Scan and Review, Notifications and Profile screens | Most screens show **sample data**, clearly labelled, until the backend gaps above are closed |

Details and the full gap list: [context.md](context.md) §3.4 and [progress.md](progress.md).

---

## Running the full project

You need three things running: **PostgreSQL**, the **backend**, and the **Flutter app**. The AI module is optional and runs on its own.

### Prerequisites

| Tool | Version | Used by |
| --- | --- | --- |
| Git | any | everything |
| Python | 3.11 or newer recommended | backend, AI module |
| PostgreSQL | a recent version, running locally | backend |
| Flutter SDK | **3.50.1** or newer (Dart 3.14+) | frontend |
| Android Studio + an emulator | optional | running the app on Android |
| Visual Studio 2022 with "Desktop development with C++" | optional | running the app on Windows |

Check your setup with `python --version`, `psql --version` and `flutter doctor`.

### 1. Get the code

```bash
git clone https://github.com/mhamzy2004-spec/MediGuard-AI.git
cd MediGuard-AI
git checkout feature/hamza-backend
```

`main` only holds the empty team folders. All working code is on `feature/hamza-backend`.

### 2. Create the database

Create an empty PostgreSQL database. The name is up to you, but it must match `DB_NAME` in step 3.

```bash
psql -U postgres -c "CREATE DATABASE mediguard;"
```

### 3. Start the backend

The commands below are for Windows (PowerShell or cmd). Notes for macOS and Linux follow.

```bash
cd Hamza_Backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and fill in:

| Key | Value |
| --- | --- |
| `DB_HOST`, `DB_PORT` | usually `localhost` and `5432` |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | your database from step 2 |
| `JWT_SECRET_KEY` | **at least 64 characters**, or the server refuses to start. Generate one with `python -c "import secrets; print(secrets.token_urlsafe(64))"` |
| `JWT_ALGORITHM` | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` |

Then create the tables and start the server:

```bash
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Check that it works:
- <http://127.0.0.1:8000/health> returns `{"status": "healthy"}`
- <http://127.0.0.1:8000/db-health> returns 200 when the database is reachable
- <http://127.0.0.1:8000/docs> opens the interactive Swagger UI

**On macOS or Linux**, activate the environment with `source .venv/bin/activate` and copy the file with `cp .env.example .env`.

`requirements.txt` is saved as UTF-16. Recent versions of pip read it fine. If yours fails, upgrade pip with `python -m pip install --upgrade pip`.

Run the backend tests with `pytest` from inside `Hamza_Backend/`.

### 4. Run the Flutter app

Leave the backend running. In a second terminal:

```bash
cd Mehr_Flutter_App
flutter pub get
flutter run -d windows
```

The Windows app talks to `http://127.0.0.1:8000` by default. For Android, the web and other options, see [Mehr_Flutter_App/README.md](Mehr_Flutter_App/README.md).

Create an account on the Sign up screen, then log in.

### 5. (Optional) Try the AI module

The AI module is a set of command-line scripts and has no requirements file yet. It needs PyTorch, which is a large download, so use its own virtual environment:

```bash
cd Laiba_AI_Models
python -m venv .venv
.venv\Scripts\activate
pip install torch torchvision paddlepaddle paddleocr rapidfuzz pandas numpy pillow openpyxl
python scripts/hybrid_recognition.py path\to\medicine_box_photo.jpg
```

It prints the OCR text, the best candidate and the top five matches, with `CANDIDATE_IDENTIFIED` or `UNCERTAIN`. Results are never verified. The scripts read the medicine dataset from `Hamza_Backend/datasets/` and precomputed image features from `Laiba_AI_Models/datasets/features/`, so run them from inside this repository.

---

## Branches

| Branch | Purpose |
| --- | --- |
| `main` | Team folder skeleton only |
| `feature/hamza-backend` | **Integration branch.** Backend, AI module and the merged frontend |
| `feature/mehr-frontend` | Frontend work in progress. It is merged into `feature/hamza-backend` after each reviewed batch |

## Project documentation

| File | What's in it |
| --- | --- |
| [agent.md](agent.md) | Start here: goal, current status, next steps, rules summary |
| [context.md](context.md) | The whole system: backend architecture, data model, business rules, AI pipeline, known gaps |
| [decision.md](decision.md) | Every design and engineering decision (`D-xxx`) and why it was made |
| [progress.md](progress.md) | Milestones, requests to other teams, the change log |
| [tracker.md](tracker.md) | Cross-references between decisions, tasks and gaps |
| [Mehr_Flutter_App/README.md](Mehr_Flutter_App/README.md) | Running and developing the Flutter app |

## Troubleshooting

| Problem | Fix |
| --- | --- |
| Backend exits with a `JWT_SECRET_KEY` error | The key in `.env` is missing or shorter than 64 characters |
| `/db-health` returns 503 | PostgreSQL isn't running, or the `DB_*` values in `.env` are wrong |
| `alembic upgrade head` can't connect | Same as above. Also check that the database from step 2 exists |
| The app says it can't reach the server | Make sure uvicorn is running on port 8000 with `--host 0.0.0.0`. The Android emulator must use `10.0.2.2`, not `127.0.0.1` |
| The web app shows only sample data | Expected. The backend has no CORS yet, so the web build uses sample data by default |
| Logged out after a while | Access tokens last 30 minutes and there is no refresh token yet. Log in again |
