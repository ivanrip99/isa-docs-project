import argparse
import sys

from .config import ReportConfig
from .data_loader import load_csv, load_json, detect_format
from .generator import generate_report, validate_data


def main(argv=None):
    parser = argparse.ArgumentParser(prog="reportgen", description="Generate reports from data files")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # generate
    gen_parser = subparsers.add_parser("generate", help="Generate a report")
    gen_parser.add_argument("input", help="Input data file (CSV or JSON)")
    gen_parser.add_argument("-f", "--format", default="json", choices=["json", "csv", "html"],
                            help="Output format (default: json)")
    gen_parser.add_argument("-t", "--title", default="Report", help="Report title")
    gen_parser.add_argument("-c", "--columns", help="Comma-separated list of columns to include")
    gen_parser.add_argument("-s", "--sort-by", help="Column to sort by")
    gen_parser.add_argument("--sort-order", default="asc", choices=["asc", "desc"],
                            help="Sort order (default: asc)")
    gen_parser.add_argument("-l", "--limit", type=int, help="Maximum number of records")
    gen_parser.add_argument("-o", "--output", help="Output file (default: stdout)")
    gen_parser.add_argument("--no-summary", action="store_true", help="Exclude summary info")

    # list-formats
    subparsers.add_parser("list-formats", help="List available output formats")

    # validate
    val_parser = subparsers.add_parser("validate", help="Validate a data file")
    val_parser.add_argument("input", help="Input data file to validate")

    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 1

    if args.command == "list-formats":
        print("Available formats:")
        print("  json  - JSON output with metadata")
        print("  csv   - Comma-separated values")
        print("  html  - HTML table with styling")
        return 0

    if args.command == "validate":
        fmt = detect_format(args.input)
        loader = load_csv if fmt == "csv" else load_json
        try:
            data = loader(args.input)
        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
        valid, message = validate_data(data)
        print(message)
        return 0 if valid else 1

    if args.command == "generate":
        fmt = detect_format(args.input)
        loader = load_csv if fmt == "csv" else load_json
        try:
            data = loader(args.input)
        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

        columns = [c.strip() for c in args.columns.split(",")] if args.columns else []
        config = ReportConfig(
            output_format=args.format,
            title=args.title,
            columns=columns,
            sort_by=args.sort_by,
            sort_order=args.sort_order,
            limit=args.limit,
            include_summary=not args.no_summary,
        )

        try:
            result = generate_report(data, config)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(result)
            print(f"Report written to {args.output}")
        else:
            print(result)
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
