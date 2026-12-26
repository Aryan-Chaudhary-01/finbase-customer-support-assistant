"""PDF extraction. Tables are rewritten as self-describing "Column: value" rows."""
from dataclasses import dataclass
from pathlib import Path

import pdfplumber

from app.services.preprocessing import clean_line


@dataclass
class Line:
    text: str
    page: int
    is_table: bool = False


def _cell(value) -> str:
    return clean_line((value or "").replace("\n", " "))


def _looks_like_header(row: list[str]) -> bool:
    return not any(ch.isdigit() or ch == "₹" for cell in row for ch in cell)


def load_pdf(path: Path) -> list[Line]:
    lines: list[Line] = []
    header: list[str] = []
    with pdfplumber.open(path) as pdf:
        for number, page in enumerate(pdf.pages, start=1):
            tables = sorted(page.find_tables(), key=lambda t: t.bbox[1])
            items: list[tuple[float, Line]] = []

            for text_line in page.extract_text_lines():
                middle = (text_line["top"] + text_line["bottom"]) / 2
                if any(t.bbox[1] <= middle <= t.bbox[3] for t in tables):
                    continue
                text = clean_line(text_line["text"])
                if text:
                    items.append((text_line["top"], Line(text, number)))

            for table in tables:
                rows = [[_cell(c) for c in row] for row in table.extract()]
                if not rows:
                    continue
                # A table that continues onto a new page has no header row of its own.
                if _looks_like_header(rows[0]) or len(rows[0]) != len(header):
                    header, rows = rows[0], rows[1:]
                for offset, row in enumerate(rows):
                    record = "; ".join(f"{h}: {v}" for h, v in zip(header, row) if v)
                    items.append((table.bbox[1] + offset * 0.001, Line(record, number, True)))

            lines.extend(line for _, line in sorted(items, key=lambda i: i[0]))
    return lines
