"""Complaint management operations: create, view, search, assign, update status, resolve, close."""

from models import CATEGORIES, INITIAL_STATUS, PRIORITIES, STATUSES, Complaint
from storage import save_records
from users import require_user_by_id
from validators import (
    generate_next_id,
    validate_choice,
    validate_complaint_id,
    validate_non_empty,
    validate_person_name,
)


def find_complaint_by_id(complaints, complaint_id):
    """Find and return a Complaint by ID, or return None if not found."""
    cleaned_id = validate_complaint_id(complaint_id)
    for complaint in complaints:
        if complaint.complaint_id == cleaned_id:
            return complaint
    return None


def require_complaint_by_id(complaints, complaint_id):
    """Find a Complaint by ID or raise ValueError if it does not exist."""
    complaint = find_complaint_by_id(complaints, complaint_id)
    if complaint is None:
        cleaned_id = validate_complaint_id(complaint_id)
        raise ValueError(f"Complaint '{cleaned_id}' does not exist.")
    return complaint


def _save_complaint_change(complaints, filepath, target, updated_copy):
    """Persist an updated Complaint copy first, then commit changes to the in-memory object."""
    candidate_list = []
    for item in complaints:
        if item.complaint_id == target.complaint_id:
            candidate_list.append(updated_copy)
        else:
            candidate_list.append(item)

    save_records(filepath, candidate_list)

    target.assigned_to = updated_copy.assigned_to
    target.status = updated_copy.status
    target.resolution = updated_copy.resolution
    return target


def create_complaint(
    complaints,
    users,
    filepath,
    user_id,
    subject,
    description,
    category,
    priority,
    complaint_id=None,
):
    """Create a new complaint for an existing user and save it to JSON."""
    owner = require_user_by_id(users, user_id)
    cleaned_subject = validate_non_empty(subject, "Subject")
    cleaned_description = validate_non_empty(description, "Description")
    cleaned_category = validate_choice(category, CATEGORIES, "Category")
    cleaned_priority = validate_choice(priority, PRIORITIES, "Priority")

    existing_ids = [item.complaint_id for item in complaints]
    if complaint_id is not None and str(complaint_id).strip():
        cleaned_id = validate_complaint_id(complaint_id)
        if cleaned_id in existing_ids:
            raise ValueError(f"Complaint ID '{cleaned_id}' already exists.")
    else:
        cleaned_id = generate_next_id(existing_ids, "CMP")

    new_complaint = Complaint(
        complaint_id=cleaned_id,
        user_id=owner.user_id,
        subject=cleaned_subject,
        description=cleaned_description,
        category=cleaned_category,
        priority=cleaned_priority,
        status=INITIAL_STATUS,
    )

    candidate_complaints = complaints + [new_complaint]
    save_records(filepath, candidate_complaints)
    complaints.append(new_complaint)
    return new_complaint


def view_complaints(complaints):
    """Return all stored complaints in order."""
    return list(complaints)


def search_complaints(complaints, query):
    """Search complaints across ID, user ID, subject, description, category, priority, status, handler."""
    cleaned_query = validate_non_empty(query, "Search query").lower()
    matches = []
    for complaint in complaints:
        searchable_fields = (
            complaint.complaint_id.lower(),
            complaint.user_id.lower(),
            complaint.subject.lower(),
            complaint.description.lower(),
            complaint.category.lower(),
            complaint.priority.lower(),
            complaint.status.lower(),
            complaint.assigned_to.lower(),
        )
        if any(cleaned_query in field for field in searchable_fields):
            matches.append(complaint)
    return matches


def assign_complaint(complaints, filepath, complaint_id, handler_name):
    """Assign an active complaint to a staff member/handler and persist the update."""
    complaint = require_complaint_by_id(complaints, complaint_id)
    cleaned_handler = validate_person_name(handler_name, "Assigned handler")
    updated_copy = Complaint.from_dict(complaint.to_dict())
    updated_copy.assign(cleaned_handler)
    return _save_complaint_change(complaints, filepath, complaint, updated_copy)


def update_complaint_status(complaints, filepath, complaint_id, new_status):
    """Validate and update an active complaint's status and persist the change."""
    complaint = require_complaint_by_id(complaints, complaint_id)
    cleaned_status = validate_choice(new_status, STATUSES, "Status")
    updated_copy = Complaint.from_dict(complaint.to_dict())
    updated_copy.update_status(cleaned_status)
    return _save_complaint_change(complaints, filepath, complaint, updated_copy)


def add_complaint_resolution(complaints, filepath, complaint_id, resolution_text):
    """Add or update the resolution text on an active complaint and persist it."""
    complaint = require_complaint_by_id(complaints, complaint_id)
    cleaned_resolution = validate_non_empty(resolution_text, "Resolution")
    updated_copy = Complaint.from_dict(complaint.to_dict())
    updated_copy.add_resolution(cleaned_resolution)
    return _save_complaint_change(complaints, filepath, complaint, updated_copy)


def close_complaint(complaints, filepath, complaint_id, resolution_text=None):
    """Close an active complaint (requiring a non-empty resolution) and persist it."""
    complaint = require_complaint_by_id(complaints, complaint_id)
    cleaned_resolution = None
    if resolution_text is not None:
        cleaned_resolution = validate_non_empty(resolution_text, "Resolution")
    updated_copy = Complaint.from_dict(complaint.to_dict())
    updated_copy.close(cleaned_resolution)
    return _save_complaint_change(complaints, filepath, complaint, updated_copy)
