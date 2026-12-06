"""Build the static catalog search from the checksummed public release CSV."""

import argparse
import csv
import gzip
import hashlib
import json
import os
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "resources/catalog/manifest.json"
REGISTRY = ROOT / "src/data/source_metadata.json"
OUTPUT = ROOT / "resources/catalog/search-data"
CHUNK_SIZE = 4096
FIELDS = (
    "id",
    "expression",
    "quantity",
    "subject",
    "reference_object",
    "role",
    "status",
    "unit",
    "value_exact",
    "signed_value_exact",
    "direction",
    "model_name",
    "printed_page",
    "locator",
    "source_line_number",
    "source_url",
    "source_page_url",
    "source_entry_id",
    "event_id",
    "source_dates",
    "derived_timestamp",
    "derived_time_scale",
    "flags",
    "record_status",
    "uncertainty",
    "derived_unit",
    "derived_value_exact",
    "derived_signed_value_exact",
    "derived_method",
)


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def date_labels(claims):
    """Keep source labels, partial components and qualifications without converting calendars."""
    labels = []
    for claim in claims:
        parts = [claim.get(k) for k in ("year", "month", "day")]
        label = ""
        if any(n is not None for n in parts):
            label = "-".join(
                str(n).zfill(width) if n is not None else "?"
                for n, width in zip(parts, (4, 2, 2), strict=True)
            )
        values = [
            claim.get("source_date_expression"),
            label,
            claim.get("daypart"),
            claim.get("calendar"),
            claim.get("day_rule"),
        ]
        if claim.get("anchor_day") is not None:
            values.append(f"anchor day {claim['anchor_day']}")
        values.extend([claim.get("source_date_role"), claim.get("component_status")])
        text = " · ".join(dict.fromkeys(str(v) for v in values if v))
        if text and text not in labels:
            labels.append(text)
    return " | ".join(labels)


def project(record):
    uncertainty = json.loads(record["uncertainty_json"] or "null")
    qualifications = [] if uncertainty is None else [json.dumps(uncertainty, ensure_ascii=False)]
    flags = json.loads(record["flags_json"] or "[]")
    if "source_notation_unresolved" in flags:
        metadata = json.loads(record.get("scientific_metadata_json") or "{}")
        readings = metadata.get("interpretation_review", {}).get("alternative_source_readings", [])
        if readings:
            qualifications.append("Possible readings are " + " or ".join(readings))
    values = record | {
        "source_dates": date_labels(json.loads(record["date_claims_json"] or "[]")),
        "flags": " · ".join(flags),
        "uncertainty": " · ".join(qualifications),
    }
    return [values[field] for field in FIELDS]


def write_chunk(stage, source, rows):
    raw = encode(rows)
    with tempfile.NamedTemporaryFile(dir=stage, delete=False) as buf:
        path = Path(buf.name)
        with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0, compresslevel=6) as stream:
            stream.write(raw)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    name = f"{source}-{digest[:20]}.json.gz"
    path.rename(stage / name)
    # Read the actual written artifact back before it can belong to a public manifest.
    with gzip.open(stage / name, "rb") as checked:
        if checked.read() != raw:
            raise ValueError(f"Search artifact differs from its projected rows: {name}")
    return {
        "file": name,
        "sha256": digest,
        "count": len(rows),
        "first": rows[0][0],
        "last": rows[-1][0],
        "types": sorted({r[FIELDS.index("quantity")] for r in rows}),
        "roles": sorted({r[FIELDS.index("role")] for r in rows}),
    }


def build(asset, output, release, registry, chunk_size=CHUNK_SIZE):
    with asset.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != release["output_hashes"]["tychonides.csv.gz"]:
        raise ValueError("The search input does not match the release CSV checksum")
    output.mkdir(parents=True, exist_ok=True)
    manifest_path = output / "manifest.json"
    previous = (
        json.loads(manifest_path.read_bytes()) if manifest_path.is_file() else {"sources": []}
    )
    counts = Counter()
    chunks, pending = defaultdict(list), defaultdict(list)
    previous_id = ""
    with tempfile.TemporaryDirectory(dir=output) as temporary:
        stage = Path(temporary)
        with gzip.open(asset, "rt", encoding="utf-8", newline="") as source:
            for row in csv.DictReader(source):
                sid = row["source_id"]
                if sid not in release["quantities_by_source"] or sid not in registry:
                    raise ValueError(f"Unknown source in release: {sid}")
                if row["id"] <= previous_id:
                    raise ValueError("The release must contain distinct, ordered quantity IDs")
                previous_id = row["id"]
                pending[sid].append(project(row))
                counts[sid] += 1
                if len(pending[sid]) == chunk_size:
                    chunks[sid].append(write_chunk(stage, sid, pending.pop(sid)))
        for sid, rows in pending.items():
            chunks[sid].append(write_chunk(stage, sid, rows))
        if counts != release["quantities_by_source"] or counts.total() != release["quantities"]:
            raise ValueError("Search coverage differs from the release manifest")
        sources = [
            {
                "id": sid,
                "title": registry[sid]["title"],
                "author": registry[sid].get("author") or "",
                "count": counts[sid],
                "chunks": chunks[sid],
            }
            for sid in sorted(counts, key=lambda key: (not key.startswith("tycho-oo-"), key))
        ]
        manifest = {
            "format": 1,
            "release": release["release_id"],
            "csv_sha256": digest,
            "total": counts.total(),
            "fields": FIELDS,
            "sources": sources,
        }
        (stage / "manifest.json").write_bytes(encode(manifest) + b"\n")
        for s in sources:
            for chunk in s["chunks"]:
                name = chunk["file"]
                os.replace(stage / name, output / name)
        os.replace(stage / "manifest.json", manifest_path)
        # Discard only obsolete chunks explicitly owned by the replaced manifest.
        active = {c["file"] for s in sources for c in s["chunks"]}
        for source in previous["sources"]:
            for chunk in source["chunks"]:
                name = chunk["file"]
                expected = f"{source['id']}-{chunk['sha256'][:20]}.json.gz"
                if name not in active and name == expected and Path(name).name == name:
                    path = output / name
                    if (
                        path.is_file()
                        and hashlib.sha256(path.read_bytes()).hexdigest() == chunk["sha256"]
                    ):
                        path.unlink()
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=ROOT / "downloads/tychonides.csv.gz")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    result = build(
        args.csv, args.output, json.loads(RELEASE.read_text()), json.loads(REGISTRY.read_text())
    )
    print(
        f"{result['release']}: {result['total']:,} quantities in {len(result['sources'])} sources verified."
    )
