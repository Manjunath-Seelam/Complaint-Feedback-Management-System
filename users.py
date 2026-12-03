"""User management operations: register, view, search, and update users."""

from models import User
from storage import save_records
from validators import (
    generate_next_id,
    validate_email,
    validate_mobile,
    validate_non_empty,
    validate_person_name,
    validate_user_id,
)


def find_user_by_id(users, user_id):
    """Find and return a User by ID, or return None if not found."""
    cleaned_id = validate_user_id(user_id)
    for user in users:
        if user.user_id == cleaned_id:
            return user
    return None


def require_user_by_id(users, user_id):
    """Find a User by ID or raise ValueError if the user does not exist."""
    user = find_user_by_id(users, user_id)
    if user is None:
        cleaned_id = validate_user_id(user_id)
        raise ValueError(f"User '{cleaned_id}' does not exist.")
    return user


def register_user(users, filepath, name, email, mobile, user_id=None):
    """Validate user input, ensure ID uniqueness, save to JSON, and return the new User."""
    cleaned_name = validate_person_name(name, "Name")
    cleaned_email = validate_email(email)
    cleaned_mobile = validate_mobile(mobile)

    existing_ids = [user.user_id for user in users]
    if user_id is not None and str(user_id).strip():
        cleaned_id = validate_user_id(user_id)
        if cleaned_id in existing_ids:
            raise ValueError(f"User ID '{cleaned_id}' already exists.")
    else:
        cleaned_id = generate_next_id(existing_ids, "USR")

    new_user = User(
        user_id=cleaned_id,
        name=cleaned_name,
        email=cleaned_email,
        mobile=cleaned_mobile,
    )

    candidate_users = users + [new_user]
    save_records(filepath, candidate_users)
    users.append(new_user)
    return new_user


def view_users(users):
    """Return all registered users in their stored order."""
    return list(users)


def search_users(users, query):
    """Search users by ID, name, email, or mobile (case-insensitive substring match)."""
    cleaned_query = validate_non_empty(query, "Search query").lower()
    matches = []
    for user in users:
        searchable_fields = (
            user.user_id.lower(),
            user.name.lower(),
            user.email.lower(),
            user.mobile.lower(),
        )
        if any(cleaned_query in field for field in searchable_fields):
            matches.append(user)
    return matches


def update_user(users, filepath, user_id, name=None, email=None, mobile=None):
    """Update an existing user's details and persist safely to JSON."""
    user = require_user_by_id(users, user_id)

    new_name = validate_person_name(name, "Name") if name is not None else user.name
    new_email = validate_email(email) if email is not None else user.email
    new_mobile = validate_mobile(mobile) if mobile is not None else user.mobile

    updated_user = User(
        user_id=user.user_id,
        name=new_name,
        email=new_email,
        mobile=new_mobile,
    )

    candidate_users = []
    for existing in users:
        if existing.user_id == user.user_id:
            candidate_users.append(updated_user)
        else:
            candidate_users.append(existing)

    save_records(filepath, candidate_users)

    user.name = new_name
    user.email = new_email
    user.mobile = new_mobile
    return user
