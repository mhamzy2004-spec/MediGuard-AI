# Mehr_Flutter_App: Frontend Context

> Facts that frontend work needs. Project-wide context: [../context.md](../context.md). Rules: [instruction.md](instruction.md). Status: [progress.md](progress.md). Decisions: [../decision.md](../decision.md).
> Last updated: 2026-12-03.

## 1. The app
The Flutter client for **MediGuard AI**. Patients, and caregivers acting for them, use it to sign in, manage prescriptions, look up medicines, see verification status, and follow medication schedules and reminders.

Target users include elderly patients and caregivers in Pakistan, so the app must be **accessible**: large text, high contrast, clear status, big tap targets and plain language.

| Item | Value |
|---|---|
| Package name | `intelligent_medication_assistant` |
| Android app id | `com.example.intelligent_medication_assistant` (placeholder) |
| Platforms | Android, Windows, Web (no iOS folder) |
| SDK constraint | `sdk: ^3.14.0` (lock file needs Flutter ≥3.47.0) |
| Material import | `package:material_ui/material_ui.dart` (keep this convention) |
| Lints | `flutter_lints ^6.0.0` |
| Current code | Batch A foundation: `lib/app/` (theme, routing, dev gallery), `lib/core/` (widgets, network, storage, config, assets). Features start in Batch B |

**Toolchain:** Flutter 3.50.1 / Dart 3.14.0 (upgraded 2026-12-03, D-015). In 3.50, `flutter/material.dart` is deprecated; use `material_ui` (D-027).

## 2. Target architecture (D-003, D-023)
Feature-first, layered, one responsibility per file. UI design, screens and navigation are in [ui_plan.md](ui_plan.md).

```
lib/
  main.dart                 # bootstrap only (ProviderScope + App)
  app/
    app.dart                # MaterialApp.router
    theme/                  # tokens (colors, text, spacing, radius, breakpoints) + ThemeData light/dark
    routing/                # go_router, route names, patient/caregiver shells
  core/
    config/                 # env (API_BASE_URL, demo mode via --dart-define)
    network/                # ApiClient (dio), interceptors, ApiException mapping
    storage/                # secure token storage
    widgets/                # shared components (buttons, fields, chips, dose strip, layout, states, AppImage)
    utils/                  # formatters, validators
  features/
    <feature>/
      data/                 # models, <x>_repository.dart (interface), api_<x>_repository.dart, demo_<x>_repository.dart
      presentation/
        providers/          # Riverpod notifiers / providers
        screens/            # one screen per file
        widgets/            # feature-specific components
assets/
  fonts/                    # Atkinson Hyperlegible Next (OFL)
  images/                   # brand/, onboarding/, demo/, medicines/  (alt text in the asset registry)
test/                       # mirrors lib/
```

Features: `onboarding`, `auth`, `dashboard`, `notifications`, `prescription`, `medicines`, `schedule`, `reminders`, `adherence`, `profile`, `caregiver`.

Packages: `flutter_riverpod`, `go_router`, `dio`, `flutter_secure_storage`, `intl`, `image_picker` (D-030). Dev: `mocktail`.

### Team reference docs (`doc/`, read-only inputs)
- `UI_DESIGN_SPEC.md`: authoritative screen content, safety rules, 8-screen first milestone, purple palette.
- `AGENT_PROJECT_CONTEXT.md`: goals, boundaries, healthcare safety rules.
- `MediGuard_Mehr_27_Screens.pdf`: the 27 assigned screens and bottom navigation. Its mockups are illustrative only.

## 3. Backend API contract
Base URL defaults (D-009/D-010): Android emulator `http://10.0.2.2:8000`, Windows `http://127.0.0.1:8000`. Override with `--dart-define=API_BASE_URL=...`. Web won't work until the backend adds CORS (G-04).

Auth header: `Authorization: Bearer <access_token>`. Errors come back as `{"detail": "msg"}`, or for 422 as `{"detail": [{"loc": [...], "msg": "...", "type": "..."}]}`.

### Auth
| Method | Path | Body | Response | Errors |
|---|---|---|---|---|
| POST | `/auth/register` | `{full_name(2-150), email, password(8-128), role: "patient"\|"caregiver"}` | 201 `User` | 409 email exists, 422 |
| POST | `/auth/login` | `{email, password}` | `{access_token, token_type:"bearer"}` | 401 |
| GET | `/auth/me` | none | `User` | 401 |

