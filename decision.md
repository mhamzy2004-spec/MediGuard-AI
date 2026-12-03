# Decision Log

> Important project decisions, newest at the bottom. Format: ID · date · status · decision · why · consequences.
> Status values: **Accepted** (in force), **Proposed** (default plan, confirm or override before or while implementing), **Open** (needs an answer), **Superseded** (replaced; link the replacement).
> Cross-references: [tracker.md](tracker.md).

---

### D-001 · 2026-12-03 · Accepted · Frontend-only scope
**Decision:** Our work is limited to `Mehr_Flutter_App/` and the root docs. `Hamza_Backend/` and `Laiba_AI_Models/` are read-only for us.
**Why:** The user's instruction. Those folders belong to other team members.
**Consequences:** Backend/AI shortcomings get logged as gaps (`G-xx`) and requested from the owners, never patched by us.

### D-002 · 2026-12-03 · Accepted · Documentation system
**Decision:** Root: `agent.md` (entry point), `context.md`, `progress.md`, `decision.md`, `tracker.md`. Frontend: `context.md`, `progress.md`, `instruction.md`.
**Why:** Any agent or session can pick up where the last one stopped, without re-analysing the repo.
**Consequences:** Every task ends by updating progress, the tracker, and decisions where relevant (see `Mehr_Flutter_App/instruction.md` §6).

