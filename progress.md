# Project Progress

> Project-wide milestone view. Frontend task detail: [Mehr_Flutter_App/progress.md](Mehr_Flutter_App/progress.md). Decisions: [decision.md](decision.md). Mapping: [tracker.md](tracker.md).

## Snapshot (2026-12-03)
| Area | State | Notes |
|---|---|---|
| Backend (Hamza) | 🟢 Core API working | Auth/JWT, RBAC, medicines (RxNorm), prescriptions, verification, schedules, reminders, Alembic, pytest. Gaps G-01 to G-08 |
| AI (Laiba) | 🟡 CLI prototype | ResNet50 + PaddleOCR + RapidFuzz hybrid recognition over 170 medicines. No API (G-05) |
| Dataset | 🟡 Research-grade | V12 spreadsheet, 170 records, RxCUIs are proposals and not clinically verified |
| Frontend (Mehr) | 🟡 Redesign in progress | Batches A and B done. UI redesign per the team brief: R1 (teal theme, 4 tabs, new Home) done and awaiting review; R2 to R4 next, then Batch C |
| Shared docs | ⚪ Empty | Root docs created by us cover the frontend view |

## Milestones
| ID | Milestone | Owner | Status |
|---|---|---|---|
| M-B1 | Backend core API | Backend | ✅ Done (per git history) |
| M-A1 | AI recognition prototype | AI | ✅ Done (CLI) |
| M-F0 | Frontend analysis + docs system | Frontend | ✅ Done 2026-12-03 |
| M-F0b | UI plan + design system (27 screens) | Frontend | ✅ Done 2026-12-03 |
| M-F1 | Batch A: foundation | Frontend | ✅ Done 2026-12-03 (analyze clean, 38 tests) |
| M-F2 | Batch B: 8 spec screens | Frontend | ✅ Done 2026-12-03 (75 tests). Demo data where G-01/G-02/G-05 apply |
| M-F2r | UI redesign (brief): R1 to R4 | Frontend | 🔄 R1 done 2026-12-03 (76 tests), awaiting review |
| M-F3 | Batch C: entry, profile, prescriptions | Frontend | ⏳ |
| M-F4 | Batch D: medicines, schedule, adherence | Frontend | ⏳ |
| M-F5 | Batch E: caregiver | Frontend | ⏳ Demo only (G-06) |
| M-F6 | Swap demo → live API as gaps close | Frontend | ⛔ Backend gaps |

## Requests to other teams
| Gap | Ask | To | Status |
|---|---|---|---|
| G-01 | Return `patient_id`/`caregiver_id` from `/auth/me` or add `/patients/me` | Backend | Not yet raised |
| G-02 | Endpoints: verify prescription/item, activate schedule, update reminder status | Backend | Not yet raised |
| G-03 | Add auth + ownership checks to `/schedules/*` | Backend | Not yet raised |
| G-04 | Add CORS middleware (for web) | Backend | Not yet raised |
| G-05 | Expose hybrid recognition as an upload endpoint | Backend + AI | Not yet raised |
| G-08 | Remove the real-looking password from `.env.example` | Backend | Not yet raised |

## Log
- **2026-12-03:** Repo cloned and switched to `feature/hamza-backend`. Full analysis done. Docs system created (M-F0).
- **2026-12-03:** Frontend branch `feature/mehr-frontend` created (merges into `feature/hamza-backend`). `CLAUDE.md` added. Flutter upgrade confirmed mandatory.
- **2026-12-03:** Team specs in `Mehr_Flutter_App/doc/` read. UI plan for 27 screens written (`Mehr_Flutter_App/ui_plan.md`). Decisions D-019 to D-026 recorded.
- **2026-12-03:** Flutter upgraded to 3.50.1. Batch A (frontend foundation) complete: design system, components, dose strip, responsive shell, router, API client.
- **2026-12-03:** Batch B (the 8 spec screens plus a minimal profile) complete. Login and signup use the live API; doses, notifications and prescription reading use labelled demo data until G-01, G-02 and G-05 are resolved.
- **2026-12-03:** The user rejected the first UI and supplied a redesign brief. Plan approved (D-039 to D-044). R1 is done: teal palette, four patient tabs, pinned header, and a Home built around one next-dose card. The backend and AI folders are untouched.
- **2026-12-03:** Frontend work (P0, Batch A, Batch B, R1) committed on `feature/mehr-frontend`, merged into `feature/hamza-backend` and pushed, at the user's request.
- **2026-12-03:** Added `README.md` at the root (whole project: setup, running backend, frontend and AI module) and rewrote `Mehr_Flutter_App/README.md` (running and developing the app).
