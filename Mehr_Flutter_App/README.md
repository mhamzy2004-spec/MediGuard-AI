# MediGuard AI: Flutter app

The patient and caregiver app for **MediGuard AI**. Patients see their next dose, follow a daily schedule, respond to dose reminders and add prescriptions from a photo. The app is built for elderly users and their caregivers, so it uses large text, high contrast, big tap targets and plain language.

The app talks to the FastAPI backend in [`../Hamza_Backend`](../Hamza_Backend). For the whole project and how to start the backend, see the [root README](../README.md).

---

## What works today

| Area | Data source |
| --- | --- |
| Sign up (Patient or Caregiver) and log in | **Live backend API** |
| Home: next dose, today's progress, coming up | Sample data |
| Schedule, dose reminder and dose result | Sample data. Responses are saved on this device only |
| Scan and Review a prescription | Sample data. Photo reading isn't connected to the backend yet |
| Notifications and Profile | Sample data |

Screens that use sample data show a quiet **"Sample data"** label under the title. Tap it to see why. They switch to the live API once the backend adds the missing endpoints (see [context.md](context.md) §4).

Patient tabs: **Home · Schedule · Scan · Profile**, with Notifications behind the bell icon.

## Prerequisites

- **Flutter 3.50.1 or newer** (Dart 3.14+). Older SDKs can't resolve `pubspec.lock`. Check with `flutter --version`, and upgrade with `flutter upgrade`.
- For Android: Android Studio, an Android SDK and an emulator (or a phone with USB debugging).
- For Windows: Visual Studio 2022 with the "Desktop development with C++" workload.
- For web: Chrome or Edge.
- `flutter doctor` should show no errors for the platform you want to use.

## Quick start

```bash
cd Mehr_Flutter_App
flutter pub get
flutter run -d windows
```

Start the backend first (root README, step 3) if you want to sign up and log in for real.

## Running on each platform

| Target | Command | Backend address used |
| --- | --- | --- |
| Windows desktop | `flutter run -d windows` | `http://127.0.0.1:8000` |
| Android emulator | `flutter run -d emulator-5554` | `http://10.0.2.2:8000`, the emulator's name for your PC |
| Android phone over USB | `adb reverse tcp:8000 tcp:8000`, then `flutter run -d <device-id> --dart-define=API_BASE_URL=http://127.0.0.1:8000` | Your PC, through the USB tunnel |
| Web (Chrome) | `flutter run -d chrome` | None. Uses sample data, because the backend has no CORS yet |

List your devices with `flutter devices` and your emulators with `flutter emulators`. Start an emulator with `flutter emulators --launch <name>`.

On a physical phone, use `adb reverse` rather than your PC's Wi-Fi IP address. For safety, the debug Android build only allows plain HTTP to `10.0.2.2`, `127.0.0.1` and `localhost`.

### Build options (`--dart-define`)

| Option | Default | Meaning |
| --- | --- | --- |
| `API_BASE_URL` | `http://10.0.2.2:8000` on Android, `http://127.0.0.1:8000` elsewhere | Where the backend runs |
| `DEMO_DATA` | `true` on web, `false` elsewhere | `true` runs the whole app without a backend. Login accepts any email and password and signs you in as the sample patient |

Examples:

```bash
# Try the whole app without a backend
flutter run -d windows --dart-define=DEMO_DATA=true

# Backend on another port
flutter run -d windows --dart-define=API_BASE_URL=http://127.0.0.1:9000
```

### Release builds

```bash
flutter build apk --release --dart-define=DEMO_DATA=true   # build/app/outputs/flutter-apk/app-release.apk
flutter build windows --release                            # build/windows/x64/runner/Release/
flutter build web --release                                # build/web/
```

Serve a web build locally with `python -m http.server 8080` from inside `build/web`, then open <http://127.0.0.1:8080>.

## Development

### Checks

Run these before you push. All three must pass with no issues.

```bash
dart format lib test
flutter analyze
flutter test
```

There is also a component gallery for checking shared widgets. In a debug build, open the `/dev/components` route.

### Project structure

```text
lib/
  main.dart           Starts the app (ProviderScope + App)
  app/
    theme/            Design tokens: colours, Inter text styles, spacing, breakpoints, light and dark themes
    routing/          go_router routes, the tab shell, the auth redirect
    shell/            Shared top-bar actions (the notifications bell)
  core/
    config/           Build options (API_BASE_URL, DEMO_DATA)
    network/          ApiClient (dio) and error mapping
    storage/          Secure token storage
    widgets/          Shared components: buttons, fields, layout (AppScaffold, AppHeader, AppCard), feedback, status chips, images
    utils/            Formatters, clock
  features/
    auth/             Login, signup, session
    dashboard/        Home
    schedule/         Daily schedule and dose list
    reminders/        Dose reminder and result
    prescription/     Scan and review
    notifications/
    profile/
assets/
  fonts/              Inter (SIL Open Font License)
test/                 Mirrors lib/
```

Each feature has `data/` (models, a repository interface, plus API and sample-data versions) and `presentation/` (`providers/`, `screens/`, `widgets/`).

Main packages: `flutter_riverpod` (state), `go_router` (navigation), `dio` (HTTP), `flutter_secure_storage` (the login token), `image_picker` (prescription photos), `intl`. Tests use `flutter_test` and `mocktail`.

### Rules for contributors

The full rules are in [instruction.md](instruction.md). The ones people trip over most:

- Import `package:material_ui/material_ui.dart`, never `package:flutter/material.dart`.
- Use theme tokens (`Theme.of(context).colorScheme`, `context.tokens`), never hard-coded colours or sizes.
- Every screen uses `AppScaffold` with a title, and handles loading, empty and error states.
- Keep files small (about 200 lines, 300 at most), with one public class per file.
- Every screen must work at 360, 768 and 1280 px wide, in light and dark mode, and at 200% text size. Add new screens to `test/app/text_scale_test.dart`.
- Never present AI, OCR or RxNorm output as verified.
- Only change `Mehr_Flutter_App/` and the root docs. The backend and AI folders belong to other team members.

### Documentation

| File | What's in it |
| --- | --- |
| [instruction.md](instruction.md) | Binding rules for code, design, testing and docs |
| [ui_plan.md](ui_plan.md) | Design system, screen inventory, navigation, image assets |
| [context.md](context.md) | Architecture and the **full backend API contract** |
| [progress.md](progress.md) | Task checklist and log |
| [doc/](doc/) | Team inputs: UI spec, redesign brief, the 27-screen PDF |
| [../decision.md](../decision.md) | Why things are the way they are (`D-xxx`) |

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `flutter pub get` says the SDK is too old | Upgrade to Flutter 3.50.1 or newer |
| "Can't reach the server" on login | Start the backend with `--host 0.0.0.0 --port 8000`. On Android, keep the default `10.0.2.2` address |
| Android build fails with Gradle cache or daemon errors | Check free disk space on the drive that holds your user folder. Gradle needs a few GB |
| The web app never calls the backend | Expected. The backend has no CORS yet, so web uses sample data |
| Signed out unexpectedly | The login token lasts 30 minutes and there's no refresh token yet. Log in again |
