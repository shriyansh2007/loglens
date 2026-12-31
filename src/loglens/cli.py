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

    args = parser.parse_args()

    result = analyze_log_file(args.log_file)
    report = generate_report(result)

    print(report)


if __name__ == "__main__":
    main()