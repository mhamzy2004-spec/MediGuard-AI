# Frontend Progress

> Task-level status for `Mehr_Flutter_App/`. Project-level summary: [../progress.md](../progress.md). ID mapping: [../tracker.md](../tracker.md). Screen plan: [ui_plan.md](ui_plan.md).
> Legend: `[x]` done · `[~]` in progress · `[ ]` todo · `[!]` blocked (see gap/decision ID). `S#` = screen number from the PDF.

## Current state
- **Branch:** `feature/mehr-frontend` → merges into `feature/hamza-backend` (D-016).
- **Phase:** Batches A and B are done. The **UI redesign** from [doc/MediGuard_AI_UI_Redesign_Brief (1).md](doc/MediGuard_AI_UI_Redesign_Brief%20(1).md) is under way: **R1 is done and waiting for the user's review**. R2 to R4 follow, one reviewed batch at a time (D-044). Batch C comes after the redesign.
- **Code:**
  - Teal design system and four patient tabs.
  - Login/signup (live API, or demo on web), session and login redirect.
  - Redesigned Home. Schedule, notifications, scan and review, dose reminder and confirmation, and a minimal profile still have their old layouts in the new theme.
  - Caregiver tabs are placeholders.
  - Dev-only component gallery at `/#/dev/components`.
