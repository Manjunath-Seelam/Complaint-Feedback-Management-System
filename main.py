"""Console entry point and menu navigation for the Complaint & Feedback Management System."""

import os

from complaints import (
    add_complaint_resolution,
    assign_complaint,
    close_complaint,
    create_complaint,
    require_complaint_by_id,
    search_complaints,
    update_complaint_status,
    view_complaints,
)
from feedback import (
    require_feedback_by_id,
    search_feedback,
    submit_feedback,
    view_feedback,
)
from models import (
    ALLOWED_STATUS_TRANSITIONS,
    CATEGORIES,
    MAX_RATING,
    MIN_RATING,
    PRIORITIES,
    Complaint,
    Feedback,
    User,
)
from reports import (
    get_average_feedback_rating,
    get_category_wise_complaints,
    get_closed_complaints,
    get_open_complaints,
    get_pending_complaints,
    get_priority_wise_complaints,
    get_status_counts,
    get_unresolved_complaints,
)
from storage import StorageError, load_records
from users import (
    register_user,
    require_user_by_id,
    search_users,
    update_user,
    view_users,
)
from validators import validate_choice


DEFAULT_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def get_data_paths(data_dir):
    """Return paths for the three JSON persistence files inside data_dir."""
    return {
        "users": os.path.join(data_dir, "users.json"),
        "complaints": os.path.join(data_dir, "complaints.json"),
        "feedback": os.path.join(data_dir, "feedback.json"),
    }


def load_all_data(paths):
    """Load users, complaints, and feedback from JSON files and print any notices."""
    users, user_notice = load_records(paths["users"], User)
    complaints, complaint_notice = load_records(paths["complaints"], Complaint)
    feedback_list, feedback_notice = load_records(paths["feedback"], Feedback)

    for notice in (user_notice, complaint_notice, feedback_notice):
        if notice:
            print(notice)

    return users, complaints, feedback_list


def prompt_choice_from_options(label, options):
    """Display numbered options and accept either an option number or option name."""
    print(f"\nAvailable {label} options:")
    for index, option in enumerate(options, start=1):
        print(f"  {index}. {option}")
    raw_value = input(f"Select {label} (enter 1-{len(options)} or name): ").strip()
    if raw_value.isdigit():
        number = int(raw_value)
        if 1 <= number <= len(options):
            return options[number - 1]
        raise ValueError(f"Please select a number between 1 and {len(options)}.")
    return validate_choice(raw_value, options, label)


def prompt_confirmation(message):
    """Ask the user for y/n confirmation and return True only for y/yes."""
    answer = input(f"{message} (y/n): ").strip().lower()
    return answer in ("y", "yes")


def display_user(user):
    """Print a single User record in a readable format."""
    print(
        f"ID: {user.user_id} | Name: {user.name} | "
        f"Email: {user.email} | Mobile: {user.mobile}"
    )


def display_complaint(complaint):
    """Print a single Complaint record with full details."""
    assigned_text = complaint.assigned_to if complaint.assigned_to else "Unassigned"
    resolution_text = complaint.resolution if complaint.resolution else "None yet"
    print("-" * 60)
    print(f"Complaint ID : {complaint.complaint_id}")
    print(f"User ID      : {complaint.user_id}")
    print(f"Subject      : {complaint.subject}")
    print(f"Description  : {complaint.description}")
    print(f"Category     : {complaint.category}")
    print(f"Priority     : {complaint.priority}")
    print(f"Status       : {complaint.status}")
    print(f"Assigned To  : {assigned_text}")
    print(f"Created Date : {complaint.date}")
    print(f"Resolution   : {resolution_text}")


def display_feedback(item):
    """Print a single Feedback record in a readable format."""
    print("-" * 60)
    print(f"Feedback ID  : {item.feedback_id}")
    print(f"User ID      : {item.user_id}")
    print(f"Rating       : {item.rating}/{MAX_RATING}")
    print(f"Comments     : {item.comments}")
    print(f"Date         : {item.date}")


