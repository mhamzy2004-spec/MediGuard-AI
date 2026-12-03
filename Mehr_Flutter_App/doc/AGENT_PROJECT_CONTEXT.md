# MediGuard AI --- Agent Project Context

> **Purpose:** Give Claude Code or another coding agent a reliable
> understanding of the FYP before it edits code. **Status:** Context
> document. It describes the intended system and the repository snapshot
> previously inspected; verify current files before relying on
> implementation-status claims.

## 1. Project goal

MediGuard AI is an intelligent prescription and medication-adherence
assistant. It helps a patient move from a doctor's prescription to a
reviewed medication plan, scheduled reminders, and dose-adherence
tracking.

The app is a healthcare support tool, not a replacement for a doctor or
pharmacist. It must not independently prescribe, change a prescribed
dose, or treat AI/OCR or pill-image output as definitive medical advice.

## 2. High-level workflow

1.  A patient signs in or creates an account.
2.  The patient captures or uploads a prescription.
3.  OCR/AI extracts medication details.
4.  The patient reviews and corrects every extracted field.
5.  The reviewed prescription is saved.
6.  The app displays the medication schedule.
7.  The app reminds the patient when a dose is due.
8.  The patient confirms, skips, or postpones the dose.
9.  The app displays relevant notifications and adherence information.

**Safety rule:** Never schedule medication from unreviewed OCR results.
Require explicit patient confirmation first.

## 3. System architecture

``` text
Flutter mobile app (Mehr)
       |
       | HTTP + JSON; JWT after login
       v
FastAPI backend (Hamza)
       |--------------------> PostgreSQL
       |--------------------> RxNorm public API
       |--------------------> OCR/AI module (Laiba; integration pending)
```

The Flutter app is responsible for presentation, user input, navigation,
API calls, secure token storage, and local notification presentation.
The backend owns authentication, persistence, role/ownership checks, and
API business logic. The AI/OCR module is a separate teammate-owned
component.

## 4. Repository ownership

-   `Hamza_Backend/` --- backend owned by Hamza. Do not edit unless
    explicitly asked and coordinated.
-   `Laiba_AI_Models/` --- AI/OCR models owned by Laiba. Do not edit
    unless explicitly asked and coordinated.
-   `Mehr_Flutter_App/` --- Flutter mobile application owned by Mehr.
    **Your default implementation scope is this folder only.**
-   `Shared_Docs/` --- shared project documentation.

Before making changes, inspect the current repository and branch. Do not
assume that an earlier inspection still reflects the latest commit.

## 5. Flutter app responsibilities

Implement the following progressively:

-   App theme, reusable widgets, and navigation.
-   Login and signup UI.
-   Dashboard with today's medication overview.
-   Prescription capture/upload UI.
-   OCR result review and correction UI.
-   Medication schedule UI.
-   Dose reminder/confirmation UI.
-   Notification inbox UI.
-   API client and authentication token handling when integration is
    ready.
-   Local notifications when the reminder flow is implemented.

The initial design milestone contains eight screens, described in
`UI_DESIGN_SPEC.md`.

## 6. Backend integration notes (verify against current Swagger `/docs`)

The previously inspected backend exposed or planned these route groups:

-   `/auth`
-   `/medicines`
-   `/prescriptions`
-   `/schedules`
-   `/reminders`
-   `/verification`

Previously noted endpoints included:

-   `POST /auth/register`
-   `POST /auth/login`
-   `GET /auth/me`
-   `GET /medicines/search?name=...`
-   `GET /medicines/details/{rxcui}`
-   `POST /prescriptions/create`
-   `GET /prescriptions/patient/{patient_id}`
-   `GET /prescriptions/{prescription_id}`
-   `POST /schedules/create`
-   `GET /schedules/patient/{patient_id}`
-   `POST /reminders/create`
-   `GET /reminders/patient/{patient_id}`

These endpoint paths and request/response schemas are **not guaranteed
to be current**. Inspect the backend's OpenAPI/Swagger docs and code
before writing integration code. Do not invent API fields.

### Known integration questions to coordinate with backend owner

-   How does the logged-in patient obtain their `patient_id`?
-   Is there an endpoint to update a reminder as taken, skipped, or
    missed?
-   Is there a user-owned schedule list endpoint?
-   Are schedule/reminder routes protected by authentication and
    ownership checks?
-   What is the OCR endpoint and its upload format?
-   What is the caregiver linking and notification workflow?

Do not silently work around missing or insecure backend functionality.
Report the gap and request the backend owner to resolve it.

## 7. Authentication and networking

-   Login returns a JWT access token according to the earlier backend
    inspection.
-   Store tokens in secure storage, not plain preferences.
-   Send `Authorization: Bearer <token>` on protected API calls.
-   Handle `401` by clearing invalid session data and returning to
    login.
-   Handle `403` with a clear permission message.
-   For Android Emulator, the host machine's localhost is commonly
    reached at `http://10.0.2.2:8000`.
-   For a physical phone, use the computer's LAN IP and run the backend
    bound to `0.0.0.0`.
-   Development HTTP may require Android cleartext configuration. Keep
    this development-only and do not weaken production transport
    security.
-   Verify API availability in Swagger before implementing calls.

## 8. Recommended Flutter organization

Use a simple feature-oriented structure. Adapt to existing files rather
than duplicating or deleting working code.

``` text
lib/
  main.dart
  app/
    app.dart
    theme/
      app_colors.dart
      app_theme.dart
    routing/
      app_router.dart
  core/
    constants/
    network/
      api_client.dart
    storage/
      token_storage.dart
    widgets/
  features/
    auth/
      screens/
      widgets/
      services/
    dashboard/
      screens/
      widgets/
    prescription/
      screens/
      widgets/
      services/
    schedule/
      screens/
      widgets/
    reminders/
      screens/
      widgets/
    notifications/
      screens/
      widgets/
```

Do not create every file in one huge operation. Start with the theme and
auth screens, run the app, and build incrementally.

## 9. Agent workflow and boundaries

Before coding:

1.  Inspect the current branch, working tree, and Flutter files.
2.  Read this document and `UI_DESIGN_SPEC.md`.
3.  Summarize what already exists and what is missing.
4.  Propose a small implementation plan.
5.  Wait for approval before broad edits.

During implementation:

-   Work only in `Mehr_Flutter_App/` unless explicitly authorized.
-   Preserve teammate changes and existing Git history.
-   Do not overwrite or reset files without approval.
-   Do not add dependencies without explaining why and checking
    compatibility.
-   Do not modify generated platform folders unless required.
-   Make small, reviewable changes.
-   Run `flutter pub get`, `flutter analyze`, and run on the available
    Android emulator when appropriate.
-   Report exact files changed, commands run, and any errors.

## 10. Healthcare UX and safety requirements

-   Use clear, plain language and accessible text sizes.
-   Make primary actions large and easy to tap.
-   Show loading, empty, error, and success states.
-   Clearly distinguish Upcoming, Due, Taken, Skipped, and Missed
    states.
-   OCR data must be editable and confirmed by the patient.
-   If confidence is low or information is missing, ask the user to
    review; do not guess.
-   A pill image feature is an aid only. Do not claim it definitively
    identifies a medication.
-   Never recommend changing dose, frequency, or duration.
-   Do not expose prescription or patient information in logs,
    screenshots, or debug messages unnecessarily.

## 11. Current implementation caveat

The previously inspected Flutter folder appeared to be a starter
template with `lib/main.dart` as its main source and no completed
MediGuard UI. However, this may have changed. Always inspect the actual
current branch and working tree before deciding what to replace.
