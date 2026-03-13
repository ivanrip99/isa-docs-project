from .config import ReportConfig
from .formatters import get_formatter


def generate_report(data, config=None):
    if config is None:
        config = ReportConfig()
    config.validate()

    if not data:
        formatter = get_formatter(config.output_format)
        return formatter.format([], config)

    records = list(data)

    # filter columns
    if config.columns:
        records = [{k: row.get(k, "") for k in config.columns} for row in records]

    # sort
    if config.sort_by and config.sort_by in records[0]:
        reverse = config.sort_order == "desc"
        try:
            records.sort(key=lambda r: float(r.get(config.sort_by, 0)), reverse=reverse)
        except (ValueError, TypeError):
            records.sort(key=lambda r: str(r.get(config.sort_by, "")), reverse=reverse)

    # limit
    if config.limit is not None:
        records = records[:config.limit]

    formatter = get_formatter(config.output_format)
    return formatter.format(records, config)


def validate_data(data):
    if not isinstance(data, list):
        return False, "Data must be a list of records"
    if len(data) == 0:
        return True, "Empty dataset"
    if not all(isinstance(row, dict) for row in data):
        return False, "All records must be dictionaries"
    keys = set(data[0].keys())
    for i, row in enumerate(data[1:], start=1):
        if set(row.keys()) != keys:
            return False, f"Record {i} has different keys than record 0"
    return True, f"Valid dataset with {len(data)} records and {len(keys)} columns"
