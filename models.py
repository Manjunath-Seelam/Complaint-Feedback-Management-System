"""Domain models and shared constants for the Complaint & Feedback Management System."""

from datetime import datetime


CATEGORIES = ("Billing", "Technical", "Service", "Product", "Delivery", "Other")
PRIORITIES = ("Low", "Medium", "High", "Critical")
STATUSES = ("Open", "In Progress", "Pending", "Resolved", "Closed")
INITIAL_STATUS = "Open"

ALLOWED_STATUS_TRANSITIONS = {
    "Open": ("In Progress", "Pending", "Resolved", "Closed"),
    "In Progress": ("Pending", "Resolved", "Closed"),
    "Pending": ("In Progress", "Resolved", "Closed"),
    "Resolved": ("In Progress", "Closed"),
    "Closed": (),
}

MIN_RATING = 1
MAX_RATING = 5


def get_current_timestamp():
    """Return the current local date and time formatted as YYYY-MM-DD HH:MM:SS."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class User:
    """Represents a registered user/customer who can submit complaints and feedback."""

    def __init__(self, user_id, name, email, mobile):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.mobile = mobile

    def to_dict(self):
        """Convert this User object into a JSON-serializable dictionary."""
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "mobile": self.mobile,
        }

    @classmethod
    def from_dict(cls, data):
        """Create a User object from a dictionary loaded from JSON."""
        if not isinstance(data, dict):
            raise ValueError("User record must be a JSON object.")
        required_keys = ("user_id", "name", "email", "mobile")
        for key in required_keys:
            if key not in data:
                raise ValueError(f"Missing required user field: '{key}'.")
        return cls(
            user_id=str(data["user_id"]),
            name=str(data["name"]),
            email=str(data["email"]),
            mobile=str(data["mobile"]),
        )


class Complaint:
    """Represents a user complaint and enforces lifecycle rules."""

    def __init__(
        self,
        complaint_id,
        user_id,
        subject,
        description,
        category,
        priority,
        date=None,
        status=INITIAL_STATUS,
        resolution="",
        assigned_to="",
    ):
        self.complaint_id = complaint_id
        self.user_id = user_id
        self.subject = subject
        self.description = description
        self.category = category
        self.priority = priority
        self.date = date if date else get_current_timestamp()
        self.status = status
        self.resolution = resolution
        self.assigned_to = assigned_to

    def is_closed(self):
        """Return True if the complaint is in the terminal Closed state."""
        return self.status == "Closed"

    def assign(self, handler_name):
        """Assign this complaint to a staff member or handler."""
        if self.is_closed():
            raise ValueError("Closed complaints cannot be updated or reassigned.")
        cleaned_handler = str(handler_name).strip()
        if not cleaned_handler:
            raise ValueError("Assigned handler name cannot be empty.")
        self.assigned_to = cleaned_handler

    def add_resolution(self, resolution_text):
        """Record a resolution note on an active complaint."""
        if self.is_closed():
            raise ValueError("Closed complaints cannot be updated.")
        cleaned_resolution = str(resolution_text).strip()
        if not cleaned_resolution:
            raise ValueError("Resolution cannot be empty.")
        self.resolution = cleaned_resolution

    def update_status(self, new_status):
        """Move this complaint to a valid next status."""
        if self.is_closed():
            raise ValueError("Closed complaints cannot be updated as active complaints.")
        if new_status not in STATUSES:
            allowed_list = ", ".join(STATUSES)
            raise ValueError(f"Invalid status '{new_status}'. Choose from: {allowed_list}.")
        allowed_next = ALLOWED_STATUS_TRANSITIONS.get(self.status, ())
        if new_status not in allowed_next:
            if allowed_next:
                allowed_text = ", ".join(allowed_next)
                raise ValueError(
                    f"Cannot change status from '{self.status}' to '{new_status}'. "
                    f"Allowed next statuses: {allowed_text}."
                )
            raise ValueError(f"Status '{self.status}' cannot be changed.")
        if new_status == "Closed" and not self.resolution.strip():
            raise ValueError(
                "Cannot mark complaint as Closed without a resolution. Please add a resolution first."
            )
        self.status = new_status

    def close(self, resolution_text=None):
        """Close the complaint after ensuring a resolution exists."""
        if self.is_closed():
            raise ValueError("Complaint is already closed.")
        if resolution_text is not None:
            self.add_resolution(resolution_text)
        if not self.resolution.strip():
            raise ValueError(
                "Cannot close complaint without a resolution. Please add a resolution first."
            )
        self.status = "Closed"

    def to_dict(self):
        """Convert this Complaint object into a JSON-serializable dictionary."""
        return {
            "complaint_id": self.complaint_id,
            "user_id": self.user_id,
            "subject": self.subject,
            "description": self.description,
            "category": self.category,
            "priority": self.priority,
            "date": self.date,
            "status": self.status,
            "resolution": self.resolution,
            "assigned_to": self.assigned_to,
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Complaint object from a dictionary loaded from JSON."""
        if not isinstance(data, dict):
            raise ValueError("Complaint record must be a JSON object.")
        required_keys = (
            "complaint_id",
            "user_id",
            "subject",
            "description",
            "category",
            "priority",
            "date",
            "status",
        )
        for key in required_keys:
            if key not in data:
                raise ValueError(f"Missing required complaint field: '{key}'.")
        return cls(
            complaint_id=str(data["complaint_id"]),
            user_id=str(data["user_id"]),
            subject=str(data["subject"]),
            description=str(data["description"]),
            category=str(data["category"]),
            priority=str(data["priority"]),
            date=str(data["date"]),
            status=str(data["status"]),
            resolution=str(data.get("resolution", "")),
            assigned_to=str(data.get("assigned_to", "")),
        )


class Feedback:
    """Represents user feedback with a numeric rating and comments."""

    def __init__(self, feedback_id, user_id, rating, comments, date=None):
        self.feedback_id = feedback_id
        self.user_id = user_id
        self.rating = int(rating)
        self.comments = comments
        self.date = date if date else get_current_timestamp()

    def to_dict(self):
        """Convert this Feedback object into a JSON-serializable dictionary."""
        return {
            "feedback_id": self.feedback_id,
            "user_id": self.user_id,
            "rating": self.rating,
            "comments": self.comments,
            "date": self.date,
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Feedback object from a dictionary loaded from JSON."""
        if not isinstance(data, dict):
            raise ValueError("Feedback record must be a JSON object.")
        required_keys = ("feedback_id", "user_id", "rating", "comments", "date")
        for key in required_keys:
            if key not in data:
                raise ValueError(f"Missing required feedback field: '{key}'.")
        return cls(
            feedback_id=str(data["feedback_id"]),
            user_id=str(data["user_id"]),
            rating=int(data["rating"]),
            comments=str(data["comments"]),
            date=str(data["date"]),
        )
