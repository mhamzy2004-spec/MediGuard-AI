# MediGuard AI --- UI Redesign Brief (Research-Informed)

> **Instruction for Claude Code:** Redesign the existing Flutter UI
> because the current screens feel crowded, visually repetitive, and
> insufficiently clear. This is a redesign of the existing agreed scope,
> not permission to change backend behavior or add unrelated features.
>
> First inspect the existing Flutter implementation and screenshots. Do
> not edit files until you have summarized the problems and proposed the
> redesign plan. Then wait for approval.

## 1. Design objective

Create a calm, premium, trustworthy medication-support app for patients,
including older adults. The current UI has too many competing cards,
excessive purple surfaces, dense schedule rows, inconsistent screen
composition, and unfinished History/Profile pages.

The redesign must prioritize: - One obvious primary task per screen. -
Clear visual hierarchy and generous whitespace. - Readable medicine
names, doses, times, and statuses. - Consistent components and
navigation. - Accessible touch targets and text scaling. - Honest demo
states; never represent mock data as real patient information.

Do not merely recolor the current interface. Rework the information
architecture and layout.

## 2. Research references and reverse-engineered patterns

Use these references for interaction/layout patterns. Do not copy their
exact branding, artwork, or screen composition.

1.  **Carewell medication tracker UI concept**\
    https://dribbble.com/shots/27927677-Carewell-Medication-Tracker-Patient-App-UI-UX-Design\
    Patterns worth learning: focused next-dose card, grouping doses by
    time of day, medicine name + dose + time + meal tag, plain-language
    status labels, large tap targets.

2.  **Medication self-management examples (Medisafe / MyTherapy)**\
    https://psychiatry.weill.cornell.edu/sites/default/files/idea_slides-july_2021.pdf\
    Patterns worth learning: direct reminder actions, readable
    medicine/time details, daily schedule organization, simple
    Taken/Snooze actions.

3.  **Android app layout and navigation patterns**\
    https://developer.android.com/design/ui/mobile/guides/layout-and-content/layout-and-nav-patterns\
    Apply familiar navigation patterns. Use three to five primary
    destinations; avoid turning every feature into a top-level
    destination.

4.  **Android adaptive layout guidance**\
    https://developer.android.com/codelabs/adaptive-material-guidance\
    Apply whitespace and grouping to create clear regions. Let layouts
    adapt rather than forcing fixed coordinates.

5.  **Material Design structure and accessibility**\
    https://www.getbook.com/en/book/material-design-3/foundations/designing/structure\
    Apply clear hierarchy, sufficient contrast, readable labels, and
    touch targets of at least 48 dp.

### Reverse-engineering conclusions

-   The next medication action should dominate the Home screen, not
    compete with multiple equally prominent cards.
-   Daily progress is supporting information and should be visually
    quieter than the next dose.
-   Medication schedules are easier to scan when grouped
    chronologically, with time on one side and medicine details/status
    on the other.
-   Status must be written as text (Taken, Due, Upcoming, Missed), not
    communicated by colour alone.
-   Navigation should expose only the most important destinations and
    keep labels visible.
-   Empty states should explain what is missing and offer one useful
    next action.

## 3. New visual identity

Replace the saturated purple theme with a calm, restrained healthcare
palette.

### Colour tokens

  ------------------------------------------------------------------------
  Token                   Value                   Usage
  ----------------------- ----------------------- ------------------------
  Primary                 `#174C55`               Primary CTA, selected
                                                  navigation, important
                                                  headings

  Primary variant         `#236B70`               Secondary emphasis,
                                                  links, selected controls

  Accent                  `#27878A`               Small highlights,
                                                  progress

  App background          `#F5F8F8`               Main page background

  Surface                 `#FFFFFF`               Cards, sheets, inputs

  Soft teal               `#E8F2F1`               Subtle
                                                  selected/illustrative
                                                  surfaces

  Main text               `#172B32`               Headings and important
                                                  content

  Secondary text          `#66777C`               Descriptions and
                                                  timestamps

  Border                  `#DCE5E6`               Input/card boundaries
                                                  and dividers

  Success                 `#24734F`               Taken/completed

  Warning                 `#A96512`               Due/attention

  Error                   `#B33A3A`               Missed/failed

  Info                    `#315F8A`               Upcoming/informational
  ------------------------------------------------------------------------

Use status colours sparingly and always pair them with a text label and,
where useful, an icon. Do not colour entire cards heavily.

### Typography

Use a clean sans-serif family already supported by Flutter/platform
fonts. Prefer a consistent type scale:

-   Screen title: 24--26 sp, semibold
-   Main hero time: 30--34 sp, bold
-   Section title: 18--20 sp, semibold
-   Medicine name: 16--18 sp, semibold
-   Body: 14--16 sp, regular
-   Labels and metadata: 12--14 sp

Do not shrink important medicine information to fit a card. Let text
wrap where necessary.

### Spacing and geometry

