"""Inventory a verified SQLite release for research review. No scientific selection."""

import argparse
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile


def context_counts(db):
    """Count explicit labels in contexts and modern epoch rows, never infer them."""
    fields = (
        "year",
        "source_year",
        "instrument",
        "site",
        "observer",
        "reported_observer",
        "observer_code",
        "time_scale",
        "calendar",
        "source_use",
        "correction_state",
    )
    result = defaultdict(lambda: defaultdict(Counter))
    for source, raw in db.execute(
        """SELECT source_id, value_json FROM contexts
           UNION ALL
           SELECT q.source_id, q.original_json FROM quantities q
           JOIN interpretations i ON i.quantity_id = q.id
           WHERE i.quantity = 'recorded_epoch' AND i.version = (
               SELECT MAX(v.version) FROM interpretations v WHERE v.quantity_id = q.id
           )"""
    ):
        values = json.loads(raw)
        if isinstance(values, dict):
            for field in fields:
                value = values.get(field)
                if isinstance(value, (str, int)) and str(value).strip():
                    result[source or ""][field][str(value)] += 1
    return result


def inventory(db):
    metadata = dict(db.execute("SELECT * FROM metadata"))
    families = {}
    fingerprints = defaultdict(list)
    rows = db.execute(
        """SELECT source_id, quantity, role, subject, reference_object, unit, status,
                  id, version, expression, value_exact, signed_value_exact, printed_page,
                  event_id, model_name, derived_signed_value_exact, derived_time_scale,
                  derived_timestamp, source_line_number, locator
           FROM catalogue"""
    )
    for row in rows:
        source, quantity, role, subject, reference, unit, status = row[:7]
        key = (source, quantity, role)
        if key not in families:
            families[key] = {
                "source": source,
                "quantity": quantity,
                "role": role,
                "subjects": Counter(),
                "references": Counter(),
                "units": Counter(),
                "statuses": Counter(),
            }
        family = families[key]
        family["subjects"][subject or ""] += 1
        family["references"][reference or ""] += 1
        family["units"][unit or ""] += 1
        family["statuses"][status or ""] += 1
        fingerprints[key].append(hashlib.sha256(repr(row).encode()).digest())
    # Context changes can matter even when all the selected numbers survive.
    for table in ("sources", "artifacts", "contexts", "images"):
        for row in db.execute(f"SELECT * FROM {table}"):
            source = row[4] if table == "contexts" else row[0]
            key = (source, table)
            families[key] = {"source": source, "table": table}
            fingerprints[key].append(hashlib.sha256(repr(row).encode()).digest())
    for key, values in fingerprints.items():
        families[key]["count"] = len(values)
        families[key]["digest"] = hashlib.sha256(b"".join(sorted(values))).hexdigest()
    for source, fields in context_counts(db).items():
        families[source, "labels"] = {
            "source": source,
            "table": "labels",
            "fields": fields,
            "count": sum(c.total() for c in fields.values()),
        }
    return {
        "release": json.loads(metadata["release_id"]),
        "families": [families[k] for k in sorted(families, key=repr)],
    }


def changes(before, after):
    def index(data):
        return {
            (row["source"], row.get("table") or row["quantity"], row.get("role")): row
            for row in data["families"]
        }

    old, new = index(before), index(after)
    for key in sorted(old.keys() | new.keys(), key=repr):
        if old.get(key) != new.get(key):
            yield key, old.get(key, {}).get("count", 0), new.get(key, {}).get("count", 0)


def questions(docs):
    """Keep each published question with its evidence and its unresolved condition."""
    guide = (docs / "research-opportunities.md").read_text(encoding="utf-8")
    agenda = {}
    for line in guide.splitlines():
        if not re.match(r"^\| \d+ · ", line):
            continue
        label, question, finding, remaining = line.strip("|").strip().split(" | ")
        number, kind = label.split(" · ")
        if number in agenda:
            raise ValueError(f"Duplicate question {number}")
        targets = re.findall(r"\]\(([^)]+)\)", line)
        agenda[number] = dict(
            result=kind, question=question, finding=finding, remaining=remaining, targets=targets
        )
    if not agenda:
        raise ValueError("Missing research questions")
    return agenda


