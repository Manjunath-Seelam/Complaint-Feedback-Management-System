# Presentation Outline (12 Slides) — Complaint & Feedback Management System

> Note: No fake screenshots are included. Before presenting, run `python main.py` in `complaint_feedback_system/` and capture real terminal screenshots of the screens listed under Slide 10.

---

## Slide 1: Title & Student Details
- **Title:** Complaint & Feedback Management System (Console Application)
- **Student Name:** Seelam Manjunath Reddy
- **Student ID:** CGH4461
- **Batch:** PFS-69
- **Project Type:** Individual Python Console Project

## Slide 2: Problem Statement
- Organizations need a structured, reliable way to record user complaints and feedback, track complaint progress from creation to resolution, and summarize metrics.
- Manual tracking causes lost records, duplicate IDs, inconsistent statuses, and missing resolution notes.

## Slide 3: Objectives
- Manage registered users (register, view, search, update).
- Manage the full complaint lifecycle (create, view, search, assign, update status, resolve, close).
- Collect and search user feedback with 1–5 ratings.
- Generate complaint and average-rating reports.
- Persist all records safely in JSON files across restarts.

## Slide 4: Implemented Features
- **User Management:** Auto/custom `USRxxx` IDs, view all / by ID, keyword search, partial/full updates.
- **Complaint Management:** `CMPxxx` IDs, automatic `Open` initial status, handler assignment, controlled status transitions, mandatory resolution before closing.
- **Feedback Management:** `FDBxxx` IDs, 1–5 rating, comments, view & search.
- **Reports:** Open, Closed, Pending (+ unresolved breakdown), Category-wise, Priority-wise, Average Feedback Rating.

## Slide 5: Technology & Python Concepts Used
- **Language & Stack:** Python 3 standard library only (`json`, `os`, `re`, `datetime`, `unittest`).
- **Concepts Used:** Variables, loops, conditions, lists, dictionaries, tuples, sets, functions, modules, OOP classes (`User`, `Complaint`, `Feedback`), encapsulation of lifecycle rules, exception handling, file I/O, regex, and unit testing.
- **Excluded by Rule:** No Flask, HTML/CSS/JS, SQL/MySQL, GUI, or external libraries.

## Slide 6: Project Structure & Design
- Show folder tree (`main.py`, `models.py`, `validators.py`, `storage.py`, `users.py`, `complaints.py`, `feedback.py`, `reports.py`, `README.md`, `docs/DESIGN.md`, `docs/PRESENTATION_OUTLINE.md`, `tests/test_system.py`, `data/`).
- Explain one-to-many relationships: `User` → `Complaint` and `User` → `Feedback` via `user_id`.

## Slide 7: Application Workflow
- Startup (`load_all_data`) → Main Menu (`1` Users, `2` Complaints, `3` Feedback, `4` Reports, `0` Exit).
- Data flow: `Input → Regex/Choice Validation → Business Rule Check → Atomic JSON Save → Memory Commit → Console Output`.

## Slide 8: Business Rules & Validation
- Unique IDs (`USR001`, `CMP001`, `FDB001`) checked with regex and preserved across restarts.
- Complaints and feedback require an existing `user_id`.
- Status lifecycle:
  - `Open` → `In Progress`, `Pending`, `Resolved`, or `Closed`
  - `In Progress` → `Pending`, `Resolved`, or `Closed`
  - `Pending` → `In Progress`, `Resolved`, or `Closed`
  - `Resolved` → `In Progress` or `Closed`
  - `Closed` → no further transitions allowed
- Closed complaints cannot be edited, assigned, or reopened; closing requires a non-empty resolution and user confirmation.
- Regex validation for email and 10-digit Indian mobile (`^[6-9]\d{9}$`); rating strictly `1–5`.

## Slide 9: Exception Handling & JSON Persistence
- `ValueError` for invalid inputs/business rule violations; `StorageError` for JSON/file errors.
- Missing files auto-created; empty files safely handled with a notice; malformed JSON halts startup safely without overwriting data.
- Saving writes JSON to a temporary `.tmp` file and uses `os.replace()` to reduce partial-write risks and help preserve existing data if a save fails (without guaranteeing protection against every possible failure mode).

## Slide 10: Testing & Real Sample Outputs
- **Automated Tests:** 20 `unittest` cases covering valid and invalid inputs, boundary conditions, persistence/restart, malformed JSON, failed-save handling, and CLI behavior — all 20 passing (`OK`).
- **Recommended Real Screenshots to Capture:**
  1. Main Menu + User Registration (`USR001`).
  2. Creating Complaint (`CMP001`) with numbered Category/Priority prompts.
  3. Status Transition, Adding Resolution, and Closing with `y/n` confirmation.
  4. Validation error demo (invalid mobile/email or updating a closed complaint).
  5. Reports screen + Terminal running `python -m unittest discover -s tests -v`.

## Slide 11: Challenges & Learning
- Designing safe JSON writes so failed saves do not corrupt memory or disk.
- Enforcing strict status transitions and preventing edits to closed complaints cleanly inside `Complaint` methods.
- Writing clear, beginner-understandable regex and modularizing responsibilities across small Python files.
- Honest note: AI assistance was used during implementation and documentation; all modules were verified with automated and CLI tests, while the student's full code review and viva preparation remain in progress.

## Slide 12: Conclusion
- A standard-library Python console application implementing user management, complaint tracking, feedback collection, JSON persistence, and reporting.
- The implementation has passed its current automated and manual functional tests. Final presentation readiness depends on completing code review and viva preparation.
