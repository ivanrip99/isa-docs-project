import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from reportgen.config import ReportConfig
from reportgen.generator import generate_report, validate_data


SAMPLE_DATA = [
    {"product": "Widget A", "quantity": "150", "revenue": "4500.00", "region": "North"},
    {"product": "Widget B", "quantity": "80", "revenue": "3200.00", "region": "South"},
    {"product": "Gadget X", "quantity": "200", "revenue": "10000.00", "region": "North"},
    {"product": "Gadget Y", "quantity": "45", "revenue": "2250.00", "region": "East"},
]


class TestGenerateReport:
    def test_default_json_output(self):
        result = generate_report(SAMPLE_DATA)
        parsed = json.loads(result)
        assert parsed["title"] == "Report"
        assert parsed["record_count"] == 4
        assert len(parsed["records"]) == 4

    def test_custom_title(self):
        config = ReportConfig(title="Sales Summary")
        result = generate_report(SAMPLE_DATA, config)
        parsed = json.loads(result)
        assert parsed["title"] == "Sales Summary"

    def test_column_filter(self):
        config = ReportConfig(columns=["product", "revenue"])
        result = generate_report(SAMPLE_DATA, config)
        parsed = json.loads(result)
        for record in parsed["records"]:
            assert set(record.keys()) == {"product", "revenue"}

    def test_sort_by_numeric(self):
        config = ReportConfig(sort_by="revenue", sort_order="desc")
        result = generate_report(SAMPLE_DATA, config)
        parsed = json.loads(result)
        revenues = [float(r["revenue"]) for r in parsed["records"]]
        assert revenues == sorted(revenues, reverse=True)

    def test_sort_by_string(self):
        config = ReportConfig(sort_by="product", sort_order="asc")
        result = generate_report(SAMPLE_DATA, config)
        parsed = json.loads(result)
        products = [r["product"] for r in parsed["records"]]
        assert products == sorted(products)

    def test_limit(self):
        config = ReportConfig(limit=2)
        result = generate_report(SAMPLE_DATA, config)
        parsed = json.loads(result)
        assert len(parsed["records"]) == 2

    def test_csv_output(self):
        config = ReportConfig(output_format="csv")
        result = generate_report(SAMPLE_DATA, config)
        lines = result.strip().split("\n")
        assert len(lines) == 5  # header + 4 rows
        assert "product" in lines[0]

    def test_html_output(self):
        config = ReportConfig(output_format="html", title="HTML Report")
        result = generate_report(SAMPLE_DATA, config)
        assert "<html>" in result
        assert "HTML Report" in result
        assert "<table>" in result

    def test_empty_data(self):
        result = generate_report([])
        parsed = json.loads(result)
        assert parsed["record_count"] == 0
        assert parsed["records"] == []

    def test_invalid_format_raises(self):
        config = ReportConfig(output_format="xml")
        try:
            generate_report(SAMPLE_DATA, config)
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "Unsupported format" in str(e)

    def test_no_summary(self):
        config = ReportConfig(include_summary=False)
        result = generate_report(SAMPLE_DATA, config)
        parsed = json.loads(result)
        assert "columns" not in parsed


class TestValidateData:
    def test_valid_data(self):
        valid, msg = validate_data(SAMPLE_DATA)
        assert valid is True
        assert "4 records" in msg

    def test_empty_data(self):
        valid, msg = validate_data([])
        assert valid is True

    def test_not_a_list(self):
        valid, msg = validate_data({"key": "value"})
        assert valid is False

    def test_inconsistent_keys(self):
        data = [
            {"a": 1, "b": 2},
            {"a": 1, "c": 3},
        ]
        valid, msg = validate_data(data)
        assert valid is False
        assert "different keys" in msg

    def test_non_dict_records(self):
        valid, msg = validate_data([1, 2, 3])
        assert valid is False
