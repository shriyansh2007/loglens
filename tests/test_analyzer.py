from datetime import datetime
from pathlib import Path

import pytest

from loglens.analyzer import (
    analyze_log_file,
    extract_timeline,
    parse_log_line,
)


def test_directory_instead_of_file(tmp_path):


    directory = tmp_path / "logs"
    directory.mkdir()

    result = analyze_log_file(directory)

    assert result["status"] == "invalid_path"
    assert "directory" in result["message"].lower()

def test_negative_window_raises_value_error():
    

    with pytest.raises(ValueError):
        analyze_log_file("sample.log", window_minutes=-5)


def test_string_window_raises_value_error():
    

    with pytest.raises(ValueError):
        analyze_log_file("sample.log", window_minutes="hello")


def test_zero_window_is_valid(tmp_path):
    

    log_file = tmp_path / "zero.log"

    log_file.write_text(
        "2026-12-29 10:00:00 INFO Started\n"
        "2026-12-29 10:05:00 ERROR Database failed\n"
        "2026-12-29 10:06:00 INFO Retrying\n",
        encoding="utf-8"
    )

    result = analyze_log_file(log_file, window_minutes=0)

    assert result["status"] == "error_found"
    assert len(result["timeline"]) == 1


def test_permission_denied(monkeypatch):
    

    def mock_open(*args, **kwargs):
        raise PermissionError

    monkeypatch.setattr(Path, "open", mock_open)

    result = analyze_log_file("protected.log")

    assert result["status"] == "permission_denied"
    assert "Permission denied" in result["message"]
def test_generate_report_with_errors():
    from loglens.analyzer import generate_report

    result = {
        "status": "error_found",
        "earliest_errors": [
            {
                "timestamp": datetime(2026, 12, 29, 10, 5, 0),
                "level": "ERROR",
                "message": "Database failed"
            }
        ],
        "timeline": [
            {
                "timestamp": datetime(2026, 12, 29, 10, 5, 0),
                "level": "ERROR",
                "message": "Database failed"
            }
        ]
    }

    report = generate_report(result)

    assert "Earliest Error(s):" in report
    assert "Investigation Timeline:" in report
    assert "Database failed" in report


def test_generate_report_without_errors():
    from loglens.analyzer import generate_report

    result = {
        "status": "no_errors",
        "earliest_errors": [],
        "timeline": [],
        "message": "No errors found in the log file."
    }

    assert generate_report(result) == "No errors found in the log file."
def test_extract_timeline():
    entries = [
        {
            "timestamp": datetime(2026, 12, 29, 10, 0),
            "level": "INFO",
            "message": "Started"
        },
        {
            "timestamp": datetime(2026, 12, 29, 10, 5),
            "level": "ERROR",
            "message": "Failed"
        },
        {
            "timestamp": datetime(2026, 12, 29, 10, 10),
            "level": "WARNING",
            "message": "Recovery"
        },
        {
            "timestamp": datetime(2026, 12, 29, 10, 11),
            "level": "INFO",
            "message": "Finished"
        }
    ]

    result = extract_timeline(
        entries,
        datetime(2026, 12, 29, 10, 5)
    )

    assert len(result) == 3
    assert result[0]["message"] == "Started"
    assert result[-1]["message"] == "Recovery"

def test_valid_error_log():
    result = parse_log_line(
        "2026-12-29 10:02:05 ERROR Database query failed"
    )

    assert result["timestamp"] == datetime(2026, 12, 29, 10, 2, 5)
    assert result["level"] == "ERROR"
    assert result["message"] == "Database query failed"


def test_valid_info_log():
    result = parse_log_line(
        "2026-12-29 10:00:00 INFO Application started"
    )

    assert result["level"] == "INFO"


def test_empty_line():
    assert parse_log_line("") is None


def test_invalid_timestamp():
    assert parse_log_line(
        "invalid 10:02:05 ERROR Something failed"
    ) is None


def test_missing_message():
    assert parse_log_line(
        "2026-12-29 10:02:05 ERROR"
    ) is None


def test_missing_level():
    assert parse_log_line(
        "2026-12-29 10:02:05"
    ) is None


def test_empty_log_file_returns_no_errors(tmp_path):
    log_file = tmp_path / "empty.log"
    log_file.write_text("", encoding="utf-8")

    result = analyze_log_file(log_file)

    assert result["status"] == "no_errors"
    assert result["earliest_errors"] == []
    assert result["timeline"] == []
    assert result["message"] == "No errors found in the log file."


def test_malformed_log_file_returns_no_errors(tmp_path):
    log_file = tmp_path / "malformed.log"

    log_file.write_text(
        "This is not a valid log line\n"
        "2026-12-29 INVALID ERROR Something failed\n"
        "Random text without timestamp\n",
        encoding="utf-8"
    )

    result = analyze_log_file(log_file)

    assert result["status"] == "no_errors"
    assert result["earliest_errors"] == []
    assert result["timeline"] == []


def test_mixed_valid_and_malformed_log_lines(tmp_path):
    log_file = tmp_path / "mixed.log"

    log_file.write_text(
        "This is an invalid line\n"
        "2026-12-29 10:00:00 INFO Application started\n"
        "2026-12-29 INVALID ERROR Broken timestamp\n"
        "2026-12-29 10:05:00 ERROR Database failed\n"
        "Random malformed content\n"
        "2026-12-29 10:06:00 INFO Retrying connection\n",
        encoding="utf-8"
    )

    result = analyze_log_file(log_file)

    assert result["status"] == "error_found"
    assert len(result["earliest_errors"]) == 1
    assert result["earliest_errors"][0]["message"] == "Database failed"

    assert len(result["timeline"]) == 3

    messages = [entry["message"] for entry in result["timeline"]]

    assert messages == [
        "Application started",
        "Database failed",
        "Retrying connection"
    ]


