"""Reporting calculations for complaints and feedback."""

from models import CATEGORIES, PRIORITIES, STATUSES


def get_open_complaints(complaints):
    """Return all complaints currently in 'Open' status."""
    return [item for item in complaints if item.status == "Open"]


def get_closed_complaints(complaints):
    """Return all complaints currently in 'Closed' status."""
    return [item for item in complaints if item.status == "Closed"]


def get_pending_complaints(complaints):
    """Return all complaints currently in 'Pending' status."""
    return [item for item in complaints if item.status == "Pending"]


def get_unresolved_complaints(complaints):
    """Return all complaints that have not yet been closed."""
    return [item for item in complaints if not item.is_closed()]


def get_status_counts(complaints):
    """Return a dictionary mapping each defined status to its complaint count."""
    counts = {status: 0 for status in STATUSES}
    for item in complaints:
        if item.status in counts:
            counts[item.status] += 1
        else:
            counts[item.status] = 1
    return counts


def get_category_wise_complaints(complaints):
    """Group complaints by category using the defined category list."""
    grouped = {category: [] for category in CATEGORIES}
    for item in complaints:
        if item.category in grouped:
            grouped[item.category].append(item)
        else:
            grouped[item.category] = [item]
    return grouped


def get_priority_wise_complaints(complaints):
    """Group complaints by priority using the defined priority list."""
    grouped = {priority: [] for priority in PRIORITIES}
    for item in complaints:
        if item.priority in grouped:
            grouped[item.priority].append(item)
        else:
            grouped[item.priority] = [item]
    return grouped


def get_average_feedback_rating(feedback_list):
    """Return (average_rating, total_count); returns (0.0, 0) when there is no feedback."""
    total_count = len(feedback_list)
    if total_count == 0:
        return 0.0, 0
    total_score = sum(item.rating for item in feedback_list)
    average = round(total_score / total_count, 2)
    return average, total_count
