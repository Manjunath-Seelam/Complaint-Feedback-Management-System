# System Design Document — Complaint & Feedback Management System

**Student:** Seelam Manjunath Reddy (`CGH4461`)  
**Batch:** PFS-69  
**Application Type:** Console-based Python application (standard library only)

---

## 1. Final Folder Structure

```text
complaint_feedback_system/
├── main.py
├── models.py
├── validators.py
├── storage.py
├── users.py
├── complaints.py
├── feedback.py
├── reports.py
├── README.md
├── data/                   # Created automatically on first run
│   ├── users.json
│   ├── complaints.json
│   └── feedback.json
├── docs/
│   ├── DESIGN.md
│   └── PRESENTATION_OUTLINE.md
└── tests/
    └── test_system.py
```

---

## 2. Entity Descriptions and Attributes

### 2.1 `User` (`models.py`)
Represents a registered customer/user.
- `user_id` (`str`): Unique identifier matching `^USR\d{3,}$` (e.g., `USR001`).
- `name` (`str`): Non-empty full name (at least 2 characters, contains letters).
- `email` (`str`): Validated lowercase email address.
- `mobile` (`str`): 10-digit Indian mobile number starting with `6`–`9`.

### 2.2 `Complaint` (`models.py`)
Represents a complaint raised by an existing user.
- `complaint_id` (`str`): Unique identifier matching `^CMP\d{3,}$` (e.g., `CMP001`).
- `user_id` (`str`): Foreign reference to an existing `User.user_id` (validated against existing users when created).
- `subject` (`str`): Non-empty short title of the issue.
- `description` (`str`): Non-empty detailed description.
- `category` (`str`): One of `Billing`, `Technical`, `Service`, `Product`, `Delivery`, `Other`.
- `priority` (`str`): One of `Low`, `Medium`, `High`, `Critical`.
- `date` (`str`): Creation timestamp (`YYYY-MM-DD HH:MM:SS`).
- `status` (`str`): Lifecycle state; automatically initialized to `"Open"`.
- `resolution` (`str`): Resolution text (defaults to `""`; required before closing).
- `assigned_to` (`str`): Assigned staff/handler name string (defaults to `""`).

### 2.3 `Feedback` (`models.py`)
Represents user feedback and rating.
- `feedback_id` (`str`): Unique identifier matching `^FDB\d{3,}$` (e.g., `FDB001`).
- `user_id` (`str`): Foreign reference to an existing `User.user_id` (validated against existing users when submitted).
- `rating` (`int`): Integer from `1` to `5`.
- `comments` (`str`): Non-empty feedback comments.
- `date` (`str`): Submission timestamp (`YYYY-MM-DD HH:MM:SS`).

---

## 3. Class and Module Responsibilities

| Module | Class / Functions | Responsibility |
|---|---|---|
| `models.py` | `User`, `Complaint`, `Feedback`, constants | Hold entity state, serialize (`to_dict`) / deserialize (`from_dict`), and enforce `Complaint` lifecycle rules (`assign`, `add_resolution`, `update_status`, `close`). |
| `validators.py` | Validation & ID helper functions | Validate non-empty strings, names, emails, Indian mobile numbers, ID formats, allowed choices, ratings (`1–5`), and generate next sequential IDs (`generate_next_id`). |
| `storage.py` | `StorageError`, `ensure_directory`, `load_records`, `save_records` | Safely read/write JSON files, auto-initialize missing files, warn on empty files, reject malformed JSON without overwriting, and write atomically via `.tmp` + `os.replace`. |
| `users.py` | `register_user`, `view_users`, `find_user_by_id`, `require_user_by_id`, `search_users`, `update_user` | User CRUD/search operations with persistence-before-commit safety. |
| `complaints.py` | `create_complaint`, `view_complaints`, `find_complaint_by_id`, `require_complaint_by_id`, `search_complaints`, `assign_complaint`, `update_complaint_status`, `add_complaint_resolution`, `close_complaint` | Complaint lifecycle operations, user existence checks, and safe persistence. |
| `feedback.py` | `submit_feedback`, `view_feedback`, `find_feedback_by_id`, `require_feedback_by_id`, `search_feedback` | Feedback submission, lookup, and search with user validation. |
| `reports.py` | `get_open_complaints`, `get_closed_complaints`, `get_pending_complaints`, `get_unresolved_complaints`, `get_status_counts`, `get_category_wise_complaints`, `get_priority_wise_complaints`, `get_average_feedback_rating` | Pure reporting calculations over in-memory lists. |
| `main.py` | `run_app`, menu handlers, display helpers | Console UI, numbered menus, input prompts, confirmations, and localized error messages. |

---

## 4. Entity Relationships

- **User → Complaint (One-to-Many):** One user can have zero, one, or many complaints linked through `Complaint.user_id`. When a new complaint is created, its `user_id` must match an existing user.
- **User → Feedback (One-to-Many):** One user can submit zero, one, or many feedback entries linked through `Feedback.user_id`. When new feedback is submitted, its `user_id` must match an existing user.

