from datetime import datetime, timedelta
from pathlib import Path


def parse_log_line(line):
    parts = line.strip().split(maxsplit=2)

    if len(parts) < 3:
        return None

    try:
        timestamp = datetime.strptime(
            f"{parts[0]} {parts[1]}",
            "%Y-%m-%d %H:%M:%S"
        )
    except ValueError:
        return None

    level = parts[2].split(maxsplit=1)

    if len(level) < 2:
        return None

    return {
        "timestamp": timestamp,
        "level": level[0].upper(),
        "message": level[1]
    }


def find_earliest_errors(entries):
    error_entries = [
        entry for entry in entries
        if entry["level"] == "ERROR"
    ]

    if not error_entries:
        return []

    earliest_timestamp = min(
        entry["timestamp"] for entry in error_entries
    )

    return [
        entry for entry in error_entries
        if entry["timestamp"] == earliest_timestamp
    ]


def extract_error_messages(entries):
    return [entry["message"] for entry in entries if entry["level"] == "ERROR"]


def extract_timeline(entries, error_timestamp, window_minutes=5):
    window_start = error_timestamp - timedelta(minutes=window_minutes)
    window_end = error_timestamp + timedelta(minutes=window_minutes)

    return [
        entry for entry in entries
        if window_start <= entry["timestamp"] <= window_end
    ]


def analyze_log_file(path, window_minutes=5):
    if type(window_minutes) is not int or window_minutes < 0:
        raise ValueError("window_minutes must be a non-negative integer.")
    path = Path(path)

    try:
        with path.open("r", encoding="utf-8") as file:
            lines = file.readlines()

    except FileNotFoundError:
        return {
            "status": "file_not_found",
            "earliest_errors": [],
            "timeline": [],
            "message": "Log file not found."
        }
    except PermissionError:
        return {
            "status": "permission_denied",
            "earliest_errors": [],
            "timeline": [],
            "message": "Permission denied: Cannot read the log file."
        }
    except IsADirectoryError:
        return {
            "status": "invalid_path",
            "earliest_errors": [],
            "timeline": [],
            "message": "The provided path is a directory, not a log file."
        }

    # Parse all valid log lines.
    entries = [
        parsed
        for line in lines
        if (parsed := parse_log_line(line)) is not None
    ]

    # Find the earliest ERROR entries.
    earliest_errors = find_earliest_errors(entries)

    # Handle files without errors.
    if not earliest_errors:
        return {
            "status": "no_errors",
            "earliest_errors": [],
            "timeline": [],
            "message": "No errors found in the log file."
        }

    # Extract the timeline around the earliest ERROR.
    error_timestamp = earliest_errors[0]["timestamp"]

    timeline = extract_timeline(
        entries,
        error_timestamp,
        window_minutes
    )

    return {
        "status": "error_found",
        "earliest_errors": earliest_errors,
        "timeline": timeline,
        "message": "Root cause investigation timeline generated."
    }


def generate_report(result):
    if result["status"] == "file_not_found":
        return "Log file not found."

    if result["status"] == "no_errors":
        return "No errors found in the log file."
    if result["status"] == "permission_denied":
        return result["message"]
    if result["status"] == "invalid_path":
        return result["message"]
    report_lines = [
        "Root Cause Investigation Report",
        "=" * 40,
        "",
        "Earliest Error(s):",
        "-" * 40
    ]

    for error in result["earliest_errors"]:
        timestamp_str = error["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        report_lines.append(
            f"{timestamp_str} {error['level']} {error['message']}"
        )

    report_lines.extend([
        "",
        "Investigation Timeline:",
        "-" * 40
    ])

    for entry in result["timeline"]:
        timestamp_str = entry["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        report_lines.append(
            f"{timestamp_str} {entry['level']} {entry['message']}"
        )
        # Generate log-level statistics for the investigation timeline.
    summary = summarize_log_levels(result["timeline"])

    report_lines.extend([
        "",
        "Log Level Summary",
        "-" * 40,
        f"DEBUG: {summary['DEBUG']}",
        f"INFO: {summary['INFO']}",
        f"WARNING: {summary['WARNING']}",
        f"ERROR: {summary['ERROR']}",
        f"TOTAL: {summary['TOTAL']}",
    ])

    return "\n".join(report_lines)


def summarize_log_levels(entries):
    summary = {
        "DEBUG": 0,
        "INFO": 0,
        "WARNING": 0,
        "ERROR": 0,
    }

    for entry in entries:
        level = entry["level"]

        if level in summary:
            summary[level] += 1

    summary["TOTAL"] = sum(summary.values())

    return summary
    