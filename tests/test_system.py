"""Automated unit and integration tests for the Complaint & Feedback Management System.

All tests run against isolated temporary directories so normal project data is never modified.
"""

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from complaints import (
    add_complaint_resolution,
    assign_complaint,
    close_complaint,
    create_complaint,
    find_complaint_by_id,
    search_complaints,
    update_complaint_status,
)
from feedback import (
    find_feedback_by_id,
    search_feedback,
    submit_feedback,
)
from main import get_data_paths, load_all_data, run_app
from models import Complaint, Feedback, User
from reports import (
    get_average_feedback_rating,
    get_category_wise_complaints,
    get_closed_complaints,
    get_open_complaints,
    get_pending_complaints,
    get_priority_wise_complaints,
)
from storage import StorageError, load_records, save_records
from users import find_user_by_id, register_user, search_users, update_user


class TestComplaintFeedbackSystem(unittest.TestCase):
    """Comprehensive tests covering users, complaints, feedback, reports, CLI, and persistence."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.paths = get_data_paths(self.temp_dir.name)
        self.users, self.complaints, self.feedback_list = load_all_data(self.paths)

    def tearDown(self):
        self.temp_dir.cleanup()

    def _create_sample_user(self, name="Ananya Sharma", email="ananya@example.com", mobile="9876543210", user_id=None):
        return register_user(
            self.users,
            self.paths["users"],
            name=name,
            email=email,
            mobile=mobile,
            user_id=user_id,
        )

    # --- User Management Tests ---

    def test_register_valid_user_and_find(self):
        user = self._create_sample_user()
        self.assertEqual(user.user_id, "USR001")
        found = find_user_by_id(self.users, "usr001")
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "Ananya Sharma")
        self.assertIsNone(find_user_by_id(self.users, "USR999"))

    def test_reject_empty_user_name(self):
        with self.assertRaises(ValueError):
            self._create_sample_user(name="   ")

    def test_reject_invalid_email(self):
        for bad_email in ("plainaddress", "user@", "@example.com", "a..b@example.com"):
            with self.assertRaises(ValueError):
                self._create_sample_user(email=bad_email)

    def test_reject_invalid_mobile(self):
        for bad_mobile in ("1234567890", "5876543210", "987654321", "98765432101", "98765abcde"):
            with self.assertRaises(ValueError):
                self._create_sample_user(mobile=bad_mobile)

    def test_reject_duplicate_user_id(self):
        self._create_sample_user(user_id="USR010")
        with self.assertRaises(ValueError):
            self._create_sample_user(name="Rohan Verma", email="rohan@example.com", mobile="9123456789", user_id="USR010")

    def test_update_and_search_user(self):
        user = self._create_sample_user()
        updated = update_user(
            self.users,
            self.paths["users"],
            user.user_id,
            name="Ananya S.",
            mobile="9123456780",
        )
        self.assertEqual(updated.name, "Ananya S.")
        self.assertEqual(updated.mobile, "9123456780")
        self.assertEqual(updated.email, "ananya@example.com")

        self.assertEqual(len(search_users(self.users, "Ananya")), 1)
        self.assertEqual(search_users(self.users, "NoSuchPerson"), [])

    # --- Complaint Management Tests ---

    def test_create_complaint_for_existing_user_and_initial_status(self):
        user = self._create_sample_user()
        complaint = create_complaint(
            self.complaints,
            self.users,
            self.paths["complaints"],
            user_id=user.user_id,
            subject="Double charge on invoice",
            description="Charged twice for order 104.",
            category="Billing",
            priority="High",
        )
        self.assertEqual(complaint.complaint_id, "CMP001")
        self.assertEqual(complaint.status, "Open")
        self.assertIsNotNone(find_complaint_by_id(self.complaints, "CMP001"))
        self.assertIsNone(find_complaint_by_id(self.complaints, "CMP999"))

    def test_reject_complaint_for_nonexistent_user(self):
        with self.assertRaises(ValueError):
            create_complaint(
                self.complaints,
                self.users,
                self.paths["complaints"],
                user_id="USR999",
                subject="Login issue",
                description="Cannot sign in.",
                category="Technical",
                priority="Medium",
            )

    def test_reject_empty_complaint_fields_and_invalid_priority_or_category(self):
        user = self._create_sample_user()
        with self.assertRaises(ValueError):
            create_complaint(
                self.complaints,
                self.users,
                self.paths["complaints"],
                user_id=user.user_id,
                subject="  ",
                description="Valid description",
                category="Service",
                priority="Low",
            )
        with self.assertRaises(ValueError):
            create_complaint(
                self.complaints,
                self.users,
                self.paths["complaints"],
                user_id=user.user_id,
                subject="Valid subject",
                description="",
                category="Service",
                priority="Low",
            )
        with self.assertRaises(ValueError):
            create_complaint(
                self.complaints,
                self.users,
                self.paths["complaints"],
                user_id=user.user_id,
                subject="Valid subject",
                description="Valid description",
                category="UnknownCat",
                priority="Low",
            )
        with self.assertRaises(ValueError):
            create_complaint(
                self.complaints,
                self.users,
                self.paths["complaints"],
                user_id=user.user_id,
                subject="Valid subject",
                description="Valid description",
                category="Service",
                priority="Urgent",
            )

    def test_complaint_workflow_assign_transitions_resolve_close_and_lock(self):
        user = self._create_sample_user()
        complaint = create_complaint(
            self.complaints,
            self.users,
            self.paths["complaints"],
            user_id=user.user_id,
            subject="App crash on checkout",
            description="App closes when clicking pay.",
            category="Technical",
            priority="Critical",
        )

        # Assign handler
        assign_complaint(self.complaints, self.paths["complaints"], complaint.complaint_id, "Karthik Nair")
        self.assertEqual(complaint.assigned_to, "Karthik Nair")

        # Valid transitions: Open -> In Progress -> Pending -> Resolved
        update_complaint_status(self.complaints, self.paths["complaints"], complaint.complaint_id, "In Progress")
        self.assertEqual(complaint.status, "In Progress")

        # Reject invalid backward transition: In Progress -> Open
        with self.assertRaises(ValueError):
            update_complaint_status(self.complaints, self.paths["complaints"], complaint.complaint_id, "Open")

        # Reject invalid status name
        with self.assertRaises(ValueError):
            update_complaint_status(self.complaints, self.paths["complaints"], complaint.complaint_id, "Cancelled")

        update_complaint_status(self.complaints, self.paths["complaints"], complaint.complaint_id, "Pending")
        update_complaint_status(self.complaints, self.paths["complaints"], complaint.complaint_id, "Resolved")

        # Reject closing without resolution
        with self.assertRaises(ValueError):
            close_complaint(self.complaints, self.paths["complaints"], complaint.complaint_id)

        # Add resolution and close
        add_complaint_resolution(
            self.complaints,
            self.paths["complaints"],
            complaint.complaint_id,
            "Patched checkout validation bug and verified fix.",
        )
        close_complaint(self.complaints, self.paths["complaints"], complaint.complaint_id)
        self.assertEqual(complaint.status, "Closed")

        # Closed complaint cannot be updated, assigned, resolved, or closed again
        with self.assertRaises(ValueError):
            assign_complaint(self.complaints, self.paths["complaints"], complaint.complaint_id, "Meera Rao")
        with self.assertRaises(ValueError):
            update_complaint_status(self.complaints, self.paths["complaints"], complaint.complaint_id, "In Progress")
        with self.assertRaises(ValueError):
            add_complaint_resolution(self.complaints, self.paths["complaints"], complaint.complaint_id, "New note")
        with self.assertRaises(ValueError):
            close_complaint(self.complaints, self.paths["complaints"], complaint.complaint_id)

    def test_search_complaints_matches_and_no_results(self):
        user = self._create_sample_user()
        create_complaint(
            self.complaints,
            self.users,
            self.paths["complaints"],
            user_id=user.user_id,
            subject="Late courier delivery",
            description="Package delayed by 3 days.",
            category="Delivery",
            priority="Medium",
        )
        self.assertEqual(len(search_complaints(self.complaints, "courier")), 1)
        self.assertEqual(search_complaints(self.complaints, "nonexistentkeyword"), [])

    # --- Feedback Tests ---

    def test_submit_valid_feedback_and_search(self):
        user = self._create_sample_user()
        fb = submit_feedback(
            self.feedback_list,
            self.users,
            self.paths["feedback"],
            user_id=user.user_id,
            rating=5,
            comments="Prompt support and polite staff.",
        )
        self.assertEqual(fb.feedback_id, "FDB001")
        self.assertIsNotNone(find_feedback_by_id(self.feedback_list, "FDB001"))
        self.assertEqual(len(search_feedback(self.feedback_list, "polite")), 1)
        self.assertEqual(search_feedback(self.feedback_list, "missingterm"), [])

    def test_reject_feedback_invalid_cases(self):
        user = self._create_sample_user()
        with self.assertRaises(ValueError):
            submit_feedback(
                self.feedback_list,
                self.users,
                self.paths["feedback"],
                user_id="USR999",
                rating=4,
                comments="Valid comment",
            )
        for bad_rating in (0, 6, -1, "abc", True):
            with self.assertRaises(ValueError):
                submit_feedback(
                    self.feedback_list,
                    self.users,
                    self.paths["feedback"],
                    user_id=user.user_id,
                    rating=bad_rating,
                    comments="Valid comment",
                )
        with self.assertRaises(ValueError):
            submit_feedback(
                self.feedback_list,
                self.users,
                self.paths["feedback"],
                user_id=user.user_id,
                rating=4,
                comments="   ",
            )

    # --- Reports Tests ---

    def test_reports_calculations_including_no_feedback(self):
        avg_empty, count_empty = get_average_feedback_rating(self.feedback_list)
        self.assertEqual((avg_empty, count_empty), (0.0, 0))

        user = self._create_sample_user()
        c1 = create_complaint(
            self.complaints,
            self.users,
            self.paths["complaints"],
            user.user_id,
            "Billing error",
            "Overcharged tax.",
            "Billing",
            "High",
        )
        c2 = create_complaint(
            self.complaints,
            self.users,
            self.paths["complaints"],
            user.user_id,
            "Slow response",
            "Waiting for callback.",
            "Service",
            "Low",
        )
        c3 = create_complaint(
            self.complaints,
            self.users,
            self.paths["complaints"],
            user.user_id,
            "Damaged box",
            "Outer box torn.",
            "Delivery",
            "High",
        )
        update_complaint_status(self.complaints, self.paths["complaints"], c2.complaint_id, "Pending")
        close_complaint(self.complaints, self.paths["complaints"], c3.complaint_id, "Replaced item.")

        self.assertEqual(len(get_open_complaints(self.complaints)), 1)
        self.assertEqual(len(get_pending_complaints(self.complaints)), 1)
        self.assertEqual(len(get_closed_complaints(self.complaints)), 1)

        by_cat = get_category_wise_complaints(self.complaints)
        self.assertEqual(len(by_cat["Billing"]), 1)
        self.assertEqual(len(by_cat["Service"]), 1)
        self.assertEqual(len(by_cat["Delivery"]), 1)
        self.assertEqual(len(by_cat["Product"]), 0)

        by_pri = get_priority_wise_complaints(self.complaints)
        self.assertEqual(len(by_pri["High"]), 2)
        self.assertEqual(len(by_pri["Low"]), 1)
        self.assertEqual(len(by_pri["Critical"]), 0)

        submit_feedback(self.feedback_list, self.users, self.paths["feedback"], user.user_id, 4, "Good")
        submit_feedback(self.feedback_list, self.users, self.paths["feedback"], user.user_id, 5, "Great")
        avg, count = get_average_feedback_rating(self.feedback_list)
        self.assertEqual(count, 2)
        self.assertEqual(avg, 4.5)

    # --- Persistence & Edge Cases Tests ---

    def test_persistence_across_restart_and_unique_ids(self):
        user = self._create_sample_user()
        complaint = create_complaint(
            self.complaints,
            self.users,
            self.paths["complaints"],
            user.user_id,
            "Server timeout",
            "Dashboard fails to load.",
            "Technical",
            "High",
        )
        submit_feedback(self.feedback_list, self.users, self.paths["feedback"], user.user_id, 5, "Resolved fast.")

        # Simulate restart by reloading from disk into fresh lists
        reloaded_users, reloaded_complaints, reloaded_feedback = load_all_data(self.paths)
        self.assertEqual(len(reloaded_users), 1)
        self.assertEqual(reloaded_users[0].user_id, user.user_id)
        self.assertEqual(len(reloaded_complaints), 1)
        self.assertEqual(reloaded_complaints[0].complaint_id, complaint.complaint_id)
        self.assertEqual(len(reloaded_feedback), 1)
        self.assertEqual(reloaded_feedback[0].feedback_id, "FDB001")

        # Next generated ID after restart must increment rather than reuse 001
        second_user = register_user(
            reloaded_users,
            self.paths["users"],
            "Vikram Patel",
            "vikram@example.com",
            "9988776655",
        )
        self.assertEqual(second_user.user_id, "USR002")

    def test_first_run_empty_and_malformed_json_files(self):
        fresh_dir = os.path.join(self.temp_dir.name, "fresh_run")
        fresh_paths = get_data_paths(fresh_dir)
        users, complaints, feedback_list = load_all_data(fresh_paths)
        self.assertEqual((users, complaints, feedback_list), ([], [], []))
        self.assertTrue(os.path.exists(fresh_paths["users"]))

        # Empty file handling
        with open(fresh_paths["users"], "w", encoding="utf-8") as file:
            file.write("   ")
        loaded, notice = load_records(fresh_paths["users"], User)
        self.assertEqual(loaded, [])
        self.assertIsNotNone(notice)

        # Malformed JSON must raise StorageError without overwriting the file
        with open(fresh_paths["complaints"], "w", encoding="utf-8") as file:
            file.write("{not valid json")
        with self.assertRaises(StorageError):
            load_records(fresh_paths["complaints"], Complaint)
        with open(fresh_paths["complaints"], "r", encoding="utf-8") as file:
            self.assertEqual(file.read(), "{not valid json")

    def test_failed_save_does_not_destroy_existing_data(self):
        user = self._create_sample_user()
        with open(self.paths["users"], "r", encoding="utf-8") as file:
            before_text = file.read()

        with patch("storage.os.replace", side_effect=OSError("Simulated disk write failure")):
            with self.assertRaises(StorageError):
                register_user(
                    self.users,
                    self.paths["users"],
                    "Priya Nair",
                    "priya@example.com",
                    "9876501234",
                )

        # In-memory list and on-disk file both remain intact
        self.assertEqual(len(self.users), 1)
        self.assertEqual(self.users[0].user_id, user.user_id)
        with open(self.paths["users"], "r", encoding="utf-8") as file:
            after_text = file.read()
        self.assertEqual(before_text, after_text)

    def test_cli_invalid_menu_choice_and_graceful_exit(self):
        cli_dir = os.path.join(self.temp_dir.name, "cli_test")
        user_inputs = ["99", "abc", "0"]
        output_buffer = io.StringIO()
        with patch("builtins.input", side_effect=user_inputs):
            with redirect_stdout(output_buffer):
                exit_code = run_app(data_dir=cli_dir)
        output = output_buffer.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("Invalid menu choice", output)
        self.assertIn("Goodbye!", output)

    def test_cli_end_to_end_workflow_and_restart_persistence(self):
        cli_dir = os.path.join(self.temp_dir.name, "cli_e2e")
        session_one_inputs = [
            "1", "1", "", "Meera Rao", "meera@example.com", "9876543210", "0",
            "2", "1", "USR001", "", "Internet outage", "No signal since morning.", "2", "3",
            "5", "CMP001", "Arjun Das",
            "6", "CMP001", "1",
            "7", "CMP001", "Reset line configuration and verified.",
            "8", "CMP001", "y",
            "0",
            "3", "1", "USR001", "", "5", "Quick resolution!", "0",
            "0",
        ]
        out1 = io.StringIO()
        with patch("builtins.input", side_effect=session_one_inputs):
            with redirect_stdout(out1):
                code1 = run_app(data_dir=cli_dir)
        self.assertEqual(code1, 0)
        text1 = out1.getvalue()
        self.assertIn("User registered successfully with ID: USR001", text1)
        self.assertIn("Complaint created successfully with ID: CMP001", text1)
        self.assertIn("Complaint CMP001 has been closed.", text1)
        self.assertIn("Feedback submitted successfully with ID: FDB001", text1)

        # Second session (restart) reads persisted data and runs reports
        session_two_inputs = ["4", "2", "6", "0", "0"]
        out2 = io.StringIO()
        with patch("builtins.input", side_effect=session_two_inputs):
            with redirect_stdout(out2):
                code2 = run_app(data_dir=cli_dir)
        self.assertEqual(code2, 0)
        text2 = out2.getvalue()
        self.assertIn("Closed Complaints (1)", text2)
        self.assertIn("CMP001", text2)
        self.assertIn("Average rating         : 5.0 / 5", text2)

    def test_cli_startup_with_malformed_json_exits_safely(self):
        bad_dir = os.path.join(self.temp_dir.name, "bad_json")
        os.makedirs(bad_dir, exist_ok=True)
        with open(os.path.join(bad_dir, "complaints.json"), "w", encoding="utf-8") as file:
            file.write("[{broken")
        out = io.StringIO()
        with redirect_stdout(out):
            code = run_app(data_dir=bad_dir)
        self.assertEqual(code, 1)
        self.assertIn("Startup Error:", out.getvalue())


if __name__ == "__main__":
    unittest.main()
