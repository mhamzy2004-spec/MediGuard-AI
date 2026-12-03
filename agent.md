# agent.md: Start Here

> Entry point for any AI agent or new developer. Read this first, then follow the reading order.

## What we are doing
We are building the **Flutter frontend** (`Mehr_Flutter_App/`) for **MediGuard AI**, a prescription and medication-adherence assistant. The goal is a modern, professional, accessible Flutter UI connected to the team's existing **FastAPI backend** (`Hamza_Backend/`). An AI medicine-recognition module (`Laiba_AI_Models/`) exists but has no API yet.

**Hard rule:** only change `Mehr_Flutter_App/` and the root docs. The backend and AI folders are read-only for us (D-001).

## Reading order
1. [agent.md](agent.md): this file (goal, status, next step, rules summary)
2. [Mehr_Flutter_App/instruction.md](Mehr_Flutter_App/instruction.md): **binding rules** for coding, design, testing and doc updates
3. [Mehr_Flutter_App/ui_plan.md](Mehr_Flutter_App/ui_plan.md): **design system, 27-screen inventory, navigation, responsiveness, image assets**
4. [Mehr_Flutter_App/context.md](Mehr_Flutter_App/context.md): frontend facts, architecture, **full API contract**
5. [Mehr_Flutter_App/progress.md](Mehr_Flutter_App/progress.md): batch task checklist and log
6. Team reference docs (read-only inputs): [doc/UI_DESIGN_SPEC.md](Mehr_Flutter_App/doc/UI_DESIGN_SPEC.md), [doc/AGENT_PROJECT_CONTEXT.md](Mehr_Flutter_App/doc/AGENT_PROJECT_CONTEXT.md), [doc/MediGuard_Mehr_27_Screens.pdf](Mehr_Flutter_App/doc/MediGuard_Mehr_27_Screens.pdf)
7. As needed: [context.md](context.md) (whole project, backend and AI internals, gaps), [decision.md](decision.md) (why), [tracker.md](tracker.md) (ID cross-references), [progress.md](progress.md) (milestones, requests to other teams)

## Where we are (2026-12-03)
- ✅ **P0, Batch A and Batch B are done:** docs, the foundation, and the spec-8 screens (login/signup on the live API, demo data elsewhere).
- 🔄 **UI redesign** from [doc/MediGuard_AI_UI_Redesign_Brief (1).md](Mehr_Flutter_App/doc/MediGuard_AI_UI_Redesign_Brief%20(1).md), which the user approved (D-039 to D-044).
  - **R1 is done and waiting for the user's review:** teal palette, four patient tabs (Home · Schedule · Scan · Profile), pinned `AppScaffold`/`AppHeader`, "Sample data" label, and a new Home. 76 tests pass.
  - R2 to R4 follow, one reviewed batch at a time.
- **Branch:** `feature/mehr-frontend` (from `feature/hamza-backend`), merged into `feature/hamza-backend` and pushed on 2026-12-03 (D-016). Keep working on `feature/mehr-frontend` and merge again after each reviewed batch.
- Start each batch only on the user's go-ahead (D-017).
- Import `package:material_ui/material_ui.dart`, never `flutter/material.dart` (D-027).
- The backend core API works: auth/JWT, prescriptions, verification, schedules, reminders, RxNorm medicine lookup.
- **Pending:** 5 image assets from the user (ui_plan §7; placeholders show until then), and the `patient_id` gap (G-01).

## What's next
First the remaining redesign batches, after the user reviews R1:
1. **R2:** Schedule, dose reminder, dose history.
2. **R3:** Scan and review.
3. **R4:** auth, notifications, profile.

Then **Batch C** (splash, onboarding, role selection; prescription history under Profile), **D** (medicines; "My meds" inside Schedule) and **E** (caregiver).

## How we build it (summary; details in instruction.md)
- **Architecture:** feature-first (`app/`, `core/`, `features/<f>/{data,presentation}`). Riverpod for state, go_router for navigation, one dio `ApiClient`, secure token storage, hand-written immutable models.
- **Clean code:** small files (≤200 lines, hard 300), one public class per file, reusable widget classes, theme tokens only, no dead or speculative code, `flutter analyze` clean.
- **Design:** follow [the redesign brief](Mehr_Flutter_App/doc/MediGuard_AI_UI_Redesign_Brief%20(1).md) and D-039 to D-044. They win over the older parts of [ui_plan.md](Mehr_Flutter_App/ui_plan.md).
  - **Colour:** teal tokens only (`colorScheme` and `context.tokens`), white cards with hairlines and no shadows. Status colour only in chips, always with a label and an icon.
  - **Type and sizes:** Inter at screen title 24, section title 18, medicine name 17, body 16/14. 56 px buttons and fields, page padding 20.
  - **Assets:** Material rounded icons only (no SVG). Images only via `AppImage`, with mandatory alt text.
  - **Every screen:** an `AppScaffold` with a title. Patient tabs show `TopBarActions` (the bell). Detail screens open with `context.pushInTab`, so the tab bar stays (D-036). Mark sample data with `demoReason`, which shows the quiet "Sample data" label (D-042).
  - **Layout:** one obvious primary action per screen (one filled button). Lists use `DoseList`/`MedicineListTile` rows with dividers. No duplicated blocks.
  - **Responsive and states:** 360 / 768 / 1280, light and dark, 200% text. Every screen handles loading, empty and error.
  - **Honesty:** never present AI/OCR/RxNorm output as verified. Say "Saved on this device" for local-only actions.
  - **Accessibility (D-033):** no double button semantics; pass `onTap` through custom `Semantics`; use `Wrap`/`Flexible` instead of `Row`+`Spacer`; add each new screen to `test/app/text_scale_test.dart`.
- **Testing:** `flutter_test` + `mocktail`, `test/` mirrors `lib/`. Run `flutter analyze` + `flutter test` after large changes and at the end of each phase.
- **Docs after every task:** update frontend `progress.md` (+ root `progress.md` on milestones), add `D-xxx` to `decision.md` for new choices, update `tracker.md`, update `context.md` with new facts.
- **Git:** work on `feature/mehr-frontend`. Don't commit, push, merge or switch branches unless the user asks.

## Quick commands
```bash
# Backend (read-only for us; just run it): see context.md §6
cd Hamza_Backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Frontend
cd Mehr_Flutter_App
flutter pub get
flutter analyze
flutter test
flutter run -d windows                                   # API at http://127.0.0.1:8000
flutter run -d emulator-5554 --dart-define=API_BASE_URL=http://10.0.2.2:8000
```
