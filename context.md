# MediGuard AI: Project Context

> Facts about the whole repository. Status lives in [progress.md](progress.md), rationale in [decision.md](decision.md), and ID cross-references in [tracker.md](tracker.md).
> Last analyzed: 2026-12-03, branch `feature/hamza-backend` @ `243ceea`.

## 1. What the product is

**MediGuard AI** is an *Intelligent Prescription and Medication Adherence Assistant*. It is a final-year/team project targeting Pakistani patients. The core idea:

1. A patient adds a prescription, either typed in or later extracted by OCR from a photo.
2. Each prescribed medicine is matched against a medicine database (a local Pakistani dataset plus the US NLM **RxNorm** API).
3. Once a prescription and its items are **verified**, the patient can create **medication schedules**, which generate **reminders**.
4. Reminders track adherence (`pending → sent → taken / missed / skipped / cancelled`).
5. An AI module identifies a medicine from a photo of its box (visual similarity + OCR + fuzzy matching).

Safety is a design principle throughout. Nothing is treated as clinically verified automatically. Every AI or RxNorm match is a *candidate* that needs review before it can drive a schedule.

## 2. Team and repository layout

| Folder | Owner | Stack | Status |
|---|---|---|---|
| [Hamza_Backend/](Hamza_Backend/) | Hamza (`mhamzy2004-spec`) | FastAPI, SQLAlchemy 2, PostgreSQL, Alembic, JWT | Working core API |
| [Laiba_AI_Models/](Laiba_AI_Models/) | Laiba | PyTorch ResNet50, PaddleOCR, RapidFuzz | CLI scripts, not yet exposed via API |
| [Mehr_Flutter_App/](Mehr_Flutter_App/) | Mehr un Nisa | Flutter (Android, Windows, Web) | Fresh scaffold, **our working area** |
| [Shared_Docs/](Shared_Docs/) | Everyone | n/a | Empty (`.gitkeep` only) |

Branches: `main` holds only empty team folders. All real work is on `feature/hamza-backend`.

**Frontend agents may read everything but may only change `Mehr_Flutter_App/` and the root docs.** See [decision.md](decision.md) D-001.

## 3. Backend (Hamza_Backend)