`User = {id, full_name, email, role, is_active, created_at}`. Roles: `patient, doctor, caregiver, admin`. The token expires after 30 min and there is no refresh (G-07): on 401, clear the session and send the user to login.

### Medicines (auth required)
| Method | Path | Notes |
|---|---|---|
| GET | `/medicines/search?name=` | name 2-150 chars → `{medicine_name, found, rxcui: [String], source}`. 502 = RxNorm down |
| GET | `/medicines/details/{rxcui}` | → `{rxcui, medicine_name, synonym, term_type, language, suppression_status, source}`. 404/502 |
| GET | `/medicines/saved` | → `[{id, rxcui?, medicine_name, generic_name?, source, is_active}]` |
| POST | `/medicines/save` | **admin only**, `{rxcui}` |

### Prescriptions (auth required)
| Method | Path | Notes |
|---|---|---|
| POST | `/prescriptions/create` | **patient only**. Body below. 201 `Prescription` |
| GET | `/prescriptions/{id}` | `Prescription` (owner or approved caregiver) |
| GET | `/prescriptions/patient/{patient_id}` | `[Prescription]`, newest first |

Create body: `{patient_id, doctor_id: null (must be null), prescription_date?: "YYYY-MM-DD", image_url?, extracted_text?, items: [1..50 × {medicine_id?, extracted_medicine_name(1-255), dosage?, frequency?, duration?, instructions?, ocr_confidence?: 0..1}]}`.

`Prescription = {id, patient_id, doctor_id?, prescription_date?, image_url?, extracted_text?, status, created_at, items: [Item]}`. `Item` = the create fields plus `{id, prescription_id, verification_status}`.

Statuses: prescription `pending_review | verified | …`, item `pending_review | verified | …`. Show unknown values gracefully.

### Verification
`GET /verification/eligibility/{prescription_item_id}` → `{prescription_id, prescription_item_id, eligible: bool, reasons: [String]}`. Use it to explain why a schedule can't be created yet.

### Schedules (currently no auth on the backend, G-03; still send the token)
| Method | Path | Notes |
|---|---|---|
| POST | `/schedules/create` | `{prescription_item_id, scheduled_time:"HH:MM:SS", timezone="Asia/Karachi", start_date, end_date?, instructions?(≤500)}`. 403 not verified, 409 duplicate |
| GET | `/schedules/{id}` / `/schedules/item/{item_id}` / `/schedules/patient/{patient_id}` | `Schedule` / lists |

`Schedule` = create fields plus `{id, is_active, created_at, updated_at}`. New schedules are `is_active=false`, and the app has no API to activate them (G-02).

### Reminders (auth required)
| Method | Path | Notes |
|---|---|---|
| POST | `/reminders/create` | **patient only**. `{schedule_id, scheduled_at: ISO-8601 with offset}`. Must be future, within dates, exact schedule time. 400/403/404/409 |
| GET | `/reminders/{id}` / `/reminders/schedule/{id}` / `/reminders/patient/{patient_id}` | `Reminder` / lists sorted by time |

`Reminder = {id, schedule_id, scheduled_at, status, sent_at?, responded_at?, created_at}`. Status: `pending, sent, taken, missed, skipped, cancelled`. There is no endpoint to change it yet (G-02).

### Health
`GET /health` → `{status:"healthy"}`. `GET /db-health` → 200 or 503.

## 4. Open blockers for the frontend
- **G-01 `patient_id`**: no endpoint maps the logged-in user to their `patient_id`. Every patient-scoped list needs it. Until the backend adds one (e.g. `patient_id` in `/auth/me` or `GET /patients/me`), keep the lookup behind one repository method (`ProfileRepository.currentPatientId()`) so only that method changes later. Don't guess IDs. D-014.
- **G-02**: the verify / activate / mark-taken actions don't exist. Show these states read-only with clear "awaiting review" messaging.
- **G-04/G-05**: no web target, no scan feature.

## 5. Design direction (D-039 to D-044, redesign brief)
See [doc/MediGuard_AI_UI_Redesign_Brief (1).md](doc/MediGuard_AI_UI_Redesign_Brief%20(1).md) and [ui_plan.md](ui_plan.md):
- Teal `#174C55` on calm neutrals (`#F5F8F8` background, white cards), with semantic status colours always paired with icon and label (D-039; purple retired).
- Inter: screen title 24, medicine name 17, body 16/14; 56 px controls.
- Four patient tabs (Home · Schedule · Scan · Profile); Home leads with one next-dose card.
- Material rounded icons.
- Responsive phone, tablet and web.
- Light and dark.