def handle_user_menu(users, paths):
    """Run the User Management submenu."""
    while True:
        print("\n=== User Management ===")
        print("1. Register User")
        print("2. View All Users")
        print("3. View User by ID")
        print("4. Search Users")
        print("5. Update User Details")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()
        if choice == "0":
            return

        try:
            if choice == "1":
                custom_id = input(
                    "Optional User ID (e.g., USR001, press Enter for auto-generated): "
                ).strip()
                name = input("Enter full name: ")
                email = input("Enter email (e.g., ananya.sharma@example.com): ")
                mobile = input(
                    "Enter 10-digit Indian mobile number (starts with 6-9, e.g., 9876543210): "
                )
                created = register_user(
                    users,
                    paths["users"],
                    name=name,
                    email=email,
                    mobile=mobile,
                    user_id=custom_id if custom_id else None,
                )
                print(f"User registered successfully with ID: {created.user_id}")

            elif choice == "2":
                all_users = view_users(users)
                if not all_users:
                    print("No users registered yet.")
                else:
                    print(f"\n--- Registered Users ({len(all_users)}) ---")
                    for user in all_users:
                        display_user(user)

            elif choice == "3":
                user_id = input("Enter User ID (e.g., USR001): ")
                user = require_user_by_id(users, user_id)
                print("\n--- User Details ---")
                display_user(user)

            elif choice == "4":
                query = input("Enter search keyword (ID, name, email, or mobile): ")
                matches = search_users(users, query)
                if not matches:
                    print("No matching users found.")
                else:
                    print(f"\n--- Matching Users ({len(matches)}) ---")
                    for user in matches:
                        display_user(user)

            elif choice == "5":
                user_id = input("Enter User ID to update (e.g., USR001): ")
                existing = require_user_by_id(users, user_id)
                print("Current details:")
                display_user(existing)
                print("Leave a field blank and press Enter to keep its current value.")
                raw_name = input("New name: ")
                raw_email = input("New email: ")
                raw_mobile = input("New 10-digit Indian mobile number: ")

                updated = update_user(
                    users,
                    paths["users"],
                    existing.user_id,
                    name=raw_name if raw_name != "" else None,
                    email=raw_email if raw_email != "" else None,
                    mobile=raw_mobile if raw_mobile != "" else None,
                )
                print("User details updated successfully:")
                display_user(updated)

            else:
                print("Invalid menu choice. Please enter a number from 0 to 5.")
        except (ValueError, StorageError) as exc:
            print(f"Error: {exc}")