Note: These relationships are checked during application operations. Existing JSON records are not currently cross-validated against the users file during loading.

## 5. Menu and Application Flow

1. Startup (`run_app`): resolves data directory, ensures JSON files exist, loads `users`, `complaints`, and `feedback_list` via `load_all_data`. If any JSON file is malformed (`StorageError`), prints a clear error and exits without overwriting data.
2. Main Menu Loop:
   - `1` → User Management (`Register`, `View All`, `View by ID`, `Search`, `Update`, `0` Back)
   - `2` → Complaint Management (`Create`, `View All`, `View by ID`, `Search`, `Assign`, `Update Status`, `Add Resolution`, `Close`, `0` Back)
   - `3` → Feedback Management (`Submit`, `View All`, `View by ID`, `Search`, `0` Back)
   - `4` → Reports (`Open`, `Closed`, `Pending`, `Category-wise`, `Priority-wise`, `Average Feedback Rating`, `0` Back)
   - `0` → Graceful exit
3. Data flow per write action:
   `Console Input → Format/Business Validation → Copy/Create Object → Atomic JSON Save (storage.py) → Commit In-Memory List → Display Result`.

---

## 6. Status Lifecycle, Priority, and Category Choices

- **Categories:** `Billing`, `Technical`, `Service`, `Product`, `Delivery`, `Other`
- **Priorities:** `Low`, `Medium`, `High`, `Critical`
- **Statuses & Allowed Transitions:**
  - `Open` (initial) → `In Progress`, `Pending`, `Resolved`, `Closed` (only if resolution exists)
  - `In Progress` → `Pending`, `Resolved`, `Closed` (only if resolution exists)
  - `Pending` → `In Progress`, `Resolved`, `Closed` (only if resolution exists)
  - `Resolved` → `In Progress`, `Closed` (only if resolution exists)
  - `Closed` → *(terminal state — no updates, assignments, resolution edits, or reopening allowed)*

---

## 7. Validation Rules

| Field | Rule / Regex | Error Behavior |
|---|---|---|
| User ID | `^USR\d{3,}$` (case-insensitive input normalized to uppercase) | Raises `ValueError` with expected example `USR001` |
| Complaint ID | `^CMP\d{3,}$` | Raises `ValueError` with expected example `CMP001` |
| Feedback ID | `^FDB\d{3,}$` | Raises `ValueError` with expected example `FDB001` |
| Name / Handler | Non-empty, `>= 2` chars, not digits-only, contains `[A-Za-z]` | Raises `ValueError` |
| Email | `^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$` and no `..` | Raises `ValueError` |
| Mobile | `^[6-9]\d{9}$` (10-digit Indian mobile number) | Raises `ValueError` |
| Subject / Description / Comments / Resolution | Non-empty after `.strip()` | Raises `ValueError` |
| Category / Priority / Status | Must match defined tuple (case-insensitive) | Raises `ValueError` listing allowed options |
| Rating | Whole integer (`int`, non-bool) in `1..5` | Raises `ValueError` |

Note: These validation rules apply to records submitted through the application. When existing JSON records are loaded, the application checks their structure and required fields, but does not reapply every business validation rule or cross-file relationship check.

---

## 8. Persistence Format

Three JSON files stored in `complaint_feedback_system/data/`:
- `users.json`: JSON array of user objects.
- `complaints.json`: JSON array of complaint objects.
- `feedback.json`: JSON array of feedback objects.

Example `complaints.json` entry:
```json
[
  {
    "complaint_id": "CMP001",
    "user_id": "USR001",
    "subject": "Double charge on invoice",
    "description": "Charged twice on monthly bill.",
    "category": "Billing",
    "priority": "High",
    "date": "2026-12-03 14:47:03",
    "status": "Closed",
    "resolution": "Refund initiated for duplicate charge.",
    "assigned_to": "Karthik Nair"
  }
]
```

---

## 9. Error-Handling Approach

- **Expected validation/business rule errors** raise `ValueError` in `validators.py`, `models.py`, `users.py`, `complaints.py`, or `feedback.py` and are caught per menu action in `main.py`.
- **File I/O and JSON parsing/serialization errors** raise `StorageError` in `storage.py`.
- **Atomic writes (`*.tmp` + `os.replace`)** plus persisting before mutating in-memory objects help reduce the risk of partial corruption on failed saves, though they do not guarantee protection against every possible OS or hardware failure.
- **No blanket `try/except` swallowing** around the whole application; `KeyboardInterrupt` / `EOFError` are caught cleanly at the menu loop for graceful exit.

---

## 10. Important Design Decisions and Limitations

- **Assigned handler is a name string (`assigned_to`)**, not a separate Staff user account, matching the scope of the trainer's requirements.
- **Closed complaints are strictly immutable** (cannot be reopened or modified once closed).
- **No user deletion** is included because the requirements specify register, view, search, and update; deleting users could orphan complaint/feedback references.
- **Single-process local console storage**: concurrent edits from two running terminal instances at the exact same time are not locked.
