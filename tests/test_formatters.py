import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from reportgen.config import ReportConfig
from reportgen.formatters import JSONFormatter, CSVFormatter, HTMLFormatter, get_formatter


SAMPLE_DATA = [
    {"name": "Alice", "score": "95", "grade": "A"},
    {"name": "Bob", "score": "82", "grade": "B"},
    {"name": "Carol", "score": "91", "grade": "A"},
]

DEFAULT_CONFIG = ReportConfig(title="Test Report")


class TestJSONFormatter:
    def test_basic_output(self):
        fmt = JSONFormatter()
        result = fmt.format(SAMPLE_DATA, DEFAULT_CONFIG)
        parsed = json.loads(result)
        assert parsed["title"] == "Test Report"
        assert parsed["record_count"] == 3
        assert len(parsed["records"]) == 3

    def test_includes_columns_in_summary(self):
        fmt = JSONFormatter()
        result = fmt.format(SAMPLE_DATA, DEFAULT_CONFIG)
        parsed = json.loads(result)
        assert "columns" in parsed
        assert "name" in parsed["columns"]

    def test_no_summary(self):
        config = ReportConfig(title="No Summary", include_summary=False)
        fmt = JSONFormatter()
        result = fmt.format(SAMPLE_DATA, config)
        parsed = json.loads(result)
        assert "columns" not in parsed

    def test_empty_data(self):
        fmt = JSONFormatter()
        result = fmt.format([], DEFAULT_CONFIG)
        parsed = json.loads(result)
        assert parsed["record_count"] == 0


class TestCSVFormatter:
    def test_basic_output(self):
        fmt = CSVFormatter()
        result = fmt.format(SAMPLE_DATA, DEFAULT_CONFIG)
        lines = result.strip().split("\n")
        assert len(lines) == 4  # header + 3 rows
        assert "name" in lines[0]

    def test_column_filter(self):
        config = ReportConfig(columns=["name", "grade"])
        fmt = CSVFormatter()
        result = fmt.format(SAMPLE_DATA, config)
        lines = result.strip().split("\n")
        header = lines[0]
        assert "name" in header
        assert "grade" in header
        assert "score" not in header

    def test_empty_data(self):
        fmt = CSVFormatter()
        result = fmt.format([], DEFAULT_CONFIG)
        assert result == ""


class TestHTMLFormatter:
    def test_basic_output(self):
        fmt = HTMLFormatter()
        result = fmt.format(SAMPLE_DATA, DEFAULT_CONFIG)
        assert "<!DOCTYPE html>" in result
        assert "<table>" in result
        assert "Test Report" in result

    def test_includes_all_rows(self):
        fmt = HTMLFormatter()
        result = fmt.format(SAMPLE_DATA, DEFAULT_CONFIG)
        assert result.count("<tr>") == 4  # header + 3 data rows

    def test_summary_paragraph(self):
        fmt = HTMLFormatter()
        result = fmt.format(SAMPLE_DATA, DEFAULT_CONFIG)
        assert "Total records: 3" in result

    def test_no_summary(self):
        config = ReportConfig(include_summary=False)
        fmt = HTMLFormatter()
        result = fmt.format(SAMPLE_DATA, config)
        assert "Total records" not in result

    def test_empty_data(self):
        fmt = HTMLFormatter()
        result = fmt.format([], DEFAULT_CONFIG)
        assert "No data" in result


class TestGetFormatter:
    def test_json(self):
        fmt = get_formatter("json")
        assert isinstance(fmt, JSONFormatter)

    def test_csv(self):
        fmt = get_formatter("csv")
        assert isinstance(fmt, CSVFormatter)

    def test_html(self):
        fmt = get_formatter("html")
        assert isinstance(fmt, HTMLFormatter)

    def test_unknown_raises(self):
        try:
            get_formatter("xml")
            assert False, "Should have raised ValueError"
        except ValueError:
            pass
