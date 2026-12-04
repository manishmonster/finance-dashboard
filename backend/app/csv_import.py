"""Parse and validate an uploaded CSV of transactions.

Expected columns (header row required, any order, case-insensitive):
    date      YYYY-MM-DD
    type      income | expense
    category  category name (created automatically if it doesn't exist yet)
    amount    positive number, at most 2 decimal places
    note      optional
"""
import csv
import datetime as dt
import io
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from app.models import CategoryType

REQUIRED_COLUMNS = ("date", "type", "category", "amount")
MAX_ROWS = 5000


@dataclass
class ParsedRow:
    date: dt.date
    type: CategoryType
    category: str
    amount: Decimal
    note: str | None


@dataclass
class RowError:
    row: int  # line number in the file (the header is line 1)
    message: str


def _parse_row(values: dict[str, str]) -> tuple[ParsedRow | None, str | None]:
    problems: list[str] = []

    date = None
    try:
        date = dt.date.fromisoformat(values.get("date", ""))
    except ValueError:
        problems.append("date must be YYYY-MM-DD")

    kind = values.get("type", "").lower()
    if kind not in ("income", "expense"):
        problems.append("type must be income or expense")

    category = values.get("category", "")
    if not category:
        problems.append("category is required")
    elif len(category) > 100:
        problems.append("category is longer than 100 characters")

    amount = None
    try:
        amount = Decimal(values.get("amount", "").replace(",", ""))
    except InvalidOperation:
        problems.append("amount must be a number")
    if amount is not None:
        if not amount.is_finite() or amount <= 0:
            problems.append("amount must be a positive number")
        elif amount.as_tuple().exponent < -2:
            problems.append("amount can have at most 2 decimal places")
        elif amount >= Decimal("10000000000"):
            problems.append("amount is too large")

    note = values.get("note") or None
    if note and len(note) > 255:
        problems.append("note is longer than 255 characters")

    if problems:
        return None, "; ".join(problems)
    return ParsedRow(date, CategoryType(kind), category, amount, note), None


def parse_csv(content: bytes) -> tuple[list[ParsedRow], list[RowError]]:
    """Return (valid rows, row errors). Raises ValueError for file-level problems."""
    try:
        text = content.decode("utf-8-sig")  # also strips the BOM that Excel adds
    except UnicodeDecodeError:
        raise ValueError("File must be UTF-8 encoded")

    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise ValueError("File is empty")
    headers = [h.strip().lower() for h in reader.fieldnames]
    missing = [c for c in REQUIRED_COLUMNS if c not in headers]
    if missing:
        raise ValueError("Missing required column(s): " + ", ".join(missing))
    reader.fieldnames = headers

    rows: list[ParsedRow] = []
    errors: list[RowError] = []
    seen = 0
    for line_number, raw in enumerate(reader, start=2):
        values = {k: (v or "").strip() for k, v in raw.items() if k}
        if not any(values.values()):
            continue  # skip blank lines
        seen += 1
        if seen > MAX_ROWS:
            raise ValueError(f"Too many rows (max {MAX_ROWS})")
        row, problem = _parse_row(values)
        if problem:
            errors.append(RowError(line_number, problem))
        else:
            rows.append(row)
    return rows, errors