-   Reference frame: 393 × 852 logical pixels; adapt responsively.
-   Horizontal page padding: 20 px (24 px on spacious screens).
-   Use an 8 px spacing rhythm: 8 / 16 / 24 / 32.
-   Cards: 16--20 px radius, 16 px internal padding.
-   Inputs: 54--58 px height, 12--14 px radius.
-   Primary buttons: 52--56 px height, 14--16 px radius.
-   Minimum interactive target: 48 × 48 dp.
-   Use subtle borders and minimal elevation. Avoid multiple stacked
    shadows.
-   Use SafeArea, scroll views, and keyboard-aware layouts. Do not
    position content with absolute coordinates.

## 4. Navigation redesign

The current five-item bottom bar is cramped and mixes destinations with
actions. Use four primary destinations:

1.  Home
2.  Schedule
3.  Scan
4.  Profile

Notifications should be opened from a bell action in the top app bar.
Dose History can be a clearly accessible section from Home or Schedule,
and can later be a tab within Schedule if the feature is implemented. Do
not create a fifth or sixth bottom item just to expose every screen.

Use a white bottom navigation surface, subtle top divider, simple
consistent icons, visible text labels, and a restrained selected
indicator. Keep the selected item readable without a large coloured pill
behind every icon.

Only show destinations that work. If a destination is not implemented,
use a clearly explained placeholder rather than a dead tab.

## 5. Screen-by-screen redesign

The first milestone remains the agreed eight screens: 1. Login 2. Signup
3. Home Dashboard 4. Scan Prescription 5. Review & Edit OCR Results 6.
Medication Schedule 7. Dose Reminder / Confirmation 8. Notifications

History and Profile may be supporting destinations/sections where
already implemented, but must not replace any of the eight agreed
milestone screens.

### Screen 1 --- Login

**Goal:** Focused, calm authentication.

Layout: - App mark and MediGuard AI wordmark. - Title: "Welcome back". -
One-line supporting text. - Email field with visible label. - Password
field with show/hide control. - Forgot password only if supported by
backend. - One full-width primary "Log in" button. - Simple "New to
MediGuard? Create account" link.

Avoid large decorative illustrations, multiple social login buttons, or
excessive branding that pushes the form below the fold.

### Screen 2 --- Signup

Layout: - Back navigation. - Title: "Create your account". - Short
helper sentence. - Full name, email, password, confirm password. -
Patient role is implicit/default if the backend requires it; do not show
doctor/admin self-registration. - One primary "Create account" button. -
Login link.

Use a scrollable form and keep errors beside the relevant field.

### Screen 3 --- Home Dashboard (highest priority)

**The current Home screen is too crowded. Rebuild it around one primary
question: "What medicine do I need to take next?"**

Recommended order:

1.  **Compact header**
    -   Greeting and patient first name.
    -   Notification bell with unread badge.
    -   Small profile avatar only if useful.
    -   Remove the prominent "Demo" pill from the main visual hierarchy.
        If demo mode is active, show a small unobtrusive banner or
        label.
2.  **Next dose hero --- one prominent card**
    -   Small label "NEXT DOSE".
    -   Time in large text.
    -   Medicine name and strength.
    -   Dose quantity and meal instruction.
    -   One primary action: "Mark as taken".
    -   One quiet secondary action: "View details".
    -   If there is no due/upcoming dose, show a calm empty state.
3.  **Today's progress --- compact**
    -   Example: "3 of 5 doses completed".
    -   A slim progress bar.
    -   Do not show a row of five large circles with times; that
        consumes too much space and duplicates the schedule.
4.  **Today's schedule preview**
    -   Show only the next 2--3 doses in compact rows.
    -   Each row: time, medicine, dose, status.
    -   "View full schedule" text link.
    -   Do not show a second large card for every dose.
5.  **One scan prescription action**
    -   A compact full-width outlined or soft-tint card/button.
    -   Label "Add prescription".
    -   Do not put three equally weighted shortcut cards for Scan,
        Schedule, and History.
6.  Bottom navigation.

**Home must not contain:** - Two separate progress systems. - A large
time-slot tracker plus a repeated full schedule. - Multiple oversized
quick-action cards. - Multiple large purple panels. - Decorative charts
that do not support a user decision.

### Screen 4 --- Scan Prescription

Layout: - App bar title "Scan prescription". - Short instruction: "Place
the full prescription inside the frame". - Large clean camera preview
area with a thin alignment frame. - Camera capture button at the
bottom. - Secondary "Upload from gallery" action. - Three short scan
tips only if they fit without crowding. - After capture, show a preview
with Retake and Continue.

Do not show a blank decorative camera panel when camera permission or
camera functionality is unavailable. Show a useful permission/error
state and gallery fallback.

### Screen 5 --- Review & Edit OCR Results

Layout: - App bar "Review prescription". - Small source image thumbnail
and "View original". - Clear warning: "Please check these details. Text
recognition can make mistakes." - One medicine per card/form section. -
Medicine name and strength first. - Dose, frequency, duration, timing,
meal instruction, special instruction below. - Mark uncertain/missing
fields as "Needs review". - "Add another medicine" secondary action. -
Sticky bottom area with "Confirm prescription" primary action and
Cancel/back secondary action.

