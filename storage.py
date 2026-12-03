"""JSON persistence utilities with safe loading and atomic file saving."""

import json
import os


class StorageError(Exception):
    """Raised when a JSON data file cannot be read, parsed, or safely written."""


def ensure_directory(directory_path):
    """Create the data directory if it does not already exist."""
    try:
        os.makedirs(directory_path, exist_ok=True)
    except OSError as exc:
        raise StorageError(f"Could not create directory '{directory_path}': {exc}") from exc


def load_records(filepath, model_cls):
    """Load a list of model objects from a JSON file.

    Returns a tuple: (records_list, warning_message_or_none).
    Missing files are initialized to []. Empty files are treated as [] with a warning.
    Malformed JSON or invalid record structures raise StorageError without altering the file.
    """
    parent_dir = os.path.dirname(filepath)
    if parent_dir:
        ensure_directory(parent_dir)

    if not os.path.exists(filepath):
        save_records(filepath, [])
        return [], None

    try:
        with open(filepath, "r", encoding="utf-8") as file:
            raw_content = file.read()
    except OSError as exc:
        raise StorageError(f"Could not read data file '{filepath}': {exc}") from exc

    if not raw_content.strip():
        return [], f"Notice: '{os.path.basename(filepath)}' was empty; starting with 0 records."

    try:
        parsed_data = json.loads(raw_content)
    except json.JSONDecodeError as exc:
        raise StorageError(
            f"Malformed JSON in '{filepath}' (line {exc.lineno}, column {exc.colno}): {exc.msg}"
        ) from exc

    if not isinstance(parsed_data, list):
        raise StorageError(f"Invalid format in '{filepath}': expected a JSON list of records.")

    records = []
    for index, item in enumerate(parsed_data, start=1):
        try:
            records.append(model_cls.from_dict(item))
        except (ValueError, TypeError) as exc:
            raise StorageError(
                f"Invalid record #{index} in '{filepath}': {exc}"
            ) from exc

    return records, None


def save_records(filepath, records):
    """Save a list of model objects or dictionaries to JSON safely.

    Serializes in memory and writes to a temporary file first, then atomically replaces
    the destination file so a failed save never destroys existing valid records.
    """
    parent_dir = os.path.dirname(filepath)
    if parent_dir:
        ensure_directory(parent_dir)

    serializable_list = []
    for record in records:
        if hasattr(record, "to_dict"):
            serializable_list.append(record.to_dict())
        elif isinstance(record, dict):
            serializable_list.append(record)
        else:
            raise StorageError("Cannot serialize record: expected a model object or dictionary.")

    try:
        json_text = json.dumps(serializable_list, indent=2) + "\n"
    except (TypeError, ValueError) as exc:
        raise StorageError(f"Failed to serialize data for '{filepath}': {exc}") from exc

    temp_filepath = filepath + ".tmp"
    try:
        with open(temp_filepath, "w", encoding="utf-8") as temp_file:
            temp_file.write(json_text)
        os.replace(temp_filepath, filepath)
    except OSError as exc:
        if os.path.exists(temp_filepath):
            try:
                os.remove(temp_filepath)
            except OSError:
                pass
        raise StorageError(f"Failed to save data to '{filepath}': {exc}") from exc
