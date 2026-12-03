# Frontend Agent Instructions

> Binding rules for any agent or developer working in `Mehr_Flutter_App/`. Read [context.md](context.md) first for the facts and the API contract.

## 1. Scope
1. **Only change files inside `Mehr_Flutter_App/`**, plus the root docs (`agent.md`, `context.md`, `progress.md`, `decision.md`, `tracker.md`).
2. **Never modify `Hamza_Backend/` or `Laiba_AI_Models/`.** Read them to understand behaviour. If the frontend needs something from them, log it as a gap (`G-xx`) in [../context.md](../context.md) §3.4 and [../tracker.md](../tracker.md). Don't work around it by changing their code.
3. Work on branch `feature/mehr-frontend`. It merges into `feature/hamza-backend` (D-016). Don't commit, push, merge or switch branches unless the user asks.
4. Don't write application code until the user explicitly gives the go-ahead for the next phase (D-017).

## 2. Architecture
- Use the feature-first layout in [context.md §2](context.md#2-target-architecture-d-003-to-d-013): `app/`, `core/`, `features/<name>/{data,presentation/{providers,screens,widgets}}`.
- Dependencies flow one way: **screens/widgets → providers → repositories → ApiClient**. Widgets never call `dio` or repositories directly.
- State: Riverpod (`Notifier`/`AsyncNotifier`, no code generation). Navigation: `go_router` with an auth redirect. HTTP: one shared `ApiClient` (dio).
- Repositories return typed models and throw a single `ApiException` type with a user-friendly message. Map FastAPI `detail` (string or 422 list) in one place.
- Models are immutable, with `const` constructors and a hand-written `fromJson` (and `toJson` only when we send them). Map snake_case JSON to camelCase fields.
- Config: read `API_BASE_URL` from `--dart-define` with platform defaults. Never hardcode URLs in features.

## 3. Code quality
- **Small files.** Aim for ≤200 lines, hard limit 300. One public widget/class per file. When a file grows, split it into components.
- Extract reusable UI into widget classes (not `_buildX()` helper methods). Shared UI goes in `core/widgets/`; feature-only UI in `features/<f>/presentation/widgets/`.
- No hardcoded colors, font sizes, spacing or radii in widgets. Use theme tokens from `core/theme/`.
- Use `const` wherever possible. Avoid rebuilding large trees; watch the narrowest provider.
- **No extra code**: no speculative abstractions, unused params/files, commented-out code, `print`, or TODOs without a tracker ID.
- Names: files `snake_case.dart`, classes `PascalCase`, providers `xxxProvider`, screens `XxxScreen`.
- `flutter analyze` must report zero issues before a task is done.

## 4. UI and design
- **[ui_plan.md](ui_plan.md) is the design source of truth.** Team specs live in `doc/` (read-only). Precedence: user instructions > `doc/UI_DESIGN_SPEC.md` safety rules > `ui_plan.md` > PDF mockups (illustrative only).
- Use tokens only (colours, `AppText` styles, spacing, radius). Body text ≥17, never below 13. Targets ≥48×48. Contrast ≥4.5:1 for text, ≥3:1 for UI. Status = colour + icon + label.
- **Icons:** only Flutter's built-in Material rounded icons, through `AppIcons`. No SVG, no other icon families. Icon-only buttons need a tooltip or semantic label.
- **Images:** only through `AppImage`, with required `semanticLabel` alt text. Register each asset (path + alt) in the asset registry. If an image is needed that doesn't exist yet, list it for the user with purpose, size in px, format and alt text. Don't invent one.
- **Responsive:** use `ResponsiveShell` / `AppScaffold` with breakpoints <600 / 600–1023 / ≥1024. Verify at 360, 768 and 1280 widths, in dark mode, and at 200% text scale. Keyboard focus and hover on web.
- **Demo data:** any screen backed by a `Demo…` repository shows `DemoBanner`. Never present demo values as the user's real records.
- **Copy:** sentence case, plain verbs, a button says what happens ("Save schedule"), and the same action keeps the same name throughout. Errors say what went wrong and how to fix it.
- Every async view handles **loading, empty, error (with retry) and data**.
- Forms: inline validation that mirrors the backend limits (e.g. password 8-128, name 2-150), a disabled/loading submit button, and server `detail` shown as friendly text.
- Medical safety: never show an AI or RxNorm match as "verified". Show `pending_review`, `UNCERTAIN` and similar states honestly.
- Responsive: phone first, but layouts must not break on Windows desktop widths (constrain content width).

## 5. Testing
- Use `flutter_test` + `mocktail`. `test/` mirrors `lib/`.
- What to test: model `fromJson` (including nulls/unknown statuses), repository error mapping, notifier state transitions, and widget tests for each screen's states and form validation.
- Run `flutter analyze` and `flutter test` after any large change (new feature, refactor, dependency change) and before marking a phase done. Record the result in [progress.md](progress.md).
- Tests must not hit the real network.

## 6. Documentation workflow (every task)
1. Before starting, read `../agent.md` → this file → `context.md` → `progress.md`.
2. After finishing:
   - Update [progress.md](progress.md): tick the task, add a dated log entry with files touched and test results.
   - Add a one-line summary to [../progress.md](../progress.md) if a phase or milestone changed.
   - For any new or changed technical choice, add or update a `D-xxx` entry in [../decision.md](../decision.md).
   - Update [../tracker.md](../tracker.md) to map the task ↔ decisions ↔ files ↔ gaps.
   - If you learned a new fact about the API or project, update the relevant `context.md`.
3. Keep docs short and factual. Don't duplicate content across files; link instead.
