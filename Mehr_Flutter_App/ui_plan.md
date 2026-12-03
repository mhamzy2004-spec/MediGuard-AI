# UI Plan: Design System and 27 Screens

> The design blueprint for the Flutter UI. Sources: [doc/UI_DESIGN_SPEC.md](doc/UI_DESIGN_SPEC.md) (authoritative on screen content and safety), [doc/MediGuard_Mehr_27_Screens.pdf](doc/MediGuard_Mehr_27_Screens.pdf) (screen list and navigation; its mockups are illustrative only), [doc/AGENT_PROJECT_CONTEXT.md](doc/AGENT_PROJECT_CONTEXT.md) (safety and boundaries).
> Decisions: D-019 to D-026 in [../decision.md](../decision.md). Status: **planned, not built** (D-017).

> **Redesigned 2026-12-03 (D-039 to D-044):** [doc/MediGuard_AI_UI_Redesign_Brief (1).md](doc/MediGuard_AI_UI_Redesign_Brief%20(1).md) now leads.
> - **Look:** a calm teal palette replaces purple.
> - **Navigation:** four patient tabs (Home · Schedule · Scan · Profile).
> - **Type and sizes:** Inter at screen title 24, next-dose time 32, section title 18, medicine name 17, body 16/14. Controls are 56 px and page padding is 20.
> - **Header:** pinned `AppScaffold`/`AppHeader` with a quiet "Sample data" label.
> - **Home:** one next-dose card, then quiet progress, up to 3 coming-up rows and one Add prescription tile.
> - **Dose strip:** removed.
>
> Where the sections below disagree (colour, type, tabs, dose strip, Home), the brief and D-039 to D-044 win.

