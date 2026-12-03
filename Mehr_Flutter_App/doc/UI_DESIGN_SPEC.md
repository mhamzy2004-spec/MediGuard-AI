# MediGuard AI --- Flutter UI Design Specification

> **Purpose:** This is the authoritative screen-level specification for
> the first UI milestone. Follow it when designing or implementing the
> eight screens in Flutter. **Milestone:** Initial 30% UI scope.
> **Platform:** Android-first Flutter mobile app; keep layouts
> responsive to different phone sizes.

## 1. Source-of-truth rule

Use `AGENT_PROJECT_CONTEXT.md` for project purpose, architecture,
ownership, integration boundaries, and safety rules.

Use this file for screen content, layout behavior, visual consistency,
and screen navigation. If a screen detail conflicts with a project
safety rule, the safety rule wins. Do not add the excluded Drug
Interaction Result screen to this milestone.

## 2. Design direction

Create a polished, calm, trustworthy healthcare interface.

-   Primary palette: purple with white/light neutral backgrounds.
-   Use purple for primary actions and selected states; do not fill
    every surface with purple.
-   Use dark, high-contrast text and restrained secondary text.
-   Use consistent rounded cards, fields, buttons, and icons.
-   Use generous spacing and a clear hierarchy.
-   Keep controls accessible for older adults: readable labels, large
    tap targets, clear feedback.
-   Avoid visual clutter, excessive gradients, tiny text, decorative
    charts, and crowded screens.
-   Use a consistent icon family; do not mix unrelated icon styles.

### Reference canvas and spacing

Design against a common mobile reference frame of **393 × 852 logical
pixels** (not physical device pixels). This is a layout reference, not a
fixed screen size.

Suggested spacing scale: - 4 px: micro spacing - 8 px: compact spacing -
12 px: small spacing - 16 px: standard page padding/gap - 20--24 px:
section spacing - 32 px: major separation

Suggested component sizes: - Main horizontal page padding: 20--24 px -
Text field height: about 54--58 px - Primary button height: about 54--58
px - Minimum touch target: 48 × 48 px - Card radius: 16--20 px -
Button/field radius: 12--16 px

Use SafeArea and scrollable content where needed. Do not position the
entire UI with absolute coordinates. Respect keyboard insets and small
screens.

## 3. Shared design system

Create reusable Flutter theme and widgets before duplicating styles
across screens.

Define: - Color tokens: primary purple, secondary purple, background,
surface, text, muted text, border, success, warning, error. -
Typography: display/heading, section heading, body, label, caption. -
Spacing constants. - Border radius constants. - Button styles: primary,
secondary, text. - Input decoration. - Card style. - Status chips:
Upcoming, Due, Taken, Missed, Skipped, Unread.

Use Material 3 where practical. Keep colors and typography centralized
rather than hard-coded separately in every screen.

## 4. Screen 1 --- Login

### Goal

Allow an existing user to sign in.

### Layout

1.  Safe area and vertically scrollable page.
2.  App mark/logo and "MediGuard AI" name near the top.
3.  Welcome heading: "Welcome Back".
4.  Short supportive subtitle.
5.  Email field.
6.  Password field with show/hide control.
7.  Optional "Remember me" and "Forgot password?" row only if the app
    supports them; otherwise omit rather than show inactive links.
8.  Full-width primary "Log In" button.
9.  Bottom text link: "Don't have an account? Sign up".

### Behavior

-   Validate email format and required fields.
-   Show loading state while authenticating.
-   Show a concise error if credentials are incorrect or network is
    unavailable.
-   On success, navigate to Home Dashboard.
-   Signup link opens Signup.

## 5. Screen 2 --- Signup

### Goal

Create a patient account.

### Layout

1.  App name/logo and "Create Account" heading.
2.  Full Name field.
3.  Email Address field.
4.  Password field with show/hide.
5.  Confirm Password field.
6.  Terms checkbox only if actual terms are available and acceptance is
    required.
7.  Full-width "Create Account" button.
8.  Bottom link to Login.

### Behavior

-   Validate required fields and email format.
-   Password and confirmation must match.
-   Show loading and server error states.
-   On successful registration, follow the actual backend authentication
    flow; do not assume automatic login if the API does not support it.

## 6. Screen 3 --- Home Dashboard

### Goal

Give the patient a quick view of today's medication activity and a clear
next action.

### Layout

1.  Header: "Good morning/afternoon/evening" and patient name.
2.  Notification bell with unread badge; tapping opens Notification
    Screen.
3.  Today's summary card: doses scheduled, taken, and remaining (only
    show real data; use placeholders only in UI demo mode).
4.  "Next Dose" card:
    -   Medicine name
    -   Dose/strength
    -   Scheduled time
    -   Status chip: Upcoming or Due
    -   Action to open dose details/reminder
5.  Today's schedule preview with a few upcoming medicines.
6.  Adherence progress indicator, clearly labeled and based on actual
    data.
7.  Prominent "Scan Prescription" / "Add Prescription" action.
8.  Bottom navigation: Home, Medicines, Schedule, Adherence. If not all
    destinations are implemented in this milestone, keep unavailable
    tabs visibly disabled or route them to a clear placeholder; do not
    create broken navigation.

### Behavior

-   Notification bell opens Notification Screen.
-   Scan/Add Prescription opens Scan Prescription.
-   View schedule opens Medication Schedule.
-   Use loading, empty, and error states.

## 7. Screen 4 --- Scan Prescription

### Goal

Capture or select a prescription image for digitization.

### Layout

