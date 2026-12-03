# Complaint & Feedback Management System

**Student:** Seelam Manjunath Reddy  
**Student ID:** CGH4461  
**Batch:** PFS-69  
**Project Type:** Individual, Console-Based Python Application

---

## 1. Problem Statement

An organization needs a structured system where customers/users can be registered, complaints can be logged and tracked from creation through assignment and resolution until closure, user feedback with ratings can be collected, and summary reports can be generated—all with reliable persistent storage across restarts.

## 2. Objective

Build a clean, beginner-readable, menu-driven console Python application using only the Python standard library and JSON file persistence that enforces data validation, business rules, and safe error handling.

## 3. Implemented Features

### User Management (`users.py`)
- Register user (auto-generated sequential ID like `USR001` or validated custom ID).
- View all users.
- View a user by ID.
- Search users (case-insensitive substring match across ID, name, email, mobile).
- Update user details (name, email, mobile; press Enter in CLI to keep existing values).

### Complaint Management (`complaints.py`)
- Create complaint for an existing user (automatically starts with `Open` status and current timestamp).
- View all complaints.
- View a complaint by ID.
- Search complaints (across ID, user ID, subject, description, category, priority, status, handler).
- Assign complaint to a staff member/handler (`assigned_to` field).
- Update complaint status following allowed transitions.
- Add resolution notes to an active complaint.
- Close complaint (requires a non-empty resolution and `y/n` confirmation in the menu).

### Feedback Management (`feedback.py`)
- Submit feedback linked to an existing user with rating (`1–5`) and comments.
- View all feedback.
- View feedback by ID.
- Search feedback (across ID, user ID, rating, comments).

### Reports (`reports.py`)
- Open complaints (count and list).
- Closed complaints (count and list).
- Pending complaints (count and list of `Pending` status complaints plus full unresolved breakdown).
- Category-wise complaints count.
- Priority-wise complaints count.
- Average feedback rating (safely handles zero-feedback state).

## 4. Technologies Used

- **Language:** Python (tested on Python 3.14.4; written with Python 3.11+ compatible syntax)
- **Standard Library Modules Only:** `json`, `os`, `re`, `datetime`, `unittest` (plus `io`, `sys`, `tempfile`, `contextlib`, `unittest.mock` in tests)
- **Storage:** Local JSON files (`users.json`, `complaints.json`, `feedback.json`)
- **Explicitly Excluded:** No Flask, HTML, CSS, JavaScript, MySQL, SQLite, GUI, or third-party packages.

## 5. Python Concepts Actually Used

- Variables, strings, integers, floats, booleans, lists, dictionaries, tuples, and sets
- Conditional statements (`if`, `elif`, `else`) and loops (`while`, `for`)
- Functions with parameters, default arguments, and return values
- Modular multi-file imports
- OOP classes (`User`, `Complaint`, `Feedback`), constructors (`__init__`), instance methods, and `@classmethod` (`from_dict`)
- Specific exception handling (`ValueError`, `StorageError`, `OSError`, `json.JSONDecodeError`, `KeyboardInterrupt`, `EOFError`)
- File handling (`open()` with `with` context managers, `os.makedirs`, `os.replace`) and JSON (`json.loads`, `json.dumps`)
- Regular expressions (`re.fullmatch`, `re.search`)
- Date/time formatting (`datetime.now().strftime`)
- Automated testing with `unittest`

## 6. Project Structure

```text
complaint_feedback_system/
├── main.py                     # Application entry point and console menus
├── models.py                   # User, Complaint, Feedback classes and constants
├── validators.py               # Regex/format validation and sequential ID generation
├── storage.py                  # Safe JSON loading and atomic file saving
├── users.py                    # User operations (register, view, search, update)
├── complaints.py               # Complaint lifecycle operations
├── feedback.py                 # Feedback submission, view, and search
├── reports.py                  # Complaint and feedback report calculations
├── data/                       # Created automatically on first run
│   ├── users.json
│   ├── complaints.json
│   └── feedback.json
├── docs/
│   ├── DESIGN.md               # Architecture, entities, lifecycle, and rules
│   └── PRESENTATION_OUTLINE.md # 12-slide PPT outline
├── tests/
│   └── test_system.py          # 20 automated unit and CLI integration tests
└── README.md                   # This file
```

## 7. Classes, Attributes, Methods, and Responsibilities