## 1. Brief and thesis
- **Product:** a medication-adherence assistant for patients in Pakistan, many of them older adults, plus the caregivers who watch over them.
- **Primary job of the UI:** answer "what do I take, when, and did I take it?" at a glance, and keep every AI/OCR guess visibly *unconfirmed* until a person checks it.
- **Platforms:** phone, tablet and web/desktop. All responsive (user instruction, which overrides the spec's "Android-first").
- **Thesis:** calm, plain and legible, with one memorable device: **the dose strip** (§3).

## 2. Design tokens

### 2.1 Colour (purple per spec, D-019)
Purple is used only for primary actions and selected states. Surfaces stay neutral. Status always pairs colour with an icon and a label.

| Token | Light | Dark | Contrast (text on its surface) |
|---|---|---|---|
| `primary` (actions, selection) | `#5232B8` | `#C7B6FF` | 8.4:1 on white / 9.5:1 on dark surface |
| `onPrimary` | `#FFFFFF` | `#2A1468` | 8.4:1 / 8.3:1 |
| `primaryContainer` / `onPrimaryContainer` | `#ECE7FB` / `#2E1A73` | `#3A2A7A` / `#E9E2FF` | 11.5:1 |
| `background` | `#F6F5FA` (cool lavender-white, not cream) | `#131119` | n/a |
| `surface` (cards, sheets, fields) | `#FFFFFF` | `#1C1924` | n/a |
| `ink` (primary text) | `#1E1A2E` | `#EEEAF6` | 15.6:1 / 15.8:1 |
| `inkMuted` (secondary text) | `#5C566E` | `#B3ADC4` | 7.0:1 / 8.0:1 |
| `outline` (field borders, 3:1 UI) | `#8E879F` | `#7D7790` | 3.4:1 |
| `hairline` (card borders, decorative) | `#D9D4E6` | `#2E2A3A` | n/a |

Status pairs (foreground on container; all ≥6:1):

| Status | Icon (Material rounded) | Light fg / bg | Dark fg |
|---|---|---|---|
| Taken | `check_circle_rounded` | `#17663F` / `#E3F3EA` | `#8FD9AE` |
| Due | `alarm_rounded` | `#8A4B00` / `#FDEFD9` | `#F5C27A` |
| Upcoming | `schedule_rounded` | `#24508F` / `#E4ECF8` | `#A9C7F5` |
| Missed | `cancel_rounded` | `#A4231C` / `#FBE5E3` | `#FFB3AC` |
| Skipped | `redo_rounded` | `#575266` / `#ECEAF0` | `#C9C4D6` |
| Needs review (OCR/AI) | `rate_review_rounded` | Due colours | Due colours |
| Unread | 8 dp `primary` dot + bold title | n/a | n/a |

### 2.2 Typography (D-019)
**One family: Atkinson Hyperlegible Next** (SIL OFL, bundled as assets, no runtime download). It was designed by the Braille Institute for low-vision readers: letters that are easily confused (I/l/1, 0/O, rn/m) are deliberately distinct. That matters when reading medicine names and doses like "1 mg" vs "l mg". Weights: 400, 600, 700. Times use **tabular figures** so columns of times align. Check that the font supports the `tnum` feature when bundling; if not, set times in fixed-width boxes.

| Role | Size/line (logical px) | Weight | Use |
|---|---|---|---|
| displaySmall | 32/40 | 700 | Splash, onboarding headlines |
| headlineSmall | 26/32 | 700 | Screen titles (large-title area) |
| titleLarge | 22/28 | 700 | Section titles, dose time on cards |
| titleMedium | 18/24 | 600 | Medicine names, card titles |
| bodyLarge | 17/24 | 400 | Default body (HIG mobile default 17) |
| bodyMedium | 15/22 | 400 | Secondary text |
| labelLarge | 17/20 | 600 | Buttons |
| labelMedium | 14/18 | 600 | Chips, nav labels |
| bodySmall | 13/18 | 400 | Captions, timestamps (minimum size) |

Sentence case everywhere. No all-caps labels, no eyebrow labels above headings. Must survive system text scaling up to 200%.

### 2.3 Space, shape, elevation, motion
- **Spacing:** 4 · 8 · 12 · 16 · 20 · 24 · 32 · 48. Page padding: 20 (phone), 24 (tablet), 32 (desktop).
- **Radius (hierarchy, not one value for everything):** chips/badges full pill · buttons/fields 14 · cards 20 · sheets/dialogs 28.
- **Sizes:** buttons and fields 56 high. Touch targets ≥48×48. On wide layouts, buttons are capped at 440 wide (the auth column width) (never stretched across a desktop).
- **Elevation:** flat tonal surfaces with a 1 px `hairline` border. No drop shadows except modal sheets and dialogs. No gradients.
- **Motion:** one moment only. When a dose is marked taken, its strip pocket fills (250 ms ease-out). Everything else uses standard route transitions. Respect reduced motion (`MediaQuery.disableAnimations`).

## 3. Signature element: the dose strip
Today's doses drawn as a **blister strip**: one capsule-shaped pocket per scheduled dose, in time order, with the time under each. The metaphor comes from the medicine pack itself.

```
 ( ✓ )  ( ✓ )  ( ⏰ )  (    )  (    )
 08:00  10:00  13:00  20:00  22:00
 taken  taken   due  upcoming upcoming
```
- **Taken** = filled `primary` pill with a check. **Due** = amber ring with an alarm icon. **Upcoming** = outlined. **Missed** = red outline with a cross. **Skipped** = dashed grey.
- It replaces the usual "3/5 doses" big-number card and progress ring: one device shows count, timing and status together.
- Each pocket is a button with a full semantic label ("8:00 AM, Glucophage 500 mg, taken") and opens that dose.
- **Used on:** Home (large), the Calendar day header (compact), and caregiver patient cards (mini). Everything else stays quiet.

### Plan critique (default check)
The first instinct was a purple gradient header, white cards with soft shadows, and a big "3/5" number in a progress ring. That is the generic dashboard kit. **Changed to:** flat tonal surfaces with hairline borders, a radius hierarchy, the dose strip instead of the ring and big number, and a typeface chosen for low vision instead of Roboto/Inter. Purple stays because the spec requires it, kept to actions and selection only.

## 4. Responsive layout (D-022)
| Width | Class | Navigation | Layout |
|---|---|---|---|
| < 600 | Phone | Bottom `NavigationBar` | Single column, 20 px padding |
| 600–1023 | Tablet | `NavigationRail` (icons + labels) | Two-column grids. List-detail on Prescriptions, Notifications, Patients |
| ≥ 1024 | Desktop/Web | Extended `NavigationRail` with the logo | Content max-width 1200, centred. Dashboard in 2 columns. List-detail panes |

- **Auth screens:** centred column, max 440 wide. On ≥1024, a quiet brand panel on the left with the form on the right.
- **Forms:** max width 640 on tablet/desktop.
- Always use `SafeArea`, scroll views, and keyboard insets (the focused field and primary action are never covered). No absolute positioning.
- Desktop/web: visible keyboard focus rings, hover states, Enter submits forms, sensible tab order.

**Home, phone:**
```
┌───────────────────────────┐
│ Good morning, Ayesha   🔔• │
│ Tuesday, 3 December        │
│ ┌ Today's strip ────────┐ │
│ │ (✓)(✓)(⏰)( )( )       │ │
│ │ 2 of 5 taken           │ │
│ └────────────────────────┘ │
│ ┌ Next dose ─────────────┐ │
│ │ 13:00  Due             │ │
│ │ Glucophage 500 mg      │ │
│ │ 1 tablet · after meal  │ │
│ │ [ Open dose ]          │ │
│ └────────────────────────┘ │
│ Later today        See all │
│  20:00 Concor 5 mg        │
│  22:00 Lipitor 10 mg      │
│ [📄 Scan prescription ]    │
├───────────────────────────┤
│ 🏠  💊  ⌗  🕘  👤           │
└───────────────────────────┘
```
**Home, desktop/web:**
```
┌──────┬──────────────────────────────────────────────┐
│ Logo │ Good morning, Ayesha                     🔔•  │
│ 🏠 Home│ ┌ Today's strip (full width) ──────────────┐ │
│ 💊 Meds│ │ (✓)(✓)(⏰)( )( )   2 of 5 taken            │ │
│ ⌗ Scan │ └───────────────────────────────────────────┘ │
│ 🕘 Hist│ ┌ Next dose ─────────┐ ┌ Later today ───────┐ │
│ 👤 Prof│ │ 13:00 Due ...      │ │ list ...           │ │
│      │ └────────────────────┘ └────────────────────┘ │
│      │ ┌ Adherence this week ┐ ┌ Scan prescription ─┐ │
└──────┴──────────────────────────────────────────────┘
```
Alignment: content is left-aligned. Only splash, onboarding and empty states are centred.

## 5. Components (define once, use everywhere)
| Component | Purpose |
|---|---|
| `AppTheme` / tokens (`AppColors`, `AppText`, `AppSpacing`, `AppRadius`, `AppBreakpoints`) | Single source of style |
| `AppIcons` | Semantic icon registry (Material rounded set only, no SVG) |
| `AppImage` | The only image widget. `semanticLabel` (alt text) is **required** |
| `ResponsiveShell` | Bottom bar, rail or extended rail by width. Patient and caregiver tab sets |
| `PageScaffold` | SafeArea, padding, max-width, scroll, large title, actions |
| `PrimaryButton`, `SecondaryButton`, `TertiaryButton` | Loading and disabled states built in. Optional leading icon |
| `AppTextField`, `PasswordField`, `DropdownField`, `DateField`, `TimeField` | Labels always visible, inline errors, review flag |
| `StatusChip` | Taken/Due/Upcoming/Missed/Skipped/Needs review/Unread (icon + label + colour) |
| `DoseStrip`, `DosePocket` | The signature element (§3) |
| `DoseCard`, `MedicineTile`, `PrescriptionTile`, `NotificationTile`, `PatientCard` | List rows and cards |
| `SectionHeader` | Title plus optional "See all" action |
| `NoticeBanner` | Info/warning callouts (e.g. "OCR can make mistakes") |
| `DemoBanner` | Persistent "Demo data, not your real records" strip on any demo-sourced screen |
| `LoadingView`, `EmptyView`, `ErrorView` (with retry), `PermissionView` | Required states |
| `SegmentedFilter`, `DateStrip` (day picker), `StatTile`, `ConfirmSheet` | Shared controls |

## 6. Screens (27) and batches (D-020)
Source: **API** = backend exists · **Demo** = no backend yet, labelled demo data · **API\*** = API exists but needs `patient_id` (G-01), so demo until it's resolved.

| # | Screen | Route | Source | Batch |
|---|---|---|---|---|
| 4 | Login | `/login` | API | B |
| 5 | Signup (role preselected from #3) | `/signup` | API | B |
| 7 | Patient dashboard | `/home` | API\* | B |
| 8 | Notifications (bell) | `/notifications` | Demo | B |
| 9 | Scan/upload prescription (Scan tab, "Prescription" mode) | `/scan` | Demo (no OCR) | B |
| 10 | Prescription review (OCR edit and confirm) | `/scan/review` | Demo → API\* on confirm | B |
| 19 | Medication calendar (spec "Medication Schedule") | `/meds/calendar` | API\* | B |
| 20 | Medication reminder (spec "Dose Reminder") | `/dose/:id` | API\* | B |
| 21 | Medication confirmation (taken/skipped) | `/dose/:id/confirm` | Demo (G-02) | B |
| 1 | Splash | `/` | n/a | C |
| 2 | Onboarding (3 pages) | `/welcome` | n/a | C |
| 3 | Role selection | `/role` | n/a | C |
| 6 | Profile (Profile tab) | `/profile` | API | C |
| 11 | Prescription history (History tab, "Prescriptions") | `/history/prescriptions` | API\* | C |
| 12 | Prescription details | `/prescriptions/:id` | API | C |
| 13 | Scan medicine (Scan tab, "Medicine box" mode) | `/scan/medicine` | Demo (G-05) | D |
| 14 | Scan result (matched / mismatched / uncertain) | `/scan/medicine/result` | Demo | D |
| 15 | Medicine details | `/medicines/:rxcui` | API + demo reference image | D |
| 16 | Medicine search | `/medicines/search` | API (RxNorm) | D |
| 17 | My medications (Meds tab) | `/meds` | API\* | D |
| 18 | Add/edit schedule | `/meds/schedule/new` | API (create only, eligibility check) | D |
| 22 | Adherence history (History tab, "Adherence") | `/history` | Demo (G-02) | D |
| 23 | Caregiver dashboard | `/cg/home` | Demo (G-06) | E |
| 24 | Link patient | `/cg/link` | Demo | E |
| 25 | Patient details (+ Patients tab list) | `/cg/patients/:id` | Demo | E |
| 26 | Patient medication status | `/cg/patients/:id/meds` | Demo | E |
| 27 | Caregiver alerts (Alerts tab) | `/cg/alerts` | Demo | E |

**Batch A (foundation, before B):** tokens, fonts, theme (light/dark), components in §5, `ResponsiveShell`, router, demo data layer, API client, secure token storage.

**Navigation (D-021):**
- **Patient:** Home · Meds · Scan · History · Profile. The Scan tab is one camera screen with a "Prescription / Medicine box" switch (#9 and #13). History has an "Adherence / Prescriptions" switch (#22 and #11). The bell on Home opens #8.
- **Caregiver:** Home · Patients · Alerts · Profile.
- **Flow:** Splash → (first run) Onboarding → Role → Signup/Login → role's Home. Scan → Review → confirm → Calendar. Dose notification/pocket → Reminder → Confirmation.

**Safety rules in the UI:**
- OCR fields are editable, uncertain ones are flagged, and nothing is guessed.
- Confirm is explicit.
- Scan results always say "Not verified".
- Pill verification never blocks "Mark as taken".
- No medical advice on skipped doses.
- Demo data is always labelled.

## 7. Image assets needed from you (D-025)
Icons cover everything else. Every image ships with alt text through `AppImage`. Deliver as **PNG with transparent background** (WebP also fine), sRGB, in the sizes below (3× density for crisp phones and web). Put them in `Mehr_Flutter_App/assets/images/<folder>/`.

| # | File | Size (px) | Content / style | Alt text |
|---|---|---|---|---|
| 1 | `brand/logo_mark.png` | 1024×1024, transparent | App mark only, no text. A simple capsule/shield shape in violet `#5232B8` with a white accent. Must read clearly at 40×40. Flat, no gradients or 3D | "MediGuard AI logo" |
| 2 | `onboarding/scan_prescription.png` | 1200×900 (4:3), transparent | Flat illustration: a hand holding a phone over a paper prescription, with a scan frame on screen. Palette: violet `#5232B8`, lavender `#ECE7FB`, ink `#1E1A2E`, one warm accent. Friendly, South Asian characters, no text | "A phone scanning a paper prescription" |
| 3 | `onboarding/dose_reminders.png` | 1200×900, transparent | Same style: a phone showing a reminder next to a blister pack and a glass of water | "A phone showing a medicine reminder beside a pill pack" |
| 4 | `onboarding/caregiver.png` | 1200×900, transparent | Same style: an older adult and a younger family member looking at a phone together | "An older patient and a family caregiver looking at a phone together" |
| 5 | `demo/sample_prescription.jpg` | 1080×1440 (3:4), opaque | A clearly **fictional** handwritten-style prescription on plain paper, with "SAMPLE" printed across it. Fictional clinic and doctor names, 2–3 common medicines. Used only for the demo OCR review | "Sample prescription image used for demonstration" |

Optional (nice to have, otherwise icons are used): a launcher icon 1024×1024 opaque on violet, plus an adaptive-icon foreground 1024×1024 with the mark inside the central 66%.
**Medicine box reference images:** no need to create these. A few are copied from the team dataset (`Laiba_AI_Models/datasets/medicine_images/`, read-only source) into `assets/images/medicines/` for demo screens.

## 8. Packages for the build (added with Batch A)
`flutter_riverpod`, `go_router`, `dio`, `flutter_secure_storage`, `intl`, `image_picker` (system camera and gallery, D-030; no `camera` package). Dev: `mocktail`. Fonts are bundled, not fetched.

## 9. Done means
Each screen passes the [spec checklist §15](doc/UI_DESIGN_SPEC.md):
- Checked at 360, 768 and 1280 widths.
- Light and dark modes.
- Text scale 200%.
- Keyboard navigation on web.
- All states present.
- `flutter analyze` clean and widget tests for key states.
