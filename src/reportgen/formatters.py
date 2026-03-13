import csv
import io
import json


class JSONFormatter:
    def format(self, data, config):
        output = {
            "title": config.title,
            "record_count": len(data),
            "records": data,
        }
        if config.include_summary and data:
            output["columns"] = list(data[0].keys())
        return json.dumps(output, indent=2)


class CSVFormatter:
    def format(self, data, config):
        if not data:
            return ""
        buf = io.StringIO()
        fieldnames = config.columns if config.columns else list(data[0].keys())
        writer = csv.DictWriter(buf, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in data:
            writer.writerow(row)
        return buf.getvalue()


class HTMLFormatter:
    def format(self, data, config):
        if not data:
            return "<html><body><p>No data</p></body></html>"
        columns = config.columns if config.columns else list(data[0].keys())
        lines = [
            "<!DOCTYPE html>",
            "<html>",
            "<head>",
            f"  <title>{config.title}</title>",
            "  <style>",
            "    table { border-collapse: collapse; width: 100%; }",
            "    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }",
            "    th { background-color: #4a90d9; color: white; }",
            "    tr:nth-child(even) { background-color: #f2f2f2; }",
            "    h1 { font-family: Arial, sans-serif; }",
            "  </style>",
            "</head>",
            "<body>",
            f"  <h1>{config.title}</h1>",
        ]
        if config.include_summary:
            lines.append(f"  <p>Total records: {len(data)}</p>")
        lines.append("  <table>")
        lines.append("    <tr>" + "".join(f"<th>{col}</th>" for col in columns) + "</tr>")
        for row in data:
            cells = "".join(f"<td>{row.get(col, '')}</td>" for col in columns)
            lines.append(f"    <tr>{cells}</tr>")
        lines.extend(["  </table>", "</body>", "</html>"])
        return "\n".join(lines)


def get_formatter(format_name):
    formatters = {
        "json": JSONFormatter,
        "csv": CSVFormatter,
        "html": HTMLFormatter,
    }
    if format_name not in formatters:
        raise ValueError(f"Unknown format: {format_name}")
    return formatters[format_name]()