- **`User` (`models.py`):**
  - Attributes: `user_id`, `name`, `email`, `mobile`
  - Methods: `to_dict()`, `from_dict(data)`
- **`Complaint` (`models.py`):**
  - Attributes: `complaint_id`, `user_id`, `subject`, `description`, `category`, `priority`, `date`, `status`, `resolution`, `assigned_to`
  - Methods: `is_closed()`, `assign(handler_name)`, `add_resolution(resolution_text)`, `update_status(new_status)`, `close(resolution_text=None)`, `to_dict()`, `from_dict(data)`
- **`Feedback` (`models.py`):**
  - Attributes: `feedback_id`, `user_id`, `rating`, `comments`, `date`
  - Methods: `to_dict()`, `from_dict(data)`
- **`StorageError` (`storage.py`):** Custom exception raised on file I/O or malformed JSON errors.

## 8. Relationships Between Entities

- **User → Complaint (1-to-Many):** Each newly created complaint stores a `user_id` that must match an existing `User`.
- **User → Feedback (1-to-Many):** Each newly submitted feedback record stores a `user_id` that must match an existing `User`.

Note: These relationships are validated during application operations. Existing JSON records are not currently cross-validated against the users file during loading.

## 9. Application Workflow

1. Launch `python main.py`.
2. `run_app()` loads `data/users.json`, `data/complaints.json`, and `data/feedback.json` (creating `data/` and empty `[]` files if missing).
3. User navigates the Main Menu (`1` User Management, `2` Complaint Management, `3` Feedback Management, `4` Reports, `0` Exit).
4. Every write operation validates inputs, enforces business rules, saves to a `.tmp` file, atomically replaces the target JSON file via `os.replace()`, and only then commits the change to the in-memory list.

## 10. Validation Rules

- **User ID:** `^USR\d{3,}$` (e.g., `USR001`)
- **Complaint ID:** `^CMP\d{3,}$` (e.g., `CMP001`)
- **Feedback ID:** `^FDB\d{3,}$` (e.g., `FDB001`)
- **Name / Handler:** Non-empty, at least 2 characters, must contain letters (not digits-only).
- **Email:** `^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$` and must not contain `..`.
- **Mobile (Indian format):** `^[6-9]\d{9}$` — 10-digit number starting with `6`, `7`, `8`, or `9`.
- **Required text fields:** `subject`, `description`, `comments`, `resolution`, and search queries cannot be blank or whitespace-only.
- **Category:** `Billing`, `Technical`, `Service`, `Product`, `Delivery`, `Other`
- **Priority:** `Low`, `Medium`, `High`, `Critical`
- **Status:** `Open`, `In Progress`, `Pending`, `Resolved`, `Closed`
- **Rating:** Whole integer from `1` to `5`.

Note: These validation rules apply to records submitted through the application. JSON loading currently checks record structure and required fields, but does not enforce every business validation rule on previously stored records.

## 11. Exception Handling

- Validation and business-rule failures raise `ValueError`, caught inside each menu handler in `main.py` to print a clear `Error: ...` message without crashing.
- File I/O, JSON decode, and malformed-record errors raise `StorageError` in `storage.py`.
- `KeyboardInterrupt` and `EOFError` are handled cleanly in `run_app()` for a safe exit.

## 12. JSON File Handling and Persistence

- Records are stored as JSON arrays of objects in `data/users.json`, `data/complaints.json`, and `data/feedback.json`.
- Missing files are initialized to `[]`.
- Empty (0-byte or whitespace) files return `[]` with a console notice.
- Malformed JSON files raise `StorageError` at startup so existing data is never silently overwritten.
- `save_records()` writes to `<file>.tmp` and calls `os.replace()` so failed writes never corrupt existing data.

## 13. Business Rules

1. User, Complaint, and Feedback IDs are unique and remain unique across restarts.
2. Every complaint and feedback entry must belong to an existing user (enforced when creating new complaints and submitting new feedback; existing JSON files are not cross-validated on load).
3. Every new complaint starts automatically in `"Open"` status.
4. Valid status transitions:
   - `Open` → `In Progress`, `Pending`, `Resolved`, `Closed`
   - `In Progress` → `Pending`, `Resolved`, `Closed`
   - `Pending` → `In Progress`, `Resolved`, `Closed`
   - `Resolved` → `In Progress`, `Closed`
   - `Closed` → *(none)*
5. A complaint cannot be closed without a non-empty resolution.
6. Closed complaints cannot be reassigned, edited, given new resolutions, or reopened.
7. Ratings must be between `1` and `5`.

