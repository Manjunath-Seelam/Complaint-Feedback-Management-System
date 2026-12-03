"""Input validation and ID generation helpers using standard regular expressions."""

import re

from models import MAX_RATING, MIN_RATING


USER_ID_PATTERN = r"^USR\d{3,}$"
COMPLAINT_ID_PATTERN = r"^CMP\d{3,}$"
FEEDBACK_ID_PATTERN = r"^FDB\d{3,}$"
EMAIL_PATTERN = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
MOBILE_PATTERN = r"^[6-9]\d{9}$"


def validate_non_empty(value, field_name):
    """Ensure a string value is provided and not blank or whitespace-only."""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty.")
    return cleaned


def validate_person_name(value, field_name="Name"):
    """Validate a person's name or handler name as non-empty readable text."""
    cleaned = validate_non_empty(value, field_name)
    if len(cleaned) < 2:
        raise ValueError(f"{field_name} must be at least 2 characters long.")
    if cleaned.isdigit() or not re.search(r"[A-Za-z]", cleaned):
        raise ValueError(f"{field_name} must contain alphabetic characters.")
    return cleaned


def validate_email(email):
    """Validate email format using a beginner-friendly regular expression."""
    cleaned = validate_non_empty(email, "Email").lower()
    if ".." in cleaned or not re.fullmatch(EMAIL_PATTERN, cleaned):
        raise ValueError("Invalid email format. Example: ananya.sharma@example.com")
    return cleaned


def validate_mobile(mobile):
    """Validate a 10-digit Indian mobile number starting with 6, 7, 8, or 9."""
    cleaned = validate_non_empty(mobile, "Mobile number")
    if not re.fullmatch(MOBILE_PATTERN, cleaned):
        raise ValueError(
            "Invalid mobile number. Enter a 10-digit Indian mobile number starting with 6-9 "
            "(for example, 9876543210)."
        )
    return cleaned


def _validate_id(value, pattern, label, example):
    """Validate an ID string against its expected regex pattern."""
    cleaned = validate_non_empty(value, label).upper()
    if not re.fullmatch(pattern, cleaned):
        raise ValueError(f"Invalid {label} format '{value}'. Expected format like {example}.")
    return cleaned


def validate_user_id(user_id):
    """Validate User ID format (e.g., USR001)."""
    return _validate_id(user_id, USER_ID_PATTERN, "User ID", "USR001")


def validate_complaint_id(complaint_id):
    """Validate Complaint ID format (e.g., CMP001)."""
    return _validate_id(complaint_id, COMPLAINT_ID_PATTERN, "Complaint ID", "CMP001")


def validate_feedback_id(feedback_id):
    """Validate Feedback ID format (e.g., FDB001)."""
    return _validate_id(feedback_id, FEEDBACK_ID_PATTERN, "Feedback ID", "FDB001")


def validate_choice(value, allowed_choices, field_name):
    """Match input case-insensitively against allowed choices and return canonical text."""
    cleaned = validate_non_empty(value, field_name)
    for choice in allowed_choices:
        if cleaned.lower() == choice.lower():
            return choice
    choices_text = ", ".join(allowed_choices)
    raise ValueError(f"Invalid {field_name} '{cleaned}'. Allowed values: {choices_text}.")


def validate_rating(value):
    """Validate feedback rating as an integer within the allowed range (1 to 5)."""
    if isinstance(value, bool):
        raise ValueError(f"Rating must be a whole number from {MIN_RATING} to {MAX_RATING}.")
    if isinstance(value, str):
        cleaned = validate_non_empty(value, "Rating")
        if not re.fullmatch(r"-?\d+", cleaned):
            raise ValueError(f"Rating must be a whole number from {MIN_RATING} to {MAX_RATING}.")
        rating = int(cleaned)
    elif isinstance(value, int):
        rating = value
    else:
        raise ValueError(f"Rating must be a whole number from {MIN_RATING} to {MAX_RATING}.")

    if rating < MIN_RATING or rating > MAX_RATING:
        raise ValueError(f"Rating must be between {MIN_RATING} and {MAX_RATING}.")
    return rating


def generate_next_id(existing_ids, prefix):
    """Generate the next unique sequential ID such as USR001, CMP001, or FDB001."""
    highest_number = 0
    existing_set = set()
    for item_id in existing_ids:
        upper_id = str(item_id).strip().upper()
        existing_set.add(upper_id)
        if upper_id.startswith(prefix):
            suffix = upper_id[len(prefix) :]
            if suffix.isdigit():
                number = int(suffix)
                if number > highest_number:
                    highest_number = number

    next_number = highest_number + 1
    candidate = f"{prefix}{next_number:03d}"
    while candidate in existing_set:
        next_number += 1
        candidate = f"{prefix}{next_number:03d}"
    return candidate