def affected_questions(previous, current):
    """Find revisions to a finding or any directly cited study or interactive view."""
    changed = set()
    for page, item in study_changes(previous["studies"], current["studies"]):
        changed.update((page, item))
        if page == "atlas-guide.md":
            changed.add("atlas.html")
    before, after = previous["questions"], current["questions"]
    for key in sorted(before.keys() | after.keys(), key=int):
        old, new = before.get(key), after.get(key)
        if old != new:
            yield key, "added" if not old else "removed" if not new else "edited"
        if new:
            for page in sorted({url.partition("#")[0] for url in new["targets"]} & changed):
                yield key, page


def study_inventory(docs):
    """Follow only named study and guide links. Record changes in the linked exports too."""
    directory = (docs / "studies.md").read_text(encoding="utf-8")
    entries = re.findall(r"\]\(([\w-]+\.md)(?:#[^)]*)?\)", directory.partition("\n## ")[2])
    result = {}
    for page in sorted(
        {*entries, "studies.md", "research-opportunities.md", "atlas-guide.md", "visualizations.md"}
    ):
        path = docs / page
        body = path.read_text(encoding="utf-8")
        links = sorted(
            set(
                re.findall(
                    r"\]\(((?:figures/|\.\./examples/|\.\./assets/)?[\w.-]+\.(?:csv|png|svg|html|jpg|py|js))(?:[?#][^)]*)?\)",
                    body,
                )
            )
        )
        if page == "atlas-guide.md":
            # The CSV inputs are listed in the JavaScript registry, outside the Markdown links.
            script = (docs.parent / "assets/atlas.js").read_text(encoding="utf-8")
            files = json.loads(re.search(r"const files = (\{[^;]+\});", script)[1])
            links = sorted({*links, *files.values(), "../assets/atlas.css"})
        result[page] = {
            "digest": hashlib.sha256(path.read_bytes()).hexdigest(),
            "links": {
                link: hashlib.sha256((docs / link).read_bytes()).hexdigest() for link in links
            },
        }
    return result


def study_changes(before, after):
    """Report added and removed pages, edits and changes to a linked figure or table."""
    for name in sorted(before.keys() | after.keys()):
        old, new = before.get(name, {}), after.get(name, {})
        if old.get("digest") != new.get("digest"):
            yield name, "added" if not old else "removed" if not new else "edited"
        a, b = old.get("links", {}), new.get("links", {})
        for link in sorted(a.keys() | b.keys()):
            if a.get(link) != b.get(link):
                yield name, link


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output == args.database.resolve() or (args.previous and output == args.previous.resolve()):
        parser.error("Choose a separate output path")
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        report = inventory(db)
    docs = Path(__file__).resolve().parents[1] / "docs"
    report["studies"] = study_inventory(docs)
    report["questions"] = questions(docs)
    counts = Counter(q["result"] for q in report["questions"].values())
    print("Questions", len(report["questions"]), dict(counts))
    rows = [r for r in report["families"] if "quantity" in r]
    print(report["release"], sum(r["count"] for r in rows), "quantities in", len(rows), "families")
    if args.previous:
        previous = json.loads(args.previous.read_text(encoding="utf-8"))
        for key, old, new in changes(previous, report):
            print(*key, old, "->", new)
        if "studies" in previous:
            for page, item in study_changes(previous["studies"], report["studies"]):
                print("Review", page, item)
            if "questions" in previous:
                for key, reason in affected_questions(previous, report):
                    print("Review question", key, reason)
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", dir=output.parent, delete=False) as stream:
        json.dump(report, stream, sort_keys=True, ensure_ascii=False, indent=2)
    Path(stream.name).replace(output)


if __name__ == "__main__":
    main()