## 14. Search and Filter Behavior

- Case-insensitive substring search across key fields for users, complaints, and feedback.
- Empty search queries are rejected with a clear error message.
- Searches with no matches print a friendly `"No matching ... found."` message instead of crashing.

## 15. Reports

- **Open Complaints:** Lists all complaints with `status == "Open"`.
- **Closed Complaints:** Lists all complaints with `status == "Closed"`.
- **Pending Complaints:** Lists all complaints with `status == "Pending"`, plus an unresolved summary breakdown across `Open`, `In Progress`, `Pending`, and `Resolved`.
- **Category-wise Complaints:** Shows complaint counts for every defined category.
- **Priority-wise Complaints:** Shows complaint counts for every defined priority.
- **Average Feedback Rating:** Computes average rating rounded to 2 decimal places and handles 0 feedback records cleanly.

## 16. Setup, Requirements, and Run Instructions

- **Required Python version:** Python 3.11 or higher (tested on Python 3.14.4).
- **Dependencies:** None (Python standard library only).
- **Starting point:** `main.py`

Run the application from inside `complaint_feedback_system/`:
```powershell
python main.py
```

Run the automated test suite from inside `complaint_feedback_system/`:
```powershell
python -m unittest discover -s tests -v
```

## 17. Data-File Behavior

On first launch, `main.py` automatically creates `data/` and initializes `users.json`, `complaints.json`, and `feedback.json` as `[]`. All changes persist immediately on each successful operation and reload on the next launch. Sequential ID generation scans loaded IDs so IDs never reset to `001` after restart.

## 18. Test Cases and Actual Test Results

Test suite location: [tests/test_system.py](tests/test_system.py)

Command executed:
```powershell
python -m unittest discover -s tests -v
```

Observed result: **20 tests run, 20 passed, 0 failed (`OK`)**, covering:
- Valid user registration, ID lookup, update, and search
- Rejecting empty name, invalid email, invalid Indian mobile, and duplicate user ID
- Creating complaint for existing user with initial `Open` status; rejecting missing user, empty subject/description, invalid category/priority
- Complaint assignment, valid status transitions, invalid backward/unknown status transitions, adding resolution, rejecting close without resolution, closing, and rejecting updates to closed complaints
- Feedback submission, lookup, search, missing user rejection, out-of-range/invalid rating rejection, and blank comment rejection
- Open/closed/pending/category/priority reports and average feedback rating (including 0-feedback case)
- Persistence across restart, unique ID continuation after restart, first-run empty directory, empty JSON file notice, malformed JSON protection, failed-save rollback preservation, invalid CLI menu handling, and end-to-end CLI workflow

## 19. Illustrative Application Output

> Note: The snippet below is illustrative (intermediate prompts are abbreviated with `...`).

```text
============================================================
       Complaint & Feedback Management System (Console)
============================================================

=== Main Menu ===
1. User Management
2. Complaint Management
3. Feedback Management
4. Reports
0. Exit
...
User registered successfully with ID: USR001
...
Complaint created successfully with ID: CMP001 (Status: Open)
Complaint CMP001 assigned to 'Karthik Nair'.
Complaint CMP001 status updated to 'In Progress'.
Resolution saved for complaint CMP001.
Complaint CMP001 has been closed.
Feedback submitted successfully with ID: FDB001

--- Closed Complaints (1) ---
------------------------------------------------------------
Complaint ID : CMP001
User ID      : USR001
Subject      : Double charge on invoice
Description  : Charged twice on monthly bill.
Category     : Billing
Priority     : High
Status       : Closed
Assigned To  : Karthik Nair
Created Date : 2026-12-03 14:47:03
Resolution   : Refund initiated for duplicate charge.

--- Average Feedback Rating ---
Total feedback records : 1
Average rating         : 5.0 / 5
Thank you for using the Complaint & Feedback Management System. Goodbye!
```

## 20. AI Assistance Disclosure & Student Responsibilities

- **AI Assistance Disclosure:** This project implementation, test suite, and documentation were created with AI assistance based on the student's approved course scope and trainer guidelines.
- **Student Responsibilities:** Seelam Manjunath Reddy (`CGH4461`, Batch `PFS-69`) is responsible for reviewing every file, running the application and tests personally, understanding all classes, functions, regex patterns, persistence, and business rules, practicing live modifications, and presenting and defending the project during the viva/evaluation.