Keep this screen form-focused and scrollable. Do not squeeze all fields
into a single tiny card. Never invent missing dosage instructions.

### Screen 6 --- Medication Schedule

Layout: - App bar "Schedule". - Date selector as a simple horizontal
date strip or date picker. - Day summary as a small text line, not a
large dashboard card. - Chronological groups: Morning, Afternoon,
Evening, Night. - Each medicine row: - Time in a consistent left
column. - Medicine name and dose in the center. - Small status chip
aligned right. - Meal instruction as secondary text. - Use dividers to
separate rows within a group. - Empty state when no medication is
scheduled that day.

Avoid large gaps between sections, oversized icons, or one oversized
card per medicine if a grouped list is clearer.

### Screen 7 --- Dose Reminder / Confirmation

Layout: - App bar "Dose reminder". - Large scheduled time and a clear
Due/Upcoming label. - One central medicine card with name, strength,
prescribed dose, and meal instruction. - Brief safety reminder: "Follow
the instructions on your prescription." - Large primary "I took this
dose" button. - Secondary "Remind me later" action only if snooze is
supported. - Text-style "Skip dose" action. - Optional pill image
verification only if available; it must be presented as assistance, not
definitive identification.

After action, show confirmation and the true saved/local status. Do not
imply server persistence when the backend does not support it.

### Screen 8 --- Notifications

Layout: - App bar "Notifications". - Unread count and a small "Mark all
read" action if supported. - Optional compact All / Unread filter. -
Group by Today and Earlier. - Each row: - Small category icon inside a
subtle tinted circle. - Clear title. - One or two lines of supporting
text. - Timestamp in muted text. - Small unread dot. - Use clear
category distinction for Dose reminder, Missed dose, Prescription
update, and Caregiver alert. - Empty state: "You're all caught up".

Do not place all notifications inside one large nested card. Use a clean
list with subtle separators or individual lightly bordered rows.

## 6. Supporting History and Profile pages

If these pages remain in the app, finish them rather than showing
"screen is being built".

### History

-   Title "Dose history".
-   Date range/filter control.
-   Summary counts for Taken, Skipped, Missed.
-   Chronological dose history list.
-   Each row includes medicine, scheduled time, actual confirmation time
    if available, and status.
-   Empty state with an explanation and a route back to Schedule.
-   Do not invent history records outside clearly labelled demo mode.

### Profile

-   Patient identity card with name and email from the actual session.
-   Account type/role.
-   Notification preferences only if implemented.
-   Logout action with confirmation.
-   Avoid leaving most of the screen empty or presenting decorative
    content.

## 7. Interaction and safety rules

-   Every visible button must perform its stated action or be clearly
    disabled with an explanation.
-   Use loading states for API operations and prevent duplicate
    submissions.
-   Use accessible labels for icon-only controls.
-   Use at least 48 dp interactive targets.
-   Preserve user edits when navigating backward.
-   OCR must be reviewed and explicitly confirmed before a schedule is
    created.
-   Do not invent medicine, dosage, frequency, duration, or clinical
    advice.
-   Do not treat pill-image matching as definitive medication
    identification.
-   Do not claim a reminder status was saved remotely unless the backend
    confirms it.
-   Do not show fabricated patient or notification history as real.

## 8. Flutter implementation requirements

Before implementation: 1. Inspect current `Mehr_Flutter_App` source,
dependencies, routes, and current working tree. 2. Identify which
existing screens and reusable widgets can be safely retained. 3. Explain
how the current Home layout causes crowding. 4. Propose a file-by-file
plan and wait for approval.

Implementation: - Centralize theme tokens in one place. - Build reusable
`AppScaffold`, `AppHeader`, `PrimaryButton`, `StatusChip`,
`MedicineListTile`, `NextDoseCard`, and `EmptyState`. - Keep screen
widgets separate from API services and models. - Do not rewrite backend
or AI teammate folders. - Do not add large packages without
justification. - Preserve current working features and navigation where
possible. - Build and review one batch at a time: theme/navigation →
Home → Schedule → Scan → remaining screens. - Run `dart format`,
`flutter analyze`, and launch on the Android emulator after each
meaningful batch. - Report changed files, commands, test results, and
any remaining gaps.

## 9. Acceptance criteria

The redesign is accepted only when:

-   Home has one dominant next-dose card and no duplicated
    progress/schedule blocks.
-   The user can understand the next action within a few seconds.
-   The colour palette is restrained and consistent.
-   Medicine names, dose, time, and status are readable without zooming.
-   Schedule is chronological and scannable.
-   Scan and OCR review clearly communicate what the user must do.
-   Notifications are a clean inbox, not a dense nested card.
-   History and Profile are complete or clearly excluded from
    navigation.
-   All eight milestone screens remain in scope.
-   Layout works on the Android emulator at different text sizes.
-   No unsafe or unsupported medical behavior is introduced.