def handle_complaint_menu(complaints, users, paths):
    """Run the Complaint Management submenu."""
    while True:
        print("\n=== Complaint Management ===")
        print("1. Create Complaint")
        print("2. View All Complaints")
        print("3. View Complaint by ID")
        print("4. Search Complaints")
        print("5. Assign Complaint")
        print("6. Update Complaint Status")
        print("7. Add Resolution")
        print("8. Close Complaint")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()
        if choice == "0":
            return

        try:
            if choice == "1":
                user_id = input("Enter existing User ID (e.g., USR001): ")
                require_user_by_id(users, user_id)
                custom_id = input(
                    "Optional Complaint ID (e.g., CMP001, press Enter for auto-generated): "
                ).strip()
                subject = input("Enter complaint subject: ")
                description = input("Enter complaint description: ")
                category = prompt_choice_from_options("Category", CATEGORIES)
                priority = prompt_choice_from_options("Priority", PRIORITIES)
                created = create_complaint(
                    complaints,
                    users,
                    paths["complaints"],
                    user_id=user_id,
                    subject=subject,
                    description=description,
                    category=category,
                    priority=priority,
                    complaint_id=custom_id if custom_id else None,
                )
                print(
                    f"Complaint created successfully with ID: {created.complaint_id} "
                    f"(Status: {created.status})"
                )

            elif choice == "2":
                all_complaints = view_complaints(complaints)
                if not all_complaints:
                    print("No complaints recorded yet.")
                else:
                    print(f"\n--- All Complaints ({len(all_complaints)}) ---")
                    for item in all_complaints:
                        display_complaint(item)

            elif choice == "3":
                complaint_id = input("Enter Complaint ID (e.g., CMP001): ")
                item = require_complaint_by_id(complaints, complaint_id)
                display_complaint(item)

            elif choice == "4":
                query = input(
                    "Enter search keyword (ID, User ID, subject, category, priority, status, handler): "
                )
                matches = search_complaints(complaints, query)
                if not matches:
                    print("No matching complaints found.")
                else:
                    print(f"\n--- Matching Complaints ({len(matches)}) ---")
                    for item in matches:
                        display_complaint(item)

            elif choice == "5":
                complaint_id = input("Enter Complaint ID to assign (e.g., CMP001): ")
                require_complaint_by_id(complaints, complaint_id)
                handler_name = input("Enter staff/handler name: ")
                updated = assign_complaint(
                    complaints, paths["complaints"], complaint_id, handler_name
                )
                print(
                    f"Complaint {updated.complaint_id} assigned to '{updated.assigned_to}'."
                )

            elif choice == "6":
                complaint_id = input("Enter Complaint ID to update (e.g., CMP001): ")
                existing = require_complaint_by_id(complaints, complaint_id)
                print(f"Current status: {existing.status}")
                allowed_next = ALLOWED_STATUS_TRANSITIONS.get(existing.status, ())
                if not allowed_next:
                    print("Closed complaints cannot be updated as active complaints.")
                    continue
                new_status = prompt_choice_from_options("Next Status", allowed_next)
                if new_status == "Closed" and not prompt_confirmation(
                    f"Confirm closing complaint {existing.complaint_id}?"
                ):
                    print("Status update cancelled.")
                    continue
                updated = update_complaint_status(
                    complaints, paths["complaints"], existing.complaint_id, new_status
                )
                print(
                    f"Complaint {updated.complaint_id} status updated to '{updated.status}'."
                )

            elif choice == "7":
                complaint_id = input("Enter Complaint ID (e.g., CMP001): ")
                require_complaint_by_id(complaints, complaint_id)
                resolution_text = input("Enter resolution details: ")
                updated = add_complaint_resolution(
                    complaints, paths["complaints"], complaint_id, resolution_text
                )
                print(f"Resolution saved for complaint {updated.complaint_id}.")

            elif choice == "8":
                complaint_id = input("Enter Complaint ID to close (e.g., CMP001): ")
                existing = require_complaint_by_id(complaints, complaint_id)
                if existing.is_closed():
                    print("Error: Complaint is already closed.")
                    continue
                resolution_text = None
                if not existing.resolution.strip():
                    print("A resolution is required before closing a complaint.")
                    resolution_text = input("Enter final resolution: ")
                if not prompt_confirmation(
                    f"Are you sure you want to close complaint {existing.complaint_id}? "
                    "Closed complaints cannot be edited later"
                ):
                    print("Close action cancelled.")
                    continue
                closed = close_complaint(
                    complaints,
                    paths["complaints"],
                    existing.complaint_id,
                    resolution_text=resolution_text,
                )
                print(f"Complaint {closed.complaint_id} has been closed.")

            else:
                print("Invalid menu choice. Please enter a number from 0 to 8.")
        except (ValueError, StorageError) as exc:
            print(f"Error: {exc}")


def handle_feedback_menu(feedback_list, users, paths):
    """Run the Feedback Management submenu."""
    while True:
        print("\n=== Feedback Management ===")
        print("1. Submit Feedback")
        print("2. View All Feedback")
        print("3. View Feedback by ID")
        print("4. Search Feedback")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()
        if choice == "0":
            return

        try:
            if choice == "1":
                user_id = input("Enter existing User ID (e.g., USR001): ")
                require_user_by_id(users, user_id)
                custom_id = input(
                    "Optional Feedback ID (e.g., FDB001, press Enter for auto-generated): "
                ).strip()
                rating = input(f"Enter rating ({MIN_RATING}-{MAX_RATING}): ")
                comments = input("Enter feedback comments: ")
                created = submit_feedback(
                    feedback_list,
                    users,
                    paths["feedback"],
                    user_id=user_id,
                    rating=rating,
                    comments=comments,
                    feedback_id=custom_id if custom_id else None,
                )
                print(f"Feedback submitted successfully with ID: {created.feedback_id}")

            elif choice == "2":
                all_feedback = view_feedback(feedback_list)
                if not all_feedback:
                    print("No feedback records yet.")
                else:
                    print(f"\n--- All Feedback ({len(all_feedback)}) ---")
                    for item in all_feedback:
                        display_feedback(item)

            elif choice == "3":
                feedback_id = input("Enter Feedback ID (e.g., FDB001): ")
                item = require_feedback_by_id(feedback_list, feedback_id)
                display_feedback(item)

            elif choice == "4":
                query = input("Enter search keyword (ID, User ID, rating, or comment text): ")
                matches = search_feedback(feedback_list, query)
                if not matches:
                    print("No matching feedback found.")
                else:
                    print(f"\n--- Matching Feedback ({len(matches)}) ---")
                    for item in matches:
                        display_feedback(item)

            else:
                print("Invalid menu choice. Please enter a number from 0 to 4.")
        except (ValueError, StorageError) as exc:
            print(f"Error: {exc}")


