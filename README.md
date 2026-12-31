# LogLens

**LogLens** is a Python command-line tool that analyzes application log files, identifies the earliest error, and generates an investigation timeline to help developers understand what happened around a failure.

Instead of looking at errors in isolation, LogLens collects surrounding log events to provide useful context for debugging.

## Features

- **Log Parsing:** Parses timestamped log entries and extracts timestamps, log levels, and messages.
- **Earliest Error Detection:** Identifies the earliest `ERROR` entry in the log file.
- **Multiple Error Handling:** Preserves all errors that share the earliest error timestamp.
- **Investigation Timeline:** Collects log entries within a configurable time window around the earliest error.
- **Context Preservation:** Includes `INFO`, `DEBUG`, `WARNING`, and `ERROR` entries in the investigation timeline.
- **Malformed Input Handling:** Ignores invalid log lines while processing valid entries.
- **File Error Handling:** Handles missing files, permission errors, and invalid directory paths.
- **Command-Line Interface:** Generates an investigation report directly in the terminal.
- **Log-Level Statistics:** Provides DEBUG, INFO, WARNING, ERROR, and TOTAL counts for the investigation timeline.
- **Automated Testing:** Includes pytest tests for analyzer functionality and CLI behaviour.

## How It Works

1. Reads the provided log file.
2. Parses valid log entries.
3. Identifies the earliest error.
4. Calculates an investigation window around that error.
5. Collects all valid log entries within the window.
6. Generates a readable investigation report with log-level statistics.

By default, the investigation window covers **5 minutes before and 5 minutes after** the earliest error.

If no errors are found, LogLens displays an appropriate message instead of generating an investigation timeline.

## Supported Log Format

LogLens currently supports log entries in the following format:

```text
YYYY-MM-DD HH:MM:SS LEVEL Message
```

Example:

```text
2026-12-29 10:00:00 INFO Application started
2026-12-29 10:03:00 WARNING Connection unstable
2026-12-29 10:05:00 ERROR Database failed
2026-12-29 10:07:00 INFO Retrying connection
2026-12-29 10:08:00 ERROR Connection timeout
```

## Installation

### Prerequisites

- Python 3.10 or higher
- Git

### Clone the repository

```bash
git clone https://github.com/shriyansh2007/loglens.git
cd loglens
```

### Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

**Linux / macOS / WSL:**

```bash
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### Install the project

```bash
python -m pip install -e .
```

## Usage

Run LogLens using:

```bash
python -m loglens sample.log
```

The default investigation window is 5 minutes before and after the earliest error.

You can customize the investigation window using `--window`:

```bash
# 10-minute investigation window
python -m loglens sample.log --window 10

# 2-minute investigation window
python -m loglens sample.log --window 2

# Zero-minute investigation window
python -m loglens sample.log --window 0
```

To view available CLI options:

```bash
python -m loglens --help
```

## Example

### Sample Input

```text
2026-12-29 10:00:00 INFO Application started
2026-12-29 10:03:00 WARNING Connection unstable
2026-12-29 10:05:00 ERROR Database failed
2026-12-29 10:07:00 INFO Retrying connection
2026-12-29 10:08:00 ERROR Connection timeout
```

### Sample Output

```text
Root Cause Investigation Report
========================================

Earliest Error(s):
----------------------------------------
2026-12-29 10:05:00 ERROR Database failed

Investigation Timeline:
----------------------------------------
2026-12-29 10:00:00 INFO Application started
2026-12-29 10:03:00 WARNING Connection unstable
2026-12-29 10:05:00 ERROR Database failed
2026-12-29 10:07:00 INFO Retrying connection
2026-12-29 10:08:00 ERROR Connection timeout

Log Level Summary
----------------------------------------
DEBUG: 0
INFO: 2
WARNING: 1
ERROR: 2
TOTAL: 5
```

The report includes valid log entries within five minutes before and after the earliest error. The statistics count only entries included in the investigation timeline.

## Running Tests

LogLens uses `pytest` for automated testing and `ruff` for code quality checks.

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
python -m pip install ruff
```

Run the test suite:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -v
```

Run Ruff:

```bash
ruff check src tests
```

## Project Structure

```text
loglens/
├── src/
│   └── loglens/
│       ├── __init__.py
│       ├── __main__.py
│       ├── analyzer.py
│       └── cli.py
├── tests/
│   ├── test_analyzer.py
│   └── test_cli.py
├── .gitignore
├── pyproject.toml
├── requirements-dev.txt
└── README.md
```

## Future Improvements

Some planned improvements include:

- Support for additional log formats.
- Exporting investigation reports to JSON and text files.
- Improved error pattern analysis.
- More advanced root-cause investigation capabilities.

## License

No license has been added yet.