- **Toolchain:** Flutter 3.50.1 / Dart 3.14.0.
- **Waiting on the user:** image assets from [ui_plan.md §7](ui_plan.md#7-image-assets-needed-from-you-d-025). A placeholder (with the same alt text) shows until they arrive.
- **Last test run:** 2026-12-03 (after R1): `flutter analyze` clean, `flutter test` 76/76 passing (including 200% text). Web checked at 393 (light and dark) and 1280.

## P0 · Analysis, docs and plan ✅
- [x] P0-1 Analyze the repo (backend, AI, frontend, dataset)
- [x] P0-2 Create the docs system
- [x] P0-3 Branch `feature/mehr-frontend`, `CLAUDE.md`, toolchain check
- [x] P0-4 Read the team docs in `doc/` (spec, agent context, 27-screen PDF); write the UI plan and design system

## Batch A · Foundation ✅
- [x] A-1 `flutter upgrade` to 3.50.1 → `pub get` → analyze baseline (D-015)
- [x] A-2 Dependencies: riverpod, go_router, dio, secure_storage, intl, mocktail. `camera`/`image_picker` are added with the scan screen in B-5 (D-026)
- [x] A-3 Folder structure + bootstrap `main.dart` / `app/app.dart` (D-003)
- [x] A-4 Atkinson Hyperlegible Next bundled (400/600/700, OFL, `tnum` verified); tokens; light/dark theme (D-019)
- [x] A-5 `AppIcons`, `AppImage` + `AppAssets` registry with alt text (D-024 D-025)
- [x] A-6 Shared components: `AppButton`, `AppTextField`, `PasswordField`, `StatusChip`, `AppCard`, `SectionHeader`, `NoticeBanner`, `DemoBanner`, `LoadingView`/`EmptyView`/`ErrorView`
- [x] A-7 `DoseStrip` / `DosePocket` signature component (ui_plan §3)
- [x] A-8 `ResponsiveShell` (bar / rail / extended rail) + `PageScaffold` (D-022)
- [x] A-9 Router with patient and caregiver shells, placeholder tabs (`PendingScreen`). Auth redirect moves to B-1 with the login screen (D-005 D-021)
- [x] A-10 `Env`, `ApiClient`, `ApiException`, `TokenStorage` (D-006 D-007 D-009)
- [x] A-11 `demoModeProvider` + `DemoBanner`. Per-feature demo repositories come with each feature (D-023)
- [x] A-12 Android: INTERNET permission, dev-only cleartext for 10.0.2.2/127.0.0.1/localhost, app label. Web: title, description, theme colour, any orientation. Camera permission moves to B-5
- [x] A-13 9 test files, 38 tests; analyze + test green

## Batch B · Spec milestone ✅
- [x] B-1 S4 Login: live API (`/auth/login` + `/auth/me`), demo on web; inline errors; desktop brand panel
- [x] B-2 S5 Signup: patient/caregiver choice, matching-password check, register then log in
- [x] B-3 S7 Patient dashboard: greeting, bell with unread badge, dose strip, next dose, later today, 7-day adherence, scan entry. Demo doses (G-01)
- [x] B-4 S8 Notifications: categories, unread state, mark one or all read, opens the dose. Demo (no backend)
- [x] B-5 S9 Scan/upload prescription: frame, tips, camera or gallery, preview with Retake/Continue, permission errors (D-030)
- [x] B-6 S10 Review: every field editable, uncertain/missing values flagged, add/remove medicine, explicit "I've checked" before Confirm. Demo reading (G-05); save is demo (G-01)
- [x] B-7 S19 Medication calendar: week day picker, Morning/Afternoon/Evening/Night groups, course dates. Demo (G-01)
- [x] B-8 S20 Medication reminder: prescribed details only; Mark as taken / Remind me later / Skip dose (with confirmation); Undo
- [x] B-9 S21 Confirmation: "Marked as taken / Dose skipped / Reminder snoozed", Undo, Back to today. Responses kept on device (G-02)
- [x] B-10 Tests (75 total) + browser check at 390/820/1280, dark, and 200% text
- [x] B-extra S6 Profile (minimal, from Batch C) so users can log out (D-031)

## Redesign (brief, D-039 to D-044)
- [x] R1 Theme, tab bar, `AppScaffold`/`AppHeader`, shared components, Home
- [ ] R2 Schedule, dose reminder and confirmation, dose history (from Schedule)
- [ ] R3 Scan (guidance, camera-unavailable state), review (thumbnail, Needs review, pinned Confirm)
- [ ] R4 Login, signup, notifications (filter, Today/Earlier), profile; ui_plan.md §2–4 rewrite

## Batch C · Entry, profile, prescriptions
- [ ] C-1 S1 Splash · C-2 S2 Onboarding · C-3 S3 Role selection
- [~] C-4 S6 Profile: minimal version done in B (D-031); editing waits for G-06
- [ ] C-5 S11 Prescription history (API\*) · C-6 S12 Prescription details (API)
- [ ] C-7 Tests

## Batch D · Medicines and adherence
- [!] D-1 S13 Scan medicine · D-2 S14 Scan result (demo, G-05)
- [ ] D-3 S15 Medicine details (API + demo image) · D-4 S16 Medicine search (API RxNorm)
- [ ] D-5 S17 My medications (API\*) · D-6 S18 Add/edit schedule (API create + eligibility)
- [!] D-7 S22 Adherence history (demo, G-02)
- [ ] D-8 Tests

## Batch E · Caregiver (all demo, G-06)
- [ ] E-1 S23 Caregiver dashboard · E-2 S24 Link patient · E-3 S25 Patient details + Patients list
- [ ] E-4 S26 Patient medication status · E-5 S27 Caregiver alerts
- [ ] E-6 Tests

## Later (blocked on backend)
- [!] Replace demo sources with the API as the gaps close: G-01 patient_id, G-02 status updates, G-05 AI endpoint, G-06 caregiver APIs, G-04 CORS for web
- [!] Local notifications for reminders (after G-02)

## Log
| Date | Task | Summary | Files | Tests |
|---|---|---|---|---|
| 2026-12-03 | P0-1, P0-2 | Analyzed the full repo; created the docs system | root `agent.md`, `context.md`, `progress.md`, `decision.md`, `tracker.md`; `Mehr_Flutter_App/context.md`, `progress.md`, `instruction.md` | n/a (docs only) |
| 2026-12-03 | P0-3 | Branch `feature/mehr-frontend` created; `CLAUDE.md` (`@agent.md`) added; `pub get --dry-run` on Flutter 3.38.6 fails, so the upgrade is mandatory | `CLAUDE.md`, docs | `flutter pub get --dry-run` ✗ (SDK ^3.14 required) |
| 2026-12-03 | P0-4 | Read the `doc/` specs and the 27-screen PDF; resolved conflicts with the user (27 screens with spec-8 first, PDF 5-tab nav, purple, upgrade approved); wrote the UI plan; decisions D-019 to D-026 | `ui_plan.md`, docs | n/a (docs only) |
| 2026-12-03 | A-1 … A-13 | Batch A foundation. Flutter upgraded to 3.50.1 (leftover files in the SDK checkout were stashed first, not deleted). Design system, components, dose strip, responsive shell, router, API client, token storage, Android/web config. Fixed: button width cap on stretched columns, a Flexible-outside-Row crash in `AppButton`, page title alignment. A full-suite test hang was caused by orphaned `flutter test` processes, not the code | `pubspec.yaml`, `assets/fonts/`, `lib/app/**`, `lib/core/**`, `test/**`, `android/.../AndroidManifest.xml`, `res/xml/network_security_config.xml`, `web/index.html`, `web/manifest.json` | analyze ✓ · test 38/38 ✓ · web screenshots 390/820/1280 light+dark ✓ |
| 2026-12-03 | B-1 … B-10 | Batch B: 9 screens plus minimal profile, session and login redirect, demo data for doses, notifications and OCR. Found and fixed: double-announced buttons, custom rows a screen reader couldn't activate, row overflows at 200% text, a cramped review screen on phones (actions moved inline), and no way out of directly opened screens (Close button) | `lib/features/{auth,dashboard,notifications,prescription,profile,reminders,schedule}/**`, `lib/app/routing/**`, `lib/core/**`, `test/**` | analyze ✓ · test 75/75 ✓ · browser 390/820/1280 light+dark ✓ |
| 2026-12-03 | B-redesign | User review rejected the B design (oversized type, scrolling, inconsistent nav). Redesigned: Inter + compact scale (D-035), same app bar and tab bar on every screen with detail routes inside tabs (D-036), demo tag instead of banners (D-037), task-first Home with Mark as taken, compact list rows, pinned scan actions, paired review fields (D-038) | `lib/app/{routing,shell,theme}/**`, `lib/core/widgets/**`, `lib/features/**`, `assets/fonts/` | analyze ✓ · test 78/78 ✓ · browser 390/1280 light+dark ✓ |
| 2026-12-03 | R1 | Redesign batch R1 from the brief: teal palette (D-039), four patient tabs (D-040), brief type scale and 56 px controls, pinned `AppScaffold`/`AppHeader` (D-041), "Sample data" label (D-042), and Home rebuilt as one next-dose card, quiet progress, a coming-up preview and Add prescription (D-043). Removed the dose strip, Today card, quick actions and the History placeholder tab. Renamed `PageScaffold`→`AppScaffold`, `EmptyView`→`EmptyState`, `DoseTile`→`MedicineListTile`, `NextDoseHero`→`NextDoseCard`. Fixed: Home claimed "done for today" while a dose was missed, and a second due dose was hidden | `lib/app/{theme,routing,shell,dev}/**`, `lib/core/widgets/**`, `lib/features/dashboard/**`, `lib/features/schedule/presentation/**`, `test/**` | analyze ✓ · test 76/76 ✓ · browser 393 light+dark, 1280 ✓ |
