"""Coverage, source fidelity, and publication checks for the website search."""

import csv
import gzip
import hashlib
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from itertools import pairwise
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
import catalog_search as search


class SearchIndexTests(unittest.TestCase):
    def test_unresolved_reading_shows_both_fractions_and_keeps_source_uncertainty(self):
        row = dict.fromkeys(search.FIELDS, "")
        row.update(
            date_claims_json="[]",
            flags_json='["source_notation_unresolved"]',
            uncertainty_json='{"denominator": "blotted"}',
            scientific_metadata_json=json.dumps(
                {"interpretation_review": {"alternative_source_readings": ["9¼°", "9½°"]}}
            ),
        )
        projected = dict(zip(search.FIELDS, search.project(row), strict=True))
        self.assertIn("blotted", projected["uncertainty"])
        self.assertIn("9¼° or 9½°", projected["uncertainty"])
        self.assertEqual(projected["value_exact"], "")

    def test_every_published_chunk_belongs_to_the_pinned_release(self):
        release = json.loads(search.RELEASE.read_bytes())
        index = json.loads((search.OUTPUT / "manifest.json").read_bytes())
        self.assertEqual(index["release"], release["release_id"])
        self.assertEqual(index["csv_sha256"], release["output_hashes"]["tychonides.csv.gz"])
        self.assertEqual(index["fields"], list(search.FIELDS))
        counts = {}
        files = set()
        for source in index["sources"]:
            chunks = source["chunks"]
            counts[source["id"]] = sum(c["count"] for c in chunks)
            self.assertEqual(counts[source["id"]], source["count"])
            for chunk in chunks:
                with (search.OUTPUT / chunk["file"]).open("rb") as data:
                    self.assertEqual(
                        hashlib.file_digest(data, "sha256").hexdigest(), chunk["sha256"]
                    )
                self.assertNotIn(chunk["file"], files)
                files.add(chunk["file"])
            self.assertTrue(all(a["last"] < b["first"] for a, b in pairwise(chunks)))
        self.assertEqual(files, {p.name for p in search.OUTPUT.glob("*.json.gz")})
        self.assertEqual(counts, release["quantities_by_source"])
        self.assertEqual(sum(counts.values()), index["total"])
        self.assertEqual(index["total"], release["quantities"])

    def test_build_checks_release_and_retains_partial_dates_and_signs(self):
        with tempfile.TemporaryDirectory() as temp:
            asset = Path(temp) / "release.gz"
            output = Path(temp) / "index"
            columns = [
                *search.FIELDS,
                "source_id",
                "date_claims_json",
                "flags_json",
                "uncertainty_json",
            ]
            with gzip.open(asset, "wt", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=columns)
                writer.writeheader()
                for i in range(3):
                    writer.writerow(
                        {
                            "id": f"row-{i}",
                            "source_id": "source",
                            "expression": "⅓",
                            "value_exact": "1/3",
                            "signed_value_exact": "",
                            "date_claims_json": '[{"year":1595,"month":10,"day":null,"day_rule":"following_named_day","anchor_day":4}]',
                            "flags_json": '["uncertain_direction"]',
                        }
                    )
            release = {
                "release_id": "test",
                "quantities_by_source": {"source": 3},
                "quantities": 3,
                "output_hashes": {
                    "tychonides.csv.gz": hashlib.sha256(asset.read_bytes()).hexdigest()
                },
            }
            registry = {"source": {"title": "Observing log"}}
            index = search.build(asset, output, release, registry, chunk_size=2)
            self.assertEqual([c["count"] for c in index["sources"][0]["chunks"]], [2, 1])
            first = index["sources"][0]["chunks"][0]
            with gzip.open(output / first["file"], "rt", encoding="utf-8") as stream:
                row = dict(zip(search.FIELDS, json.load(stream)[0], strict=True))
            self.assertEqual(row["value_exact"], "1/3")
            self.assertEqual(row["signed_value_exact"], "")
            self.assertIn("1595-10-?", row["source_dates"])
            self.assertIn("anchor day 4", row["source_dates"])
            previous = (output / "manifest.json").read_bytes()
            with self.assertRaisesRegex(ValueError, "coverage"):
                search.build(asset, output, release | {"quantities": 4}, registry)
            with self.assertRaisesRegex(ValueError, "checksum"):
                search.build(
                    asset,
                    output,
                    release | {"output_hashes": {"tychonides.csv.gz": "wrong"}},
                    registry,
                )
            self.assertEqual(previous, (output / "manifest.json").read_bytes())
            rebuilt = search.build(asset, output, release, registry, chunk_size=3)
            self.assertFalse((output / first["file"]).exists())
            self.assertEqual(rebuilt["total"], 3)

    @unittest.skipUnless(os.environ.get("TYCHONIDES_CATALOG"), "needs the release database")
    def test_sample_from_each_source_matches_sqlite(self):
        index = json.loads((search.OUTPUT / "manifest.json").read_bytes())
        fields = (
            "id",
            "expression",
            "subject",
            "quantity",
            "role",
            "reference_object",
            "status",
            "unit",
            "value_exact",
            "signed_value_exact",
            "source_url",
            "source_page_url",
        )
        uri = Path(os.environ["TYCHONIDES_CATALOG"]).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            for source in index["sources"]:
                chunk = source["chunks"][-1]
                with gzip.open(search.OUTPUT / chunk["file"], "rt", encoding="utf-8") as stream:
                    record = dict(zip(search.FIELDS, json.load(stream)[-1], strict=True))
                actual = db.execute(
                    "SELECT " + ",".join(fields) + " FROM catalogue WHERE id=? AND source_id=?",
                    (record["id"], source["id"]),
                ).fetchone()
                self.assertIsNotNone(actual)
                self.assertEqual(
                    [record[k] for k in fields], ["" if v is None else str(v) for v in actual]
                )