### 3.1 Architecture
`app/main.py` registers routers. The code is layered as `api/` (routers) → `services/` (business logic) → `models/` (SQLAlchemy). Pydantic request/response models live in `schemas/`. Cross-cutting code sits in `core/`:
- `core/config.py`: loads `.env` and **requires** `JWT_SECRET_KEY` of at least 64 chars (the app won't start without it).
- `core/security.py`: hashes passwords with `pwdlib` (Argon2) and issues HS256 JWT access tokens (`sub`=user id, `type`=access, default expiry 30 min). **No refresh token.**
- `core/dependencies.py`: `get_current_user` (Bearer) and `require_roles(...)`.
- `core/permissions.py`: ownership checks. A patient can access their own records. A caregiver can access patients linked via an *approved* `caregiver_patients` row.
- `integrations/rxnorm.py`: async httpx client for `rxnav.nlm.nih.gov`.
- `db/database.py`: PostgreSQL via `psycopg` 3, configured from the `.env` keys `DB_HOST/PORT/NAME/USER/PASSWORD`.
- Migrations: 5 Alembic revisions (users → profiles → medicines → prescriptions → schedules/reminders).
- Tests: `app/tests/` (pytest + MagicMock) cover auth, schedules and reminders.

### 3.2 Data model
```
users (id, full_name, email, password_hash, role[patient|doctor|caregiver|admin], is_active)
 ├─ patients   (user_id 1:1, date_of_birth, gender, phone_number)
 ├─ doctors    (user_id 1:1, specialization, license_number, hospital_name, phone_number)
 └─ caregivers (user_id 1:1, phone_number)
caregiver_patients (caregiver_id, patient_id, relationship_type, is_approved)
medicines (rxcui, medicine_name, generic_name, brand_name, active_ingredient, strength, dosage_form, manufacturer, source, is_active)
prescriptions (patient_id, doctor_id?, prescription_date, image_url, extracted_text, status=pending_review)
 └─ prescription_items (medicine_id?, extracted_medicine_name, dosage, frequency, duration, instructions, ocr_confidence, verification_status=pending_review)
     └─ medication_schedules (scheduled_time, timezone=Asia/Karachi, start_date, end_date?, instructions, is_active=false)
         └─ medication_reminders (scheduled_at tz-aware, status, sent_at, responded_at)
```

### 3.3 Business rules the UI must respect
- Self-registration only allows the `patient` or `caregiver` role. Registering creates the matching profile row.
- A schedule can only be created when the item is **eligible**: prescription `status == verified`, item `verification_status == verified`, the item is linked to an active medicine. `GET /verification/eligibility/{item_id}` returns `reasons[]`.
- New schedules start with `is_active = false`. Reminders can only be created for active schedules, must be in the future, must fall within the schedule's date range, and must match `scheduled_time` exactly in the schedule's timezone.
- Errors follow the FastAPI shape: `{"detail": "message"}`, or for 422 `{"detail": [{loc, msg, type}]}`.

The full endpoint contract for the app is in [Mehr_Flutter_App/context.md](Mehr_Flutter_App/context.md#3-backend-api-contract).

### 3.4 Known backend gaps (owned by the backend team; frontend does not fix them)
| ID | Gap | Frontend impact |
|---|---|---|
| G-01 | No endpoint returns the logged-in user's `patient_id` / `caregiver_id` (`/auth/me` returns the user only) | Patient-scoped endpoints need `patient_id` |
| G-02 | No endpoints to verify prescriptions/items, activate schedules, or update reminder status (taken/missed) | The full adherence flow can't be finished from the app |
| G-03 | `/schedules/*` endpoints have **no authentication** | Security issue; the app still sends a token |
| G-04 | No CORS middleware | Flutter **web** can't call the API; use Android/Windows |
| G-05 | AI recognition is CLI-only, no HTTP endpoint | The scan-medicine feature is blocked |
| G-06 | No caregiver-linking, profile-update, or doctor endpoints | Caregiver/profile features are limited |
| G-07 | No refresh token; access token lasts 30 min | The app must re-login on 401 |
| G-08 | `.env.example` contains a real-looking DB password; `requirements.txt` is UTF-16 encoded | Report to the backend owner |

## 4. AI module (Laiba_AI_Models)
- Dataset: `Hamza_Backend/datasets/MediGuard_AI_Dataset_V12.xlsx`. It holds 170 Pakistani medicines (`PK-MED-xxx`) with sheets Medicines, Pill_Recognition_Features, Disease_Mapping, RxCUI_Review, Dataset_Summary, Integration_Notes, Cleanup_Log. It is a **research dataset and not clinically verified**. `proposed_rxcui` values are candidates only.
- Reference images: `datasets/medicine_images/PK-MED-xxx/box/*` (about 168 box photos), with precomputed `datasets/features/resnet50_features.npy` (N×2048) and `feature_metadata.csv`.
- Pipeline (`scripts/hybrid_recognition.py`):
  - ResNet50 cosine similarity (weight 0.40) + PaddleOCR text → RapidFuzz brand/generic/strength match (weight 0.60).
  - A strength mismatch multiplies the score by 0.3.
  - Output `status` is `CANDIDATE_IDENTIFIED` or `UNCERTAIN`, plus `reason`, `best_candidate`, `top_candidates[5]`, `ocr_text`, `average_ocr_confidence`.
  - Results always count as "NOT VERIFIED".
- Thresholds: hybrid ≥85, brand ≥90, generic ≥85, visual ≥0.75, margin ≥10.

## 5. Frontend (Mehr_Flutter_App)
A default `flutter create` counter app, package `intelligent_medication_assistant`, targeting Android, Windows and Web (no iOS folder). It uses the `material_ui` package for Material widgets and Dart dot-shorthands.
- It requires **Dart ≥3.14 / Flutter ≥3.47**, but the dev machine has Flutter 3.38.6 / Dart 3.12. An upgrade is needed before it builds (D-015).

Frontend details, the API contract and the plan are in [Mehr_Flutter_App/context.md](Mehr_Flutter_App/context.md).

## 6. Running the backend locally (for frontend testing)
```bash
cd Hamza_Backend
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt          # file is UTF-16; pip handles it
copy .env.example .env                   # then set DB_* and a 64+ char JWT_SECRET_KEY
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Swagger UI is at `http://127.0.0.1:8000/docs`. From the Android emulator, use `http://10.0.2.2:8000`.
