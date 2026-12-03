# Tracker

> Cross-reference index linking **tasks ↔ screens ↔ decisions ↔ gaps ↔ files**. This file holds no detail itself; follow the links.
> Tasks: [Mehr_Flutter_App/progress.md](Mehr_Flutter_App/progress.md) · Screens and design: [Mehr_Flutter_App/ui_plan.md](Mehr_Flutter_App/ui_plan.md) · Decisions: [decision.md](decision.md) · Gaps: [context.md §3.4](context.md#34-known-backend-gaps-owned-by-the-backend-team-frontend-does-not-fix-them) · Milestones: [progress.md](progress.md)

## ID conventions
| Prefix | Meaning | Defined in |
|---|---|---|
| `D-xxx` | Decision | decision.md |
| `P0-n`, `A-n` … `E-n` | Frontend task (P0 = docs/plan; A to E = build batches) | Mehr_Flutter_App/progress.md |
| `S#` | Screen number (1–27) from the PDF | Mehr_Flutter_App/ui_plan.md §6 |
| `M-xx` | Milestone | progress.md |
| `G-xx` | Backend/AI gap the frontend depends on | context.md §3.4 |

## Task → decisions / gaps / files
| Task | Status | Decisions | Gaps | Main files |
|---|---|---|---|---|
| P0-1 Repo analysis | ✅ | D-001 | G-01 to G-08 found | `context.md`, `Mehr_Flutter_App/context.md` |
| P0-2 Docs system | ✅ | D-002 | n/a | docs listed in D-002 |
| P0-3 Branch + CLAUDE.md + toolchain | ✅ | D-015 D-016 D-018 | n/a | `CLAUDE.md` |
| P0-4 UI plan | ✅ | D-019 to D-026 | n/a | `Mehr_Flutter_App/ui_plan.md` |
| A-1 Flutter upgrade | ✅ | D-015 D-017 | n/a | toolchain, `pubspec.lock` |
| A-2 Dependencies | ✅ | D-004 D-005 D-006 D-007 D-026 | n/a | `pubspec.yaml` |
| A-3 Structure/bootstrap | ✅ | D-003 D-013 | n/a | `lib/main.dart`, `lib/app/` |
| A-4 Font + tokens + theme | ✅ | D-019 | n/a | `lib/app/theme/`, `assets/fonts/` |
| A-5 Icons + images | ✅ | D-024 D-025 | n/a | `lib/core/widgets/app_image.dart`, `assets/images/` |
| A-6 Shared components | ✅ | D-013 D-019 | n/a | `lib/core/widgets/` |
| A-7 Dose strip | ✅ | D-019 | n/a | `lib/core/widgets/dose_strip/` |
| A-8 Responsive shell | ✅ | D-021 D-022 | n/a | `lib/core/widgets/layout/` |
| A-9 Router | ✅ | D-005 D-021 | n/a | `lib/app/routing/` |
| A-10 API client/storage | ✅ | D-006 D-007 D-009 | G-04 G-07 | `lib/core/network/`, `lib/core/storage/` |
| A-11 Demo mode | ✅ | D-023 | G-01 G-02 G-05 G-06 | `lib/features/*/data/demo_*` |
| A-12 Android manifest | ✅ | D-009 D-026 | n/a | `android/app/src/main/AndroidManifest.xml` |
| B-1..B-2 Login/Signup (S4 S5) | ✅ | D-007 D-019 | G-07 | `lib/features/auth/` |
| B-3 Dashboard (S7) | ✅ demo data | D-019 D-023 | G-01 | `lib/features/dashboard/` |
| B-4 Notifications (S8) | ✅ demo data | D-023 | none (no backend) | `lib/features/notifications/` |
| B-5..B-6 Scan + review (S9 S10) | ✅ demo reading | D-023 D-030 | G-01 G-05 | `lib/features/prescription/` |
| B-7..B-9 Calendar, reminder, confirm (S19–21) | ✅ demo data | D-023 D-032 D-034 | G-01 G-02 | `lib/features/schedule/`, `lib/features/reminders/` |
| R1 Redesign: theme, nav, components, Home | ✅ awaiting review | D-039 to D-043 | G-01 | `lib/app/theme/`, `lib/app/routing/`, `lib/core/widgets/layout/`, `lib/features/dashboard/` |
| R2 Redesign: Schedule, reminder, dose history | ⏳ | D-040 D-041 | G-02 | `lib/features/schedule/`, `lib/features/reminders/` |
| R3 Redesign: Scan, review | ⏳ | D-044 | G-05 | `lib/features/prescription/` |
| R4 Redesign: auth, notifications, profile | ⏳ | D-044 | n/a | `lib/features/{auth,notifications,profile}/` |
| C-* Splash/onboarding/role/profile/history (S1–3, S6, S11–12) | ⏳ (S6 minimal done, D-031) | D-021 D-025 | G-01 | `lib/features/onboarding/`, `auth/`, `profile/`, `prescription/` |
| D-* Recognition, meds, adherence (S13–18, S22) | ⏳ / ⛔ | D-023 D-026 | G-01 G-02 G-05 | `lib/features/medicines/`, `schedule/`, `adherence/` |
| E-* Caregiver (S23–27) | ⛔ demo only | D-021 D-023 | G-06 | `lib/features/caregiver/` |

## Decision → where it applies
| Decision | Status | Tasks |
|---|---|---|
| D-001 Frontend-only scope | Accepted | all |
| D-002 Docs system | Accepted | every task (doc updates) |
| D-003 Architecture | Accepted | A-3, all features |
| D-004 Riverpod | Proposed | A-2, B to E |
| D-005 go_router | Proposed | A-9 |
| D-006 dio ApiClient | Proposed | A-10 |
| D-007 Session handling | Proposed | A-10, B-1, B-2, C-4 |
| D-008 Hand-written models | Proposed | all data layers |
| D-009 Base URL config | Proposed | A-10, A-12 |
| D-010 Targets: mobile/tablet/web | Accepted (revised) | A-8, A-10 |
| D-011 Design system (old) | Superseded by D-019 | n/a |
| D-012 Testing | Proposed | A-13 and each batch's test task |
| D-013 Code size rules | Accepted | all |
| D-014 patient_id | Open | B-3, B-6, B-7, C-5, D-5 |
| D-015 Flutter upgrade mandatory | Accepted (Claude runs it) | A-1 |
| D-016 Branch `feature/mehr-frontend` | Accepted | all commits/merges |
| D-017 No code until go-ahead | Accepted | Batch A start |
| D-018 CLAUDE.md → agent.md | Accepted | P0-3 |
| D-019 Visual design system | Superseded in part by D-039 D-041 D-043 | A-4 to A-8 |
| D-020 27 screens, spec-8 first | Accepted | batch order |
| D-021 Navigation | Caregiver tabs only; patient tabs by D-040 | A-8, A-9, E-* |
| D-022 Responsive breakpoints | Accepted | A-8, every screen |
| D-023 Demo data mode | Accepted | A-11, demo-sourced screens |
| D-024 Icons | Accepted | A-5, all screens |
| D-025 Images + alt text | Accepted | A-5, C-2, B-6, D-3 |
| D-026 Camera/gallery (old) | Superseded by D-030 | n/a |
| D-027 `material_ui` import | Accepted | all widget code |
| D-028 Plugins added with their screen | Accepted | B-5 |
| D-029 Dev component gallery | Accepted | A-6, design review |
| D-030 System camera via image_picker | Accepted | B-5, D-1 |
| D-031 Minimal profile in B | Accepted | C-4 |
| D-032 Meds tab → calendar until D | Superseded by D-040 | n/a |
| D-033 Accessibility rules | Accepted | every screen |
| D-034 Close fallback | Accepted | B-4, B-8 |
| D-035 Inter + compact scale | Sizes superseded by D-041 | B-redesign |
| D-036 Consistent navigation | Accepted | every screen |
| D-037 Demo tag | Superseded by D-042 | n/a |
| D-038 Task-first Home | Superseded by D-043 | n/a |
| D-039 Teal palette | Accepted | R1, all screens |
| D-040 Four patient tabs | Accepted | R1, C-*, D-* |
| D-041 Type, sizes, AppScaffold/AppHeader | Accepted | R1, all screens |
| D-042 Sample data label | Accepted | R1, all demo screens |
| D-043 Home composition | Accepted | R1 |
| D-044 Redesign choices (system camera, role choice, reviewed batches) | Accepted | R1 to R4 |

## Gap → blocked tasks
| Gap | Blocks | Workaround |
|---|---|---|
| G-01 patient_id | B-3, B-6 (save), B-7, C-5, D-5 | Demo data + `currentPatientId()` seam (D-014, D-023) |
| G-02 verify/activate/status APIs | B-9, D-7, notifications | Demo/local state, labelled (D-023) |
| G-03 schedules unauthenticated | none (security) | Always send the token |
| G-04 no CORS | live API on web | Web uses demo mode (D-010) |
| G-05 AI not exposed | B-5/B-6 OCR, D-1, D-2 | Demo results, always "Not verified" |
| G-06 caregiver/profile APIs | Batch E | Demo data |
| G-07 no refresh token | none | Re-login on 401 (D-007) |
| G-08 secret in `.env.example` | none | Report to the backend owner |
