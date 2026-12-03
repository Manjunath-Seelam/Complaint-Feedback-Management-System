"""Feedback management operations: submit, view, and search feedback."""

from models import Feedback
from storage import save_records
from users import require_user_by_id
from validators import (
    generate_next_id,
    validate_feedback_id,
    validate_non_empty,
    validate_rating,
)


def find_feedback_by_id(feedback_list, feedback_id):
    """Find and return a Feedback item by ID, or return None if not found."""
    cleaned_id = validate_feedback_id(feedback_id)
    for item in feedback_list:
        if item.feedback_id == cleaned_id:
            return item
    return None


def require_feedback_by_id(feedback_list, feedback_id):
    """Find a Feedback item by ID or raise ValueError if it does not exist."""
    item = find_feedback_by_id(feedback_list, feedback_id)
    if item is None:
        cleaned_id = validate_feedback_id(feedback_id)
        raise ValueError(f"Feedback '{cleaned_id}' does not exist.")
    return item


def submit_feedback(feedback_list, users, filepath, user_id, rating, comments, feedback_id=None):
    """Validate feedback for an existing user, persist to JSON, and return the Feedback object."""
    owner = require_user_by_id(users, user_id)
    cleaned_rating = validate_rating(rating)
    cleaned_comments = validate_non_empty(comments, "Comments")

    existing_ids = [item.feedback_id for item in feedback_list]
    if feedback_id is not None and str(feedback_id).strip():
        cleaned_id = validate_feedback_id(feedback_id)
        if cleaned_id in existing_ids:
            raise ValueError(f"Feedback ID '{cleaned_id}' already exists.")
    else:
        cleaned_id = generate_next_id(existing_ids, "FDB")

    new_feedback = Feedback(
        feedback_id=cleaned_id,
        user_id=owner.user_id,
        rating=cleaned_rating,
        comments=cleaned_comments,
    )

    candidate_feedback = feedback_list + [new_feedback]
    save_records(filepath, candidate_feedback)
    feedback_list.append(new_feedback)
    return new_feedback


def view_feedback(feedback_list):
    """Return all stored feedback items in order."""
    return list(feedback_list)


def search_feedback(feedback_list, query):
    """Search feedback by ID, user ID, rating, or comments (case-insensitive substring match)."""
    cleaned_query = validate_non_empty(query, "Search query").lower()
    matches = []
    for item in feedback_list:
        searchable_fields = (
            item.feedback_id.lower(),
            item.user_id.lower(),
            str(item.rating),
            item.comments.lower(),
        )
        if any(cleaned_query in field for field in searchable_fields):
            matches.append(item)
    return matches