### D-003 · 2026-12-03 · Accepted · Feature-first layered architecture
**Decision:** `lib/app/{theme,routing}` (matches the team's `doc/AGENT_PROJECT_CONTEXT.md` §8), `lib/core/{config,network,storage,widgets,utils}`, `lib/features/<f>/{data,presentation/{providers,screens,widgets}}`.
**Why:** Keeps files small and features independent. Matches the component-based approach the user asked for.
**Consequences:** No separate domain layer. Repositories are abstract interfaces with API and demo implementations (D-023).

### D-004 · 2026-12-03 · Proposed · State management: Riverpod
**Decision:** `flutter_riverpod` with `Notifier`/`AsyncNotifier`, no code generation.
**Why:** Testable (provider overrides), compile-safe, handles async states well, and needs no build_runner.
**Consequences:** Screens are `ConsumerWidget`s. Tests override repository providers with mocks.

### D-005 · 2026-12-03 · Proposed · Routing: go_router
**Decision:** `go_router` with a redirect driven by auth state (splash → login or home).
**Why:** Declarative, deep-link ready, clean auth guards.

### D-006 · 2026-12-03 · Proposed · Networking: one dio ApiClient
**Decision:** A single `ApiClient` wrapping `dio`. Interceptors attach the Bearer token and handle 401. All errors map to one `ApiException` (parses FastAPI `detail` string or 422 list).
**Why:** One place for base URL, timeouts, auth and error mapping.

### D-007 · 2026-12-03 · Proposed · Session handling
**Decision:** Store the access token in `flutter_secure_storage`. On app start, restore it and call `/auth/me`. On any 401, clear the session and redirect to login.
**Why:** The backend has no refresh token and a 30-min expiry (G-07).

### D-008 · 2026-12-03 · Proposed · Hand-written models
**Decision:** Immutable model classes with manual `fromJson`/`toJson`, no freezed/json_serializable.
**Why:** Fewer than 10 small models. Avoids codegen overhead and generated-file noise.
**Consequences:** Revisit if the model count or complexity grows substantially.

### D-009 · 2026-12-03 · Proposed · API base URL via --dart-define
**Decision:** `API_BASE_URL` from `--dart-define`. Defaults: Android `http://10.0.2.2:8000`, others `http://127.0.0.1:8000`.
**Consequences:** Android dev needs cleartext HTTP allowed for local hosts, and the INTERNET permission in the main manifest for release builds.

### D-010 · 2026-12-03 · Accepted (revised) · Targets: mobile, tablet and web
**Decision:** The UI must work on phone, tablet and web/desktop (user instruction, 2026-12-03). Live API testing happens on the Android emulator and Windows. Web runs in demo mode until the backend adds CORS (G-04).
**Why:** The backend has no CORS middleware, so browser API calls fail.

### D-011 · 2026-12-03 · Superseded by D-019 · Design system
**Decision:** Material 3 via the existing `material_ui` import, with custom tokens (deep teal primary, warm neutrals, semantic status colors), light and dark themes, and accessibility-first sizing. A small shared component set lives in `core/widgets`.
**Why:** A professional, calm healthcare look for elderly patients and caregivers.

### D-012 · 2026-12-03 · Proposed · Testing strategy
**Decision:** `flutter_test` + `mocktail`. Unit tests for models, repositories and notifiers; widget tests for screens and components. `flutter analyze` + `flutter test` must pass after large changes and at the end of each phase.

### D-013 · 2026-12-03 · Accepted · Code size and cleanliness rules
**Decision:** Files ≤200 lines (hard 300), one public class per file, no `_buildX` helper methods for reusable UI, no dead or speculative code, no hardcoded style values.
**Why:** The user asked for a clean, component-based, non-overflowing codebase.

### D-014 · 2026-12-03 · Open · Resolving the current user's patient_id
**Question:** `/auth/me` doesn't return `patient_id` (G-01), but patient-scoped endpoints need it.
**Interim:** Hide it behind `ProfileRepository.currentPatientId()`. Ask the backend owner to add `patient_id` (and `caregiver_id`) to `/auth/me` or add `GET /patients/me`.
**Needs:** Backend owner response.

### D-015 · 2026-12-03 · Accepted · Flutter upgrade is mandatory
**Decision:** Upgrade Flutter (`flutter upgrade`) before any frontend code is written. Keep the scaffold as committed: no lowering of the SDK constraint, no import swap.
**Why:** Verified: `flutter pub get --dry-run` on Flutter 3.38.6 / Dart 3.12 fails with "requires SDK version ^3.14.0, version solving failed" (pub suggests Flutter 3.50.1). Without the upgrade, the app can't resolve packages, build, analyze or test. The teammate who created the scaffold used the newer Flutter, so downgrading would diverge from them.
**Consequences:** On 2026-12-03 the user approved Claude running `flutter upgrade` as the first step of the build. After it, run `flutter --version` and `flutter pub get` in `Mehr_Flutter_App/` and record the result in progress.

### D-016 · 2026-12-03 · Accepted · Working branch
**Decision:** All frontend work goes on `feature/mehr-frontend` (branched from `feature/hamza-backend` @ `243ceea`). When ready, it is merged into `feature/hamza-backend`.
**Why:** The user's instruction. Isolates frontend changes from backend work.
**Consequences:** Before a merge, sync with the latest `feature/hamza-backend`. Commits and merges happen only when the user asks.

### D-017 · 2026-12-03 · Accepted · No code until the user gives the go-ahead
**Decision:** No application code (Dart, config or manifest changes) is written until the user explicitly starts P1. Docs-only work is allowed.
**Why:** The user's instruction.

### D-018 · 2026-12-03 · Accepted · CLAUDE.md imports agent.md
**Decision:** The root `CLAUDE.md` contains only `@agent.md`, so Claude Code loads the agent brief automatically every session.
**Consequences:** Keep all agent guidance in `agent.md` and the files it links to. Don't duplicate it in `CLAUDE.md`.

### D-019 · 2026-12-03 · Superseded in part by D-039, D-041, D-043 · Visual design system (supersedes D-011)
**Decision:**
- Purple primary `#5232B8` (dark `#C7B6FF`), used only for actions and selection, on cool neutrals (`#F6F5FA` / `#FFFFFF`).
- Semantic status colours, each paired with an icon and a label.
- One typeface: **Atkinson Hyperlegible Next** (bundled, OFL).
- A radius hierarchy (pill / 14 / 20 / 28), flat tonal surfaces with hairline borders, no gradients or shadows.
- Signature element: the **dose strip** (blister-pack pockets).
- Full tokens and contrast figures are in `Mehr_Flutter_App/ui_plan.md` §2–3.

**Why:** `doc/UI_DESIGN_SPEC.md` mandates purple (the user confirmed it over the teal mockups). The font was designed for low-vision readers, which suits older patients. The dose strip comes from the medicine itself, not a generic dashboard kit.

### D-020 · 2026-12-03 · Accepted · Scope: 27 screens, spec-8 first
**Decision:** Build all 27 PDF screens in batches:
- A: foundation.
- B: the 8 UI_DESIGN_SPEC screens.
- C: auth extras, profile, prescription history and details.
- D: recognition, meds and adherence.
- E: caregiver.

**Why:** The user's choice (2026-12-03). The spec-8 screens are the agreed first milestone.

### D-021 · 2026-12-03 · Patient tabs superseded by D-040 · Navigation
**Decision:**
- Patient tabs: Home · Meds · Scan · History · Profile (from the PDF). The Scan tab is one camera screen with a Prescription / Medicine box switch. History switches between Adherence and Prescriptions. Notifications open from the Home bell.
- Caregiver tabs: Home · Patients · Alerts · Profile.

**Why:** The user's choice. It covers all 27 screens without adding a 28th hub screen, and tabs only navigate, never act.

### D-022 · 2026-12-03 · Accepted · Responsive breakpoints
**Decision:**
- Below 600: bottom navigation bar.
- 600–1023: navigation rail.
- 1024 and up: extended rail, content capped at 1200, list-detail panes.

Forms are capped at 640, auth at 440, buttons at 400 on wide screens. Every screen is checked at 360 / 768 / 1280, at 200% text scale, and in light and dark mode.
**Why:** The user requires web, tablet and mobile. This overrides the spec's "Android-first".

### D-023 · 2026-12-03 · Accepted · Demo data mode
**Decision:** Each feature repository is an abstract interface with an `Api…` and a `Demo…` implementation, selected per feature. Features without a backend (OCR, scan, mark-taken, notifications, caregiver), and web until CORS exists, use demo data. Every screen showing demo data displays a `DemoBanner`.
**Why:** The PDF allows mock data for pending features. The spec forbids presenting fake data as real, so it must always be labelled.

### D-024 · 2026-12-03 · Accepted · Icons
**Decision:** Use only Flutter's built-in Material **rounded** icons, through a semantic `AppIcons` registry. No SVGs, no mixed icon families. Icon-only buttons always have a tooltip or semantic label.
**Why:** The user's instruction (standard icons, no SVG) and the spec's single-icon-family rule.

### D-025 · 2026-12-03 · Accepted · Images and alt text
**Decision:** All images render through `AppImage`, whose `semanticLabel` (alt text) is required. Asset paths and alt text live together in one registry. The user supplies the assets listed in `ui_plan.md` §7. Demo medicine photos are copied (not moved) from the AI dataset.
**Why:** The user's instruction: alt text is mandatory.

### D-026 · 2026-12-03 · Superseded by D-030 · Camera and gallery
**Decision:** Use `camera` for the in-app framed preview and flash (Android, web). Use `image_picker` for gallery, and as the camera fallback on Windows. Ask for permissions only when the user taps.
**Why:** The spec requires an alignment frame and flash, which the system camera intent can't show.

### D-027 · 2026-12-03 · Accepted · Material import is `material_ui`
**Decision:** All widget code imports `package:material_ui/material_ui.dart`, never `package:flutter/material.dart`.
**Why:** In Flutter 3.50, `flutter/material.dart` is deprecated and has its own separate class copies. Mixing the two imports would give two incompatible `Theme`/`MaterialApp` types. `go_router` 18 also uses `material_ui`.

### D-028 · 2026-12-03 · Accepted · Plugins are added when their screen is built
**Decision:** `camera` and `image_picker` (D-026), plus the Android camera permission, are added in B-5 (Scan prescription), not in Batch A.
**Why:** No unused dependencies or permissions (instruction.md §3).

### D-029 · 2026-12-03 · Accepted · Dev-only component gallery
**Decision:** `/#/dev/components` shows every shared component, registered only when `kDebugMode`. It is used for screenshot review at each breakpoint and in light and dark mode.
**Why:** Gives one place to verify the design system visually without building a screen first.

### D-030 · 2026-12-03 · Accepted · System camera via image_picker (revises D-026)
**Decision:** The Scan screen uses `image_picker` for both camera and gallery. The `camera` package is not used. The app shows its own alignment frame and tips, then a preview with Retake and Continue. Flash is handled by the phone's camera app. "Take photo" is hidden where no camera source exists (Windows).
**Why:** One plugin that works on Android, web and Windows, with no camera lifecycle code and no Android CAMERA permission (the system camera owns it). Flash control comes free with the system camera.
**Consequences:** No live in-app preview. Revisit if in-app framing becomes a requirement.

### D-031 · 2026-12-03 · Accepted · Minimal Profile (S6) pulled into Batch B
**Decision:** The Profile tab shows the account (name, email, role) and Log out with a confirmation. Editing waits for backend profile endpoints (G-06).
**Why:** Without it, a signed-in user had no way to log out or switch accounts.

### D-032 · 2026-12-03 · Accepted · Meds tab opens the calendar until Batch D
**Decision:** `/meds` redirects to `/meds/calendar` (S19). Batch D puts My medications (S17) at `/meds` and removes the redirect.
**Why:** No broken or empty tab (doc/UI_DESIGN_SPEC.md §6).

### D-033 · 2026-12-03 · Accepted · Accessibility rules learned in Batch B
**Decision:**
- Never wrap a Material button in another button `Semantics` (screen readers announce it twice).
- A custom row that replaces its children's semantics must pass `onTap` to `Semantics`, or it can't be activated by a screen reader.
- Rows mixing text with chips or actions use `Wrap` or `Flexible`, never a bare `Row` with a `Spacer`.
- Every new screen gets a 200% text-scale overflow test (`test/app/text_scale_test.dart`).

**Why:** Each of these was found as a real bug in Batch B, by the browser accessibility tree or by the 200% tests.

### D-034 · 2026-12-03 · Accepted · Close button when a screen is opened directly
**Decision:** `PageScaffold(onClose:)` shows a Close button only when there is nothing to go back to. It is used on full-screen routes outside the tabs (dose reminder, notifications), where Close goes to Home.
**Why:** A reminder opened from a link (later, a system notification) otherwise has no way out.

### D-035 · 2026-12-03 · Sizes superseded by D-041 (Inter stays) · Inter and a compact mobile scale (revises D-019 typography and sizes)
**Decision:** Inter (OFL, bundled 400/500/600/700) replaces Atkinson Hyperlegible Next.
- **Type scale:** app bar title 20, card title 16, body 16/14, captions 12, buttons 15, big dose time 28.
- **Sizes:** 48 px buttons and fields, 16 px card padding and radius, 12 px control radius, 64 px tab bar, 16 px phone page padding.

**Why:** The user reviewed Batch B in the browser and rejected the oversized type (body 17, titles 22–32) and the tall components (56 px controls, 20 px padding), which forced constant scrolling. This is the standard mobile scale they expected.

### D-036 · 2026-12-03 · Accepted · Consistent navigation
**Decision:**
- Every screen uses the same `PageScaffold` app bar: title (and subtitle), the demo tag, and `TopBarActions` (bell with unread badge, avatar to Profile).
- Detail screens (notifications, dose, confirmation) are child routes of every patient tab, opened with `context.pushInTab`, so the bottom tab bar never disappears.
- The large in-body page titles are gone.

**Why:** The user found that navigation only appeared on Home, and that dose and notification screens hid the tab bar.

### D-037 · 2026-12-03 · Superseded by D-042 · Demo tag instead of demo banners (revises D-023 presentation)
**Decision:** Sample-data screens show a small "Demo" pill in the app bar that explains itself when tapped, instead of a large banner in the content. Login keeps a one-line demo note.
**Why:** The banners took a third of every screen. The data is still always labelled.

### D-038 · 2026-12-03 · Superseded by D-043 · Home is task-first and fits one phone screen
**Decision:** Home is laid out top to bottom as:
1. Next dose, with **Mark as taken** right there (snackbar with Undo) and a Details button.
2. Today card: dose strip, today's count, and the last 7 days as one line.
3. Three quick actions.
4. Later today, as compact rows.

Lists use compact grouped rows (`DoseList`/`DoseTile`), not tall cards. The scan frame is capped at about 45% of the screen height with its buttons pinned. The review form pairs short fields.
**Why:** The user's main complaint was scrolling and key actions being out of sight.

---
## UI redesign (doc/MediGuard_AI_UI_Redesign_Brief (1).md), approved 2026-12-03

### D-039 · 2026-12-03 · Accepted · Calm teal palette (supersedes D-019 colours)
**Decision:** The brief's palette replaces the purple one:
- primary `#174C55`, variant `#236B70`, accent `#27878A` (progress);
- background `#F5F8F8`, surface `#FFFFFF`, soft teal `#E8F2F1`;
- text `#172B32`, hairline `#DCE5E6`;
- status: taken `#24734F`, upcoming `#315F8A`, missed `#B33A3A`.

Three contrast fixes:
- Secondary text is `#5C6D72`, not `#66777C` (which is 4.4:1 on the background).
- Due text is `#8F540C`, not `#A96512` (4.1:1 on its tint).
- Input borders use `#7E8F93` (3:1).

Dark mode keeps the same roles, lightened. Cards are white with a hairline and no shadow. Status colours appear only in small chips, always with an icon and a label.
**Why:** The user found the purple UI crowded and heavy. The brief asks for a restrained, trustworthy healthcare look.

### D-040 · 2026-12-03 · Accepted · Four patient tabs (supersedes D-021 patient tabs)
**Decision:**
- Patient tabs are **Home · Schedule · Scan · Profile** (`/home`, `/schedule`, `/scan`, `/profile`).
- Notifications open from the bell. Dose history opens from Schedule (R2). "My meds" (Batch D) lives inside Schedule. Prescription history (Batch C) lives under Profile.
- The tab bar is white with a hairline on top. The selected tab gets a filled teal icon and a bold label, with no pill.
- The avatar is removed from the header.

Caregiver tabs are unchanged.
**Why:** Brief §4. Five items were cramped and the History tab was a dead placeholder.

### D-041 · 2026-12-03 · Accepted · Type and sizes from the brief (supersedes D-035 sizes; Inter stays)
**Decision:**
- **Type scale:** screen title 24 semibold, next-dose time 32 bold, section title 18, medicine name 17, body 16/14, labels 12–13, buttons 16.
- **Sizes:** buttons and fields 56 tall (button radius 14, field radius 12), cards radius 16 with padding 16–20, page padding 20 on phones and 24 on tablets, 72 px tab bar.
- **Header:** `AppScaffold` + `AppHeader` replace `PageScaffold`. The header is pinned and part of the page: back or close button, a title that wraps instead of truncating, a subtitle line, and actions.

**Why:** Brief §3. It suits older adults better, and the pinned in-page header lets long titles and 200% text wrap.

### D-042 · 2026-12-03 · Accepted · "Sample data" label (supersedes D-037)
**Decision:** The "Demo" pill is replaced by a quiet underlined "Sample data ⓘ" label in the header's subtitle line (`SampleDataLabel`). Its tap target is 48 px and it opens the same explanation sheet. Local-only actions say so, for example "Saved on this device".
**Why:** Brief §5 asks to take the demo marker out of the visual hierarchy while keeping sample data honestly labelled.

### D-043 · 2026-12-03 · Accepted · Home answers "what do I take next?" (supersedes D-038)
**Decision:** Home contains, in order:
1. one dominant `NextDoseCard` (time, medicine, dose, meal; **Mark as taken** is the only filled button on Home; View details);
2. `TodayProgress` (count and slim bar, plus "N doses missed · Review" only when needed);
3. `ComingUpList` (at most 3 rows, with View schedule);
4. one `AddPrescriptionTile`.

On wide screens these sit in two columns. Removed: the dose strip (`core/widgets/dose_strip/`), the 7-day line, the quick actions and the full "Later today" list.
**Why:** Brief §5 and the acceptance criteria: one dominant card, and no duplicated progress or schedule blocks.

### D-044 · 2026-12-03 · Accepted · Redesign choices confirmed by the user
**Decision:**
- Scan keeps the system camera (no `camera` package). Instead of a fake viewfinder, the screen shows guidance and a gallery fallback.
- Signup keeps the Patient/Caregiver choice (no doctor/admin).
- The redesign is built in reviewed batches: R1 theme, navigation and Home → R2 Schedule, reminder and history → R3 Scan and review → R4 auth, notifications and profile.

**Why:** The user approved the recommended options for each of these.
