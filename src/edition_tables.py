"""Compile reviewed numeric columns from fingerprinted historical editions.

Column numbers are one-based. Units and the decimal convention belong to the
review, never to the apparent size of a number. A partial coordinate retains
the printed components without acquiring a scalar.
"""

from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import re

from .catalog import identity
from .core import fraction_text
from .date_claims import public_date_claim
from .vocabulary import load_vocabulary

UNITS = {
    "degree": ("arcsecond", 3600),
    "arcminute": ("arcsecond", 60),
    "arcsecond": ("arcsecond", 1),
    "hour": ("second_of_time", 3600),
    "minute": ("second_of_time", 60),
    "second": ("second_of_time", 1),
    "source_scalar": ("source_scalar", 1),
    "ratio": ("ratio", 1),
}
SCALES = {
    "dms": ("degree", "arcminute", "arcsecond"),
    "dm": ("degree", "arcminute"),
    "ms": ("arcminute", "arcsecond"),
    "hms": ("hour", "minute", "second"),
    **{k: (k,) for k in UNITS},
}
VOCAB = load_vocabulary("historical")


@dataclass(frozen=True)
class Column:
    start: int
    name: str
    scale: str
    quantity: str
    role: str

    def __post_init__(self):
        if self.start < 1 or not self.name or self.scale not in SCALES:
            raise ValueError("Invalid column or scale")
        if self.quantity not in VOCAB["quantity"] or self.role not in VOCAB["role"]:
            raise ValueError("Undocumented historical field")

    @property
    def stop(self):
        return self.start + len(SCALES[self.scale])


def cells(line):
    if not line.startswith("|") or not line.endswith("|") or r"\|" in line:
        raise ValueError("Expected a complete pipe table row")
    return [cell.strip() for cell in line[1:-1].split("|")]


def decimal(text, mark):
    """A final stop after an integer separates components in these registers."""
    if mark not in ("·", ",", "."):
        raise ValueError("Review must specify the decimal mark")
    cleaned = re.sub(r"^([+−-])\s+", r"\1", text).replace("−", "-")
    if re.fullmatch(r"[+-]?\d+\.", cleaned):
        cleaned = cleaned[:-1]
    if not re.fullmatch(r"[+-]?(?:\d+|\d*" + re.escape(mark) + r"\d+)", cleaned):
        raise ValueError("Unknown notation")
    return Fraction(cleaned.replace(mark, "."))


def interpret(values, scale, mark):
    units = SCALES[scale]
    if len(units) != len(values):
        raise ValueError("Wrong number of places")
    unit = UNITS[units[0]][0]
    result = dict(status="unsupported", unit=unit, magnitude=None, signed_magnitude=None)
    try:
        parts = []
        for u, v in zip(units, values, strict=True):
            if u == "arcsecond":
                v = re.sub(r"(?<=\d)″(?=" + re.escape(mark) + r"|$)", "", v)
            parts.append(decimal(v, mark))
    except ValueError:
        return {}, dict(result, normalization_issue="qualified_or_incomplete_expression")
    if (
        any(v.startswith(("+", "-", "−")) for v in values[1:])
        or any(v >= 60 for v in parts[1:])
        or any(v.denominator != 1 for v in parts[:-1])
    ):
        return {}, dict(result, normalization_issue="irregular_sexagesimal_expression")
    components = {u: str(abs(v)) for u, v in zip(units, parts, strict=True)}
    total = sum(abs(v) * UNITS[u][1] for u, v in zip(units, parts, strict=True))
    result.update(status="exact", magnitude=str(total), least_component_unit=units[-1])
    if values[0].startswith(("+", "−", "-")):
        result["signed_magnitude"] = str(total if values[0].startswith("+") else -total)
    if unit == "arcsecond":
        result["magnitude_degrees"] = str(total / 3600)
    return components, result


def marked_components(text, scale):
    """Read a complete unit-marked cell. Never read a prefix of a longer coordinate."""
    patterns = {
        "dms": r"([+−-]?\d+)°\s*(\d+)′\s*(\d+)″",
        "hms": r"(\d+)\^h\^\s*(\d+)\^m\^\s*(\d+)\^s\^",
    }
    match = re.fullmatch(patterns[scale], text)
    return list(match.groups()) if match else None


