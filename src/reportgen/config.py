from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ReportConfig:
    output_format: str = "json"
    title: str = "Report"
    date_range: Optional[tuple[str, str]] = None
    columns: list[str] = field(default_factory=list)
    sort_by: Optional[str] = None
    sort_order: str = "asc"
    limit: Optional[int] = None
    include_summary: bool = True

    def validate(self):
        valid_formats = ["json", "csv", "html"]
        if self.output_format not in valid_formats:
            raise ValueError(f"Unsupported format: {self.output_format}. Must be one of {valid_formats}")
        if self.sort_order not in ("asc", "desc"):
            raise ValueError(f"sort_order must be 'asc' or 'desc', got '{self.sort_order}'")
        if self.limit is not None and self.limit < 1:
            raise ValueError(f"limit must be positive, got {self.limit}")