def handle_reports_menu(complaints, feedback_list):
    """Run the Reports submenu."""
    while True:
        print("\n=== Reports ===")
        print("1. Open Complaints")
        print("2. Closed Complaints")
        print("3. Pending Complaints")
        print("4. Category-wise Complaints")
        print("5. Priority-wise Complaints")
        print("6. Average Feedback Rating")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()
        if choice == "0":
            return

        if choice == "1":
            open_items = get_open_complaints(complaints)
            print(f"\n--- Open Complaints ({len(open_items)}) ---")
            if not open_items:
                print("No open complaints.")
            else:
                for item in open_items:
                    display_complaint(item)

        elif choice == "2":
            closed_items = get_closed_complaints(complaints)
            print(f"\n--- Closed Complaints ({len(closed_items)}) ---")
            if not closed_items:
                print("No closed complaints.")
            else:
                for item in closed_items:
                    display_complaint(item)

        elif choice == "3":
            pending_items = get_pending_complaints(complaints)
            unresolved_items = get_unresolved_complaints(complaints)
            status_counts = get_status_counts(complaints)
            print(f"\n--- Pending Status Complaints ({len(pending_items)}) ---")
            if not pending_items:
                print("No complaints currently in 'Pending' status.")
            else:
                for item in pending_items:
                    display_complaint(item)
            print(
                f"\nUnresolved (non-closed) summary: {len(unresolved_items)} total "
                f"(Open: {status_counts['Open']}, "
                f"In Progress: {status_counts['In Progress']}, "
                f"Pending: {status_counts['Pending']}, "
                f"Resolved: {status_counts['Resolved']})"
            )

        elif choice == "4":
            grouped = get_category_wise_complaints(complaints)
            print("\n--- Category-wise Complaints ---")
            for category, items in grouped.items():
                print(f"{category}: {len(items)}")

        elif choice == "5":
            grouped = get_priority_wise_complaints(complaints)
            print("\n--- Priority-wise Complaints ---")
            for priority, items in grouped.items():
                print(f"{priority}: {len(items)}")

        elif choice == "6":
            average, total_count = get_average_feedback_rating(feedback_list)
            print("\n--- Average Feedback Rating ---")
            if total_count == 0:
                print("No feedback submitted yet. Average rating: N/A (0 records)")
            else:
                print(f"Total feedback records : {total_count}")
                print(f"Average rating         : {average} / {MAX_RATING}")

        else:
            print("Invalid menu choice. Please enter a number from 0 to 6.")


def run_app(data_dir=None):
    """Initialize data files, display the main menu loop, and exit gracefully."""
    target_dir = data_dir if data_dir is not None else DEFAULT_DATA_DIR
    paths = get_data_paths(target_dir)

    print("============================================================")
    print("       Complaint & Feedback Management System (Console)     ")
    print("============================================================")

    try:
        users, complaints, feedback_list = load_all_data(paths)
    except StorageError as exc:
        print(f"\nStartup Error: {exc}")
        print(
            "Please check or repair the affected JSON file in the data directory before restarting."
        )
        return 1

    try:
        while True:
            print("\n=== Main Menu ===")
            print("1. User Management")
            print("2. Complaint Management")
            print("3. Feedback Management")
            print("4. Reports")
            print("0. Exit")

            choice = input("Enter choice: ").strip()
            if choice == "1":
                handle_user_menu(users, paths)
            elif choice == "2":
                handle_complaint_menu(complaints, users, paths)
            elif choice == "3":
                handle_feedback_menu(feedback_list, users, paths)
            elif choice == "4":
                handle_reports_menu(complaints, feedback_list)
            elif choice == "0":
                print("Thank you for using the Complaint & Feedback Management System. Goodbye!")
                return 0
            else:
                print("Invalid menu choice. Please enter 1, 2, 3, 4, or 0.")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting application safely. Saved records remain in JSON files.")
        return 0


if __name__ == "__main__":
    raise SystemExit(run_app())