def native_fraction(text):
    """An unsigned printed integer, simple fraction or mixed number."""
    value = fraction_text(text).strip()
    if re.fullmatch(r"\d+", value):
        return Fraction(value)
    match = re.fullmatch(r"(?:(\d+)\s+)?(\d+)/([1-9]\d*)", value)
    if not match:
        raise ValueError("Unresolved native fraction")
    whole, numerator, denominator = map(int, (match[1] or 0, match[2], match[3]))
    if whole and numerator >= denominator:
        raise ValueError("Irregular mixed number")
    return whole + Fraction(numerator, denominator)


class Edition:
    """The private page ledger and reviews are both bound to the same edition."""

    def __init__(self, entry, provenance, mark):
        raw = Path(entry["source_path"]).read_bytes()
        self.sha = sha256(raw).hexdigest()
        if self.sha != entry["source_sha256"] or self.sha != provenance["edition"]:
            raise ValueError("Changed edition or page ledger")
        self.sid = entry["source_id"]
        self.lines = ["", *raw.decode("utf-8").splitlines()]
        self.pages = {int(n): v for n, v in provenance["pages"].items()}
        self.mark = mark
        self.dates = {}
        self.groups = {}
        self.used = set()

    def day(self, year, month, day):
        key = (year, month, day)
        if key not in self.dates:
            self.dates[key] = public_date_claim(
                dict(
                    id=identity("context", self.sid, self.sha, 0, key),
                    kind="recorded_date",
                    source_id=self.sid,
                    value=dict(year=year, month=month, day=day),
                )
            )
        return self.dates[key]["id"]

    def group(self, n, subject, kind, date=None, panel=0):
        gid = identity("group", self.sid, self.sha, n, (kind, panel))
        group = dict(id=gid, source_id=self.sid, subject=subject, kind=kind)
        if date:
            group["source_date_claim_ids"] = [self.day(*date)]
        if self.groups.setdefault(gid, group) != group:
            raise ValueError("Inconsistent group identity")
        return group

    def row(self, n, width, fields, group, metadata):
        values = cells(self.lines[n])
        if len(values) != width:
            raise ValueError(f"Unexpected width at {self.sid} line {n}")
        for field in fields:
            subset = values[field.start - 1 : field.stop - 1]
            if len(subset) != field.stop - field.start:
                raise ValueError("Column outside reviewed table")
            if not any(re.search(r"\d|\[\?\]|⟦", v) for v in subset):
                continue
            yield self.reading(n, field, subset, group, metadata)

    def reading(self, n, field, values, group, metadata, *, start=None):
        if group["source_id"] != self.sid or self.groups.get(group["id"]) != group:
            raise ValueError("Quantity outside source group")
        section, page = self.pages[n]
        if start is None:
            if cells(self.lines[n])[field.start - 1 : field.stop - 1] != values:
                raise ValueError("Table evidence differs")
            key = f"column {field.start}"
            expression = " | ".join(values)
            locations = {(n, "column", pos) for pos in range(field.start, field.stop)}
        else:
            (expression,) = values
            if (
                start < 0
                or not expression
                or self.lines[n][start : start + len(expression)] != expression
            ):
                raise ValueError("Prose evidence differs")
            key = f"character {start + 1}"
            locations = {(n, "character", start)}
        if self.used & locations:
            raise ValueError("Duplicate column or prose occurrence")
        parts, norm = interpret(values, field.scale, self.mark)
        aid = identity("assertion", self.sid, self.sha, n, key)
        row = dict(
            id=aid,
            source_id=self.sid,
            printed_page=page,
            locator=f"{section} p. {page}, line {n}, {key}",
            event_id=group["id"],
            subject=group["subject"],
            source_expression=expression,
            quantity=field.quantity,
            role=field.role,
            components=parts,
            normalized=norm,
            flags=[] if norm["status"] == "exact" else ["source_notation_unresolved"],
            field=field.name,
            printed_scale=field.scale,
        )
        if "source_date_claim_ids" in group:
            row["source_date_claim_ids"] = group["source_date_claim_ids"]
        if row.keys() & metadata.keys():
            raise ValueError("Review metadata would replace source evidence")
        self.used.update(locations)
        row.update(metadata)
        return row