1.  App bar with back navigation and title "Scan Prescription".
2.  Camera preview area with a prescription alignment frame.
3.  Short instruction: "Place the prescription inside the frame".
4.  Flash control if supported.
5.  Large capture button.
6.  "Upload from Gallery" secondary action.
7.  After capture, show image preview with Retake and Continue.

### Behavior

-   Request camera/gallery permission only when needed.
-   Explain permission denial and provide a safe retry path.
-   Allow retake before continuing.
-   Continue sends the selected image to the OCR workflow when the API
    is available.
-   If OCR is not yet connected, implement a clearly labeled UI/demo
    state; do not fake a successful clinical extraction.

## 8. Screen 5 --- Review & Edit OCR Results

### Goal

Let the patient review and correct every extracted medication detail
before saving.

### Layout

1.  App bar: "Review Prescription".
2.  Small scanned-image thumbnail with option to view full image.
3.  Notice: "Please check the extracted details. OCR can make mistakes."
4.  Editable medication form/card with:
    -   Medicine name
    -   Strength
    -   Dosage
    -   Frequency
    -   Timing
    -   Duration
    -   Meal instructions (before/after meal, if specified)
    -   Special instructions
5.  Add Another Medicine action.
6.  Cancel and Confirm Prescription actions.

### Behavior

-   Every extracted field must be editable.
-   Preserve the source image for reference.
-   Missing/uncertain fields must be visibly flagged for review.
-   Do not guess missing dose/frequency/duration.
-   Confirm only after the patient reviews the details.
-   After confirmation, proceed to Medication Schedule or the backend's
    supported next step.

## 9. Screen 6 --- Medication Schedule

### Goal

Display the confirmed medication plan by date and time.

### Layout

1.  App bar: "Medication Schedule".
2.  Date selector or compact calendar.
3.  Group doses by Morning, Afternoon, Evening, and Night where
    appropriate.
4.  Each medication card shows:
    -   Medicine name
    -   Strength and prescribed dose
    -   Scheduled time
    -   Duration/date range
    -   Meal instructions
    -   Status chip: Upcoming, Taken, or Missed
5.  Add Medicine action if supported.

### Behavior

-   Selecting a date updates the displayed schedule.
-   View Details opens dose details.
-   Edit Schedule must only be available if the backend supports safe
    edits and the user confirms them.
-   Do not alter prescribed medication values silently.

## 10. Screen 7 --- Dose Reminder / Confirmation

### Goal

Prompt the patient to respond to a scheduled dose.

### Layout

1.  Clear heading: "Time to Take Your Medicine".
2.  Medicine name, strength, and prescribed dose.
3.  Scheduled time.
4.  Meal-related instruction, if available.
5.  Optional pill-verification camera action.
6.  Large primary "Mark as Taken" button.
7.  Secondary actions: "Remind Me Later" and "Skip Dose".

### Behavior

-   Display only the scheduled medication details.
-   "Mark as Taken" records the user's confirmation if the backend
    supports it; otherwise show a clearly identified local/demo state.
-   "Remind Me Later" reschedules a local reminder only after user
    selection.
-   "Skip Dose" records a skip response; do not advise the user
    medically about missed-dose recovery.
-   Pill verification is optional assistance, not definitive
    identification. Never block dose confirmation solely because image
    classification is uncertain.

## 11. Screen 8 --- Notifications

### Goal

Show medication-related reminders and alerts in one inbox.

### Layout

1.  App bar: "Notifications".
2.  Unread count or unread indicator.
3.  "Mark All as Read" action.
4.  Notification list items with:
    -   Category: Dose Reminder, Missed Dose, Prescription Added, or
        Caregiver Alert
    -   Title and short message
    -   Medicine name when relevant
    -   Date/time
    -   Read/unread visual state
5.  Notification Settings action only if settings are implemented.

### Behavior

-   Tapping a dose reminder opens the related dose reminder/confirmation
    screen.
-   Mark as Read updates the selected item.
-   Mark All as Read updates all items.
-   Do not display caregiver or patient information unless the current
    user is authorized to see it.

## 12. Navigation flow

``` text
Login <----> Signup
  |
  v
Home Dashboard
  |--------------------> Notifications
  |
  v
Scan Prescription
  |
  v
Review & Edit OCR Results
  |
  v
Medication Schedule
  |
  v
Dose Reminder / Confirmation
```

The dashboard is the central destination after login. The notification
bell is a direct route to Notifications. Use predictable back
navigation.

## 13. Required states across screens

Design and implement these states where relevant:

-   Initial/idle
-   Loading
-   Empty state
-   Validation error
-   Network/server error
-   Success/confirmation
-   Permission denied
-   Disabled action
-   OCR uncertainty/review required

Do not leave buttons visually active if they have no behavior. If a
backend feature is not ready, make the UI state explicit and coordinate
with the owner.

## 14. Explicitly excluded from this milestone

-   Drug Interaction Result screen (removed from the agreed eight-screen
    scope).
-   Full clinical decision support.
-   Definitive pill identification.
-   Caregiver management screens unless the project owner expands the
    scope.
-   Any feature not listed in the agreed first-30% screen set, unless
    approved.

## 15. Implementation acceptance checklist

A screen is ready for review when:

-   It matches the shared theme and component styles.
-   Layout adapts to the emulator and smaller screens.
-   Text fields, buttons, and navigation work.
-   Keyboard does not cover the active field or primary action.
-   Loading/error/empty states are handled.
-   No fake medical data is presented as real patient data.
-   OCR results are editable and require confirmation.
-   No medication values are changed automatically.
-   Flutter analysis has no new avoidable errors.
-   The agent reports changed files and how to test the screen.
