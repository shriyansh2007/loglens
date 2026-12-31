
import argparse

from .analyzer import analyze_log_file, generate_report


def main():
    parser = argparse.ArgumentParser(
        description="Analyze application logs and investigate errors."
    )

    parser.add_argument(
        "log_file",
        help="Path to the log file"
    )

    parser.add_argument(
        "--window",
        type=int,
        default=5,
        help="Investigation window in minutes before and after the earliest error (default: 5)"
    )

    args = parser.parse_args()

    try:
        result = analyze_log_file(
            args.log_file,
            window_minutes=args.window
        )
    except ValueError as error:
        parser.error(str(error))

    report = generate_report(result)

    print(report)


if __name__ == "__main__":
    main()
