"""Reviewed revisions keep every printed value and every earlier interpretation."""

from fractions import Fraction
import hashlib
import json
import sqlite3
import unittest

from src.catalog_release import CSV_COLUMNS, SCHEMA, encoded
from src.catalog_revisions import (
    DATE_REVISION,
    EDITION_READING,
    READING_REVISION,
    REVIEWED_KINDS,
    apply_date_revisions,
    apply_edition_readings,
    apply_reading_revisions,
    carried,
    restore_sign_origins,
)
from src.csv_projection import PUBLISHED_REVIEWS, project_csv
from src.normalization import normalize_quantity

SOURCE = "tycho-oo-12"
OLD = "context-v12-" + "0" * 20
SCOPE = "scope"
LINES = [
    "| Observed altitude of the Sun [Altit. ⊙ obſeruata] | 37° 13′ 40″ |",
    "| Refraction, to be removed [Refractio auferenda] | 0′ 23″ |",
    "| | 37°" + chr(0xA0) + "13′" + chr(0x202F) + "17″ |",  # no-break spaces, as in the editions
    "**In the month of March, in the year 1590.** [MENSE MARTIO ANNI 1590.]",
    "| 4 | 2^h^ 46½^m^ [2 46½] | 51° 59′ 35″ |",
    "| 8 51 | 2° 45½′ |",
    "its longitude from the mean equinox is composed as 5s 9° 9′ 25″, aggregated as 6° 24⅓′ nearly.",
    "the distance between the limits, which is 3° 15′ of the circle.",
    "there come 2 days 2 hours 11⅗, and the interval of 733,805 days 16h 54′ 13″ holds them.",
    "| 19 | 1 | 27 | 33 | 20 | 41 | 24 [recte: 4] |",
    "the year holds 365 days, 5^h^ 56^m^ 53^s^; at its least it adds to these a further 24^m^ 38^s^.",
    "| The first star | 7^h^ | 12^m^ |",
    "| The second star | | 29^m^ |",
    "the month runs to 29 days, 12^h^ 44^m^ 3^s^ 10‴ 58⁗ [recte: 38⁗] 10^v^.",
    "| From the Prutenic, Mästlin's [E Prutenico Mæſtlini] | 51° 59′ 35″ | 2° 45½′ |",
    "| From our Tables [Ex Tabulis noſtris] | 2° 45½′ |",
    "the pole at 55° 54½′ was lessened here by ⅙′ on purpose.",
    "| 28 | 18° 36⅙′ | 28° 15′ | 18° 36½′ | ⅓ + |",
    "the arc 4° 5 [recte: 15]′ 34″ answers to it, and the other 2° 33 [recte: 38?]′ 3″ nearly.",
    "| 6 | 24 | 1 33 | 3 59 [recte: 2 59] |",
    "| 7 | 51° 4[?]′ |",
    "the Moon then stands 11 semidiameters and 22½ sixtieths [recte: 10 /22½] from the Earth.",
    "| III | 1585 | ♌ 21 35⅙ | ♌ 21 37 |",
    "| Northern Pan of Libra | 13° 35¼′ ♍ [recte: ♏] | the Sun in 15° 21½′ ♐ [recte: ♑?] |",
    "| 9 | 25[?]′ [recte: 53′, per the book's errata] | 6′ 56″ | 25 [recte: 52]′ 3[?]″ |",
    "On the same day, at 8⅔ h, the mean motion of the Sun was 5° 7′ 26″.",
    "- Equated anomaly of the eccentric — 5 58 38 [recte: 5 57 38 — Corrigenda, p. 430]",
    "which gives an annual motion of 30″ 107/171 [recte: 50″ 107/171] for the star.",
    "| 5 | 0 0 12. | 0 0 2. [recte: 0 1 2.] |",
    "| 9999619 | 1. 4 [recte: 0. 4] |",
    "| 3 | 15 43 33 ♉ [recte: 15 43 13 ♉ — Corrigenda, p. 430] |",
    "| 8 | 4 | ♋ [recte: ♑] 0° 9′ | ♒ | ♍ [Virgo] [recte: ♏?] |",
    "| 9 | 5 | 1° 0′ | 1 | 17° 6½′ |",
    "| Longomōt. | ♐ [recte: ♏] 1 | 58 | 0 |",
]
TEXT = "\n".join(LINES)
EDITIONS = {SOURCE: {"sha256": hashlib.sha256(TEXT.encode()).hexdigest(), "lines": LINES}}
READINGS = (
    # name, expression, quantity, role, subject, arcseconds, event, locus
    ("observed", "37° 13′ 40″", "altitude", "recorded_reading", "Sun", "134020", None, None),
    ("refraction", "0′ 23″", "refraction_angle", "historical_correction", "Sun", "23", None, None),
    (
        "result",
        "37° 13′ 17″",
        "refraction_angle",
        "historical_correction",
        "Sun",
        "133997",
        None,
        None,
    ),
    ("march", "51° 59′ 35″", "altitude", "recorded_reading", "Venus", "187175", "event-a", "l1"),
    (
        "clock",
        "2^h^ 46½^m^",
        "recorded_clock",
        "recorded_clock",
        "observing clock",
        None,
        "event-a",
        "l1",
    ),
    ("december", "2° 45½′", "altitude", "recorded_reading", "Venus", "9930", None, "l2"),
)


def reading(name):
    return "assertion-v12-" + name


def stated(identifier, month, day, daypart=None):
    return dict(
        id=identifier,
        volume=12,
        year=1590,
        month=month,
        day=day,
        daypart=daypart,
        calendar="Julian",
        day_origin=None,
        component_status="complete_named_components",
        claim_basis="reviewed_source_context",
        calendar_validation="not_performed",
        accepted_observing_date=None,
        absolute_timestamp=None,
    )


def database():
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    db.execute("INSERT INTO sources VALUES (?,?,?,?,?,?,?)", (SOURCE, "", "", "", "", 12, "{}"))
    claim = stated(OLD, 12, 20)
    db.execute("INSERT INTO dates VALUES (?,?)", (OLD, encoded(claim)))
    db.execute(
        "INSERT INTO contexts VALUES (?,?,?,?,?,?)",
        (OLD, SCOPE, "recorded_date", '{"day":20,"month":12,"year":1590}', SOURCE, "{}"),
    )
    db.execute("INSERT INTO groups VALUES ('event-a',NULL,NULL,'{\"flags\":[]}')")
    db.execute("INSERT INTO group_dates VALUES ('event-a',?)", (OLD,))
    db.execute("INSERT INTO group_contexts VALUES ('event-a',?,?)", (OLD, SCOPE))
    for locus in ("l1", "l2"):
        record = dict(id=locus, context_ids=[dict(context_id=OLD, scope_id=SCOPE)])
        db.execute(
            "INSERT INTO source_loci VALUES (?,?,?,?,?)",
            (locus, SOURCE, 69, "mapped_source_page", encoded(record)),
        )
        db.execute("INSERT INTO locus_contexts VALUES (?,?,?)", (locus, OLD, SCOPE))
    for name, expression, quantity, role, subject, value, event, locus in READINGS:
        identifier = reading(name)
        degree, minute, second = (
            expression.replace("°", "′").replace("″", "").split("′") + [""] * 3
        )[:3]
        components = (
            {}
            if value is None
            else {
                key: part.strip()
                for key, part in (("degree", degree), ("arcminute", minute), ("arcsecond", second))
                if part.strip()
            }
        )
        if value is not None and "°" not in expression:
            components = {"arcminute": "0", "arcsecond": "23"}
        normalized = dict(
            status="exact" if value else "unsupported",
            unit="arcsecond" if value else "second_of_time",
            magnitude=value,
            signed_magnitude=None,
        )
        original = dict(
            id=identifier,
            volume=12,
            printed_page=12,
            quantity=quantity,
            subject=subject,
            reference=None,
            role=role,
            direction=None,
            flags=["not_an_additional_raw_reading"],
            normalized=normalized,
            source_date_claim_ids=[OLD] if locus else [],
        )
        db.execute(
            "INSERT INTO quantities VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                identifier,
                12,
                12,
                expression,
                role,
                event,
                None,
                encoded(original),
                encoded(components),
                "{}",
                SOURCE,
                None,
                identifier,
                None,
                "{}",
                None,
            ),
        )
        db.execute(
            "INSERT INTO interpretations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                identifier,
                0,
                quantity,
                subject,
                None,
                normalized["status"],
                normalized["unit"],
                value,
                None,
                encoded(normalized),
                encoded(components),
                '["not_an_additional_raw_reading"]',
                None,
            ),
        )
        if locus:
            db.execute("INSERT INTO quantity_dates VALUES (?,?)", (identifier, OLD))
            db.execute("INSERT INTO quantity_contexts VALUES (?,?,?)", (identifier, OLD, SCOPE))
            db.execute("INSERT INTO locus_quantities VALUES (?,?)", (locus, identifier))
    db.commit()
    return db


class DatabaseCase(unittest.TestCase):
    def database(self):
        db = database()
        self.addCleanup(db.close)
        return db


def retyping(**changes):
    decision = dict(
        quantity_id=reading("result"),
        source_id=SOURCE,
        printed_page=12,
        source_expression="37° 13′ 17″",
        version=0,
        edition_sha256=EDITIONS[SOURCE]["sha256"],
        previous=dict(
            quantity="refraction_angle", subject="Sun", reference=None, role="historical_correction"
        ),
        revised=dict(quantity="altitude", subject="Sun", reference=None, role="reduction"),
        reckoning=[
            dict(quantity_id=reading("observed"), sign=1),
            dict(quantity_id=reading("refraction"), sign=-1),
        ],
        basis=dict(
            kind="printed_reckoning",
            label="Refractio auferenda",
            lines=[1, 2, 3],
            statement="The unlabeled row is the observed altitude less the refraction above it.",
        ),
    )
    decision.update(changes)
    return decision


def southward(**changes):
    decision = dict(
        quantity_id=reading("december"),
        source_id=SOURCE,
        printed_page=12,
        source_expression="2° 45½′",
        version=0,
        edition_sha256=EDITIONS[SOURCE]["sha256"],
        previous=dict(
            quantity="altitude", subject="Venus", reference=None, role="recorded_reading"
        ),
        revised=dict(
            quantity="declination", subject="Venus", reference=None, role="recorded_coordinate"
        ),
        direction=dict(previous=None, revised="south", label="8 51"),
        basis=dict(
            kind="printed_label",
            label="8 51",
            lines=[6],
            statement="The row names the declination and prints it on this side of the equator.",
        ),
    )
    decision.update(changes)
    return decision


def redating(**changes):
    decision = dict(
        source_id=SOURCE,
        edition_sha256=EDITIONS[SOURCE]["sha256"],
        previous_date_claim_id=OLD,
        date=dict(year=1590, month=3, day=4, daypart_original="VESPERI"),
        quantity_ids=[reading("march"), reading("clock")],
        group_ids=["event-a"],
        basis=dict(
            kind="printed_table_column",
            label="MENSE MARTIO ANNI 1590",
            lines=[4, 5],
            statement="The table is headed March 1590 and its first column gives the day.",
        ),
    )
    decision.update(changes)
    return decision


def exported(db, name):
    return next(iter(project_csv(db, CSV_COLUMNS, identifier=reading(name))))


class ProjectionTests(DatabaseCase):
    def test_a_review_of_another_kind_leaves_the_row_as_the_source_recorded_it(self):
        db = self.database()
        identifier = reading("observed")
        recorded = db.execute("SELECT original_json FROM quantities WHERE id=?", (identifier,))
        original = json.loads(recorded.fetchone()[0])
        original["direction"] = "north"
        with db:
            db.execute(
                "UPDATE quantities SET original_json=? WHERE id=?", (encoded(original), identifier)
            )
            db.execute(
                "UPDATE interpretations SET revision_json=? WHERE quantity_id=?",
                ('{"kind":"source_quantity_classification"}', identifier),
            )
        row = exported(db, "observed")
        self.assertEqual(row["direction"], "north")
        self.assertNotIn("interpretation_review", json.loads(row["scientific_metadata_json"]))

    def test_every_reviewed_revision_is_published_with_its_row(self):
        self.assertLessEqual({READING_REVISION, DATE_REVISION}, PUBLISHED_REVIEWS)
        self.assertLessEqual(set(REVIEWED_KINDS), PUBLISHED_REVIEWS)


class ReadingRevisionTests(DatabaseCase):
    def test_retyping_a_previously_unassigned_clock_preserves_its_seconds(self):
        db = self.database()
        key = reading("clock")
        components = encoded({"hour": "2", "minute": "93/2"})
        normalized = encoded(dict(status="exact", unit="second_of_time", magnitude="9990"))
        db.execute(
            """UPDATE interpretations SET quantity='unclassified_time',status='exact',
               components_json=?,normalized_json=?,value_exact=? WHERE quantity_id=?""",
            (components, normalized, "9990", key),
        )
        before = dict(
            quantity="unclassified_time",
            subject="observing clock",
            reference=None,
            role="recorded_clock",
        )
        decision = dict(
            quantity_id=key,
            source_id=SOURCE,
            edition_sha256=EDITIONS[SOURCE]["sha256"],
            source_expression="2^h^ 46½^m^",
            printed_page=12,
            version=0,
            previous=before,
            revised=dict(before, quantity="recorded_clock"),
            basis=dict(
                kind="printed_table_column",
                label="2^h^ 46½^m^",
                lines=[5],
                statement="The observing row gives this time beside its measured angle.",
            ),
        )
        db.execute("UPDATE interpretations SET value_exact='9900' WHERE quantity_id=?", (key,))
        with self.assertRaisesRegex(ValueError, "cannot change the printed value"):
            apply_reading_revisions(db, [decision], EDITIONS)
        db.execute("UPDATE interpretations SET value_exact='9990' WHERE quantity_id=?", (key,))
        apply_reading_revisions(db, [decision], EDITIONS)
        self.assertEqual(
            db.execute(
                "SELECT quantity,unit,value_exact FROM catalogue WHERE id=?", (key,)
            ).fetchone(),
            ("recorded_clock", "second_of_time", "9990"),
        )

    def test_retyping_uses_the_flags_of_the_selected_interpretation(self):
        db = self.database()
        identifier = reading("result")
        db.execute(
            """UPDATE quantities SET original_json=json_set(original_json,
                   '$.flags',json('["source_notation_unresolved"]')) WHERE id=?""",
            (identifier,),
        )
        db.execute(
            """INSERT INTO interpretations
               SELECT quantity_id,1,quantity,subject,reference_object,status,unit,
                      value_exact,signed_value_exact,normalized_json,components_json,
                      flags_json,'{"kind":"log_reading_interpretation"}'
               FROM interpretations WHERE quantity_id=?""",
            (identifier,),
        )
        self.assertEqual(apply_reading_revisions(db, [retyping(version=1)], EDITIONS), [identifier])

    def test_retyped_reading_keeps_its_value_and_its_earlier_interpretation(self):
        db = self.database()
        before = db.execute("SELECT * FROM quantities ORDER BY id").fetchall()
        with db:
            self.assertEqual(
                apply_reading_revisions(db, [retyping()], EDITIONS), [reading("result")]
            )
        self.assertEqual(db.execute("SELECT * FROM quantities ORDER BY id").fetchall(), before)
        versions = db.execute(
            "SELECT version,quantity,value_exact FROM interpretations WHERE quantity_id=? ORDER BY 1",
            (reading("result"),),
        ).fetchall()
        self.assertEqual(versions, [(0, "refraction_angle", "133997"), (1, "altitude", "133997")])
        row = exported(db, "result")
        self.assertEqual(
            (row["quantity"], row["role"], row["original_quantity"], row["interpretation_version"]),
            ("altitude", "reduction", "refraction_angle", 1),
        )
        review = json.loads(row["scientific_metadata_json"])["interpretation_review"]
        self.assertEqual(review["kind"], READING_REVISION)
        self.assertEqual(review["basis"]["source_label"], "Refractio auferenda")
        # The edition's own text and fingerprint stay out of the catalogue.
        self.assertNotIn("lines", review["basis"])
        self.assertNotIn(EDITIONS[SOURCE]["sha256"], encoded(review))

    def test_revisions_that_the_page_does_not_support_are_rejected(self):
        cases = (
            (dict(version=1), "frozen reading"),
            (dict(source_expression="37° 13′ 18″"), "frozen reading"),
            (
                dict(
                    revised=dict(
                        quantity="recorded_clock", subject="Sun", reference=None, role="reduction"
                    )
                ),
                "cannot change the printed value",
            ),
            (dict(reckoning=[dict(quantity_id=reading("observed"), sign=1)]), "does not close"),
            (dict(edition_sha256="0" * 64), "printed evidence"),
            (
                dict(basis=dict(retyping()["basis"], label="Parallaxis addenda")),
                "do not print the reviewed label",
            ),
            (
                dict(basis=dict(retyping()["basis"], lines=[1, 2])),
                "do not print the reviewed label",
            ),
            (dict(withdrawn_flags=["historical_parallax_not_detection"]), "Withdrawn flag"),
        )
        for changes, message in cases:
            db = self.database()
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, message):
                apply_reading_revisions(db, [retyping(**changes)], EDITIONS)

    def test_a_reading_is_revised_once_per_review(self):
        db = self.database()
        with self.assertRaisesRegex(ValueError, "frozen reading"):
            apply_reading_revisions(db, [retyping(), retyping()], EDITIONS)

    def test_a_printed_direction_is_set_and_one_printed_for_another_value_is_dropped(self):
        db = self.database()
        south = southward()
        with db:
            apply_reading_revisions(db, [south], EDITIONS)
        row = exported(db, "december")
        self.assertEqual(
            (row["quantity"], row["direction"], row["value_exact"], row["signed_value_exact"]),
            ("declination", "south", "9930", "-9930"),
        )
        review = json.loads(row["scientific_metadata_json"])["interpretation_review"]
        self.assertEqual((review["previous_direction"], review["direction_label"]), (None, "8 51"))
        back = dict(
            south,
            version=1,
            previous=south["revised"],
            revised=south["previous"],
            direction=dict(previous="south", revised=None, label="8 51"),
        )
        with db:
            apply_reading_revisions(db, [back], EDITIONS)
        row = exported(db, "december")
        self.assertEqual(
            (row["quantity"], row["direction"], row["value_exact"], row["signed_value_exact"]),
            ("altitude", None, "9930", None),
        )

    def test_a_direction_the_page_does_not_print_is_rejected(self):
        cases = (
            (dict(previous="north", revised="south", label="8 51"), "Direction revision"),
            (dict(previous=None, revised=None, label="8 51"), "Direction revision"),
            (dict(previous=None, revised="east", label="8 51"), "Direction revision"),
            (
                dict(previous=None, revised="south", label="south"),
                "do not print the reviewed label",
            ),
        )
        for direction, message in cases:
            db = self.database()
            with self.subTest(direction=direction), self.assertRaisesRegex(ValueError, message):
                apply_reading_revisions(db, [southward(direction=direction)], EDITIONS)


NAMELESS = dict(model_name=None, source_model_label=None, source_model_attribution=None)
PLACE = dict(quantity="altitude", subject="Venus", reference=None)


def attributing(**changes):
    decision = dict(
        quantity_id=reading("december"),
        source_id=SOURCE,
        printed_page=12,
        source_expression="2° 45½′",
        version=0,
        edition_sha256=EDITIONS[SOURCE]["sha256"],
        previous=dict(PLACE, role="recorded_reading"),
        revised=dict(PLACE, role="historical_prediction"),
        model=dict(previous=NAMELESS, revised=dict(NAMELESS, model_name="Maestlin")),
        basis=dict(
            kind="printed_table_column",
            label="Mästlin's",
            lines=[15],
            statement="The row gives the place from the ephemerides of Mästlin.",
        ),
    )
    decision.update(changes)
    return decision


def typing_only(**changes):
    decision = attributing(**changes)
    del decision["model"]
    return decision


def published_model(db, name):
    row = exported(db, name)
    return row, json.loads(row["scientific_metadata_json"])


class ModelAttributionTests(DatabaseCase):
    def test_a_place_takes_the_model_that_its_label_names(self):
        db = self.database()
        before = db.execute("SELECT * FROM quantities ORDER BY id").fetchall()
        with db:
            apply_reading_revisions(db, [attributing()], EDITIONS)
        self.assertEqual(db.execute("SELECT * FROM quantities ORDER BY id").fetchall(), before)
        row, metadata = published_model(db, "december")
        self.assertEqual(
            (row["role"], row["interpretation_version"], metadata["model_name"]),
            ("historical_prediction", 1, "Maestlin"),
        )
        review = metadata["interpretation_review"]
        self.assertEqual(review["model_name"], "Maestlin")
        self.assertEqual(
            review["previous_model"],
            {"model_name": None, "source_model_label": None, "source_model_attribution": None},
        )
        self.assertEqual(review["basis"]["source_label"], "Mästlin's")

    def test_a_model_is_named_where_nothing_else_changes(self):
        db = self.database()
        prediction = dict(PLACE, role="historical_prediction")
        with db:
            apply_reading_revisions(db, [typing_only()], EDITIONS)
            apply_reading_revisions(
                db, [attributing(version=1, previous=prediction, revised=prediction)], EDITIONS
            )
        row, metadata = published_model(db, "december")
        self.assertEqual(
            (row["role"], row["interpretation_version"], metadata["model_name"]),
            ("historical_prediction", 2, "Maestlin"),
        )
        with self.assertRaisesRegex(ValueError, "frozen reading"):
            apply_reading_revisions(
                db, [typing_only(version=2, previous=prediction, revised=prediction)], EDITIONS
            )

    def test_a_source_that_the_page_leaves_unnamed_keeps_its_wording(self):
        db = self.database()
        unnamed = dict(
            model_name=None,
            source_model_label="our Tables",
            source_model_attribution="unnamed_as_stated",
        )
        decision = attributing(
            model=dict(previous=NAMELESS, revised=unnamed),
            basis=dict(attributing()["basis"], label="From our Tables", lines=[16]),
        )
        with db:
            apply_reading_revisions(db, [decision], EDITIONS)
        _, metadata = published_model(db, "december")
        self.assertEqual(
            (
                metadata["model_name"],
                metadata["source_model_label"],
                metadata["source_model_attribution"],
            ),
            (None, "our Tables", "unnamed_as_stated"),
        )

    def test_attributions_that_the_page_does_not_support_are_rejected(self):
        maestlin = dict(NAMELESS, model_name="Maestlin")
        ours = dict(NAMELESS, source_model_label="our Tables")
        cases = (
            (
                dict(model=dict(previous=dict(NAMELESS, model_name="Prutenic"), revised=maestlin)),
                "Model",
            ),
            (dict(model=dict(previous=NAMELESS, revised=NAMELESS)), "Model"),
            (dict(model=dict(previous=NAMELESS, revised=dict(model_name="Maestlin"))), "Model"),
            (dict(model=dict(previous=NAMELESS, revised=dict(NAMELESS, model_name=" "))), "Model"),
            (
                dict(
                    model=dict(
                        previous=NAMELESS,
                        revised=dict(maestlin, source_model_attribution="unnamed_as_stated"),
                    )
                ),
                "Model",
            ),
            (
                dict(
                    model=dict(
                        previous=NAMELESS,
                        revised=dict(NAMELESS, source_model_attribution="unnamed_as_stated"),
                    )
                ),
                "Model",
            ),
            (dict(model=dict(previous=NAMELESS, revised=ours)), "Model"),
            (
                dict(
                    model=dict(
                        previous=NAMELESS, revised=dict(ours, source_model_attribution="guessed")
                    )
                ),
                "Model",
            ),
            (dict(revised=dict(PLACE, role="repeated_reading")), "Model"),
            (
                dict(
                    model=dict(
                        previous=NAMELESS,
                        revised=dict(ours, source_model_attribution="unnamed_as_stated"),
                    )
                ),
                "do not print the reviewed label",
            ),
        )
        for changes, message in cases:
            db = self.database()
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, message):
                apply_reading_revisions(db, [attributing(**changes)], EDITIONS)

    def test_a_later_date_revision_keeps_the_named_model(self):
        db = self.database()
        named = attributing(quantity_id=reading("march"), source_expression="51° 59′ 35″")
        with db:
            apply_reading_revisions(db, [named], EDITIONS)
            apply_date_revisions(db, [redating()], EDITIONS)
        row, metadata = published_model(db, "march")
        self.assertEqual((row["interpretation_version"], metadata["model_name"]), (2, "Maestlin"))
        self.assertEqual(json.loads(row["date_claims_json"])[0]["day"], 4)

    def test_a_recorded_model_stays_until_a_review_replaces_it(self):
        db = self.database()
        identifier = reading("december")
        recorded = db.execute("SELECT original_json FROM quantities WHERE id=?", (identifier,))
        original = dict(json.loads(recorded.fetchone()[0]), model_name="Alphonsine")
        prediction = dict(PLACE, role="historical_prediction")
        with db:
            db.execute(
                "UPDATE quantities SET original_json=?, scientific_metadata_json=? WHERE id=?",
                (encoded(original), '{"model_name":"Alphonsine"}', identifier),
            )
            apply_reading_revisions(db, [typing_only()], EDITIONS)
        _, metadata = published_model(db, "december")
        self.assertEqual(metadata["model_name"], "Alphonsine")
        self.assertNotIn("model_name", metadata["interpretation_review"])
        replaced = attributing(
            version=1,
            previous=prediction,
            revised=prediction,
            model=dict(
                previous=dict(NAMELESS, model_name="Alphonsine"),
                revised=dict(NAMELESS, model_name="Maestlin"),
            ),
        )
        with db:
            apply_reading_revisions(db, [replaced], EDITIONS)
        _, metadata = published_model(db, "december")
        self.assertEqual(metadata["model_name"], "Maestlin")
        self.assertEqual(
            metadata["interpretation_review"]["previous_model"]["model_name"], "Alphonsine"
        )

    def test_the_catalogue_states_the_model_of_the_current_interpretation(self):
        db = self.database()
        identifier = reading("december")

        def shown():
            stated = db.execute("SELECT model_name FROM catalogue WHERE id=?", (identifier,))
            return stated.fetchone()[0]

        self.assertIsNone(shown())
        recorded = db.execute("SELECT original_json FROM quantities WHERE id=?", (identifier,))
        original = dict(json.loads(recorded.fetchone()[0]), model_name="Alphonsine")
        with db:
            db.execute(
                "UPDATE quantities SET original_json=? WHERE id=?", (encoded(original), identifier)
            )
            apply_reading_revisions(db, [typing_only()], EDITIONS)
        self.assertEqual(shown(), "Alphonsine")
        prediction = dict(PLACE, role="historical_prediction")
        named = dict(previous=prediction, revised=prediction)
        renamed = dict(
            previous=dict(NAMELESS, model_name="Alphonsine"),
            revised=dict(NAMELESS, model_name="Maestlin"),
        )
        with db:
            apply_reading_revisions(db, [attributing(version=1, model=renamed, **named)], EDITIONS)
        self.assertEqual(shown(), "Maestlin")
        # A review that leaves the source unnamed withdraws the name; the recorded one stays out.
        unnamed = dict(
            previous=renamed["revised"],
            revised=dict(
                model_name=None,
                source_model_label="our Tables",
                source_model_attribution="unnamed_as_stated",
            ),
        )
        basis = dict(attributing()["basis"], label="From our Tables", lines=[16])
        with db:
            apply_reading_revisions(
                db, [attributing(version=2, model=unnamed, basis=basis, **named)], EDITIONS
            )
        self.assertIsNone(shown())


CALCULATION = dict(
    quantity="calculation_angle",
    subject="Saturn calculation",
    reference=None,
    role="historical_input",
)


ELAPSED = dict(CALCULATION, quantity="clock_elapsed_time")
COUNT = dict(CALCULATION, quantity="source_scalar")


def from_text(
    db, name, expression, value, components, event=None, typing=None, unit="arcsecond", page=12
):
    """Add a reading from running text. It is a calculation angle unless typed otherwise."""
    identifier = reading(name)
    typing = typing or CALCULATION
    normalized = dict(status="exact", unit=unit, magnitude=value, signed_magnitude=None)
    original = dict(
        typing,
        id=identifier,
        volume=12,
        printed_page=page,
        direction=None,
        flags=["not_an_additional_raw_reading"],
        normalized=normalized,
        source_date_claim_ids=[],
    )
    db.execute(
        "INSERT INTO quantities VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            identifier,
            12,
            page,
            expression,
            typing["role"],
            event,
            None,
            encoded(original),
            encoded(components),
            "{}",
            SOURCE,
            None,
            identifier,
            None,
            "{}",
            None,
        ),
    )
    db.execute(
        "INSERT INTO interpretations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            identifier,
            0,
            typing["quantity"],
            typing["subject"],
            None,
            "exact",
            unit,
            value,
            None,
            encoded(normalized),
            encoded(components),
            '["not_an_additional_raw_reading"]',
            None,
        ),
    )


def completing(name="composed", **changes):
    decision = dict(
        quantity_id=reading(name),
        source_id=SOURCE,
        printed_page=12,
        source_expression="9° 9′ 25″",
        version=0,
        edition_sha256=EDITIONS[SOURCE]["sha256"],
        expression="5s 9° 9′ 25″",
        components=dict(sign_count="5", degree="9", arcminute="9", arcsecond="25"),
        previous=dict(CALCULATION),
        revised=dict(CALCULATION),
        basis=dict(
            kind="printed_expression",
            label="composed as 5s 9° 9′ 25″",
            lines=[7],
            statement="The line prints a count of signs before the degrees.",
        ),
    )
    decision.update(changes)
    return decision


def merging(**changes):
    decision = completing(
        "minutes",
        source_expression="15′",
        expression="3° 15′",
        components=dict(degree="3", arcminute="15"),
        absorbed=[reading("degrees")],
        basis=dict(
            kind="printed_expression",
            label="which is 3° 15′ of the circle",
            lines=[8],
            statement="The line prints the degrees and the minutes as one distance.",
        ),
    )
    decision.update(changes)
    return decision


YEAR = dict(day="365", hour="5", minute="24", second="38")
CLOCK = dict(hour="7", minute="29")
MONTH_FIRST = "29 days, 12^h^ 44^m^ 3^s^ 10‴ 58⁗"
MONTH = dict(
    day="29", hour="12", minute="44", second="3", time_third="10", time_fourth="58", time_fifth="10"
)


def in_parts(name, first, parts, components, lines, **changes):
    decision = completing(
        name,
        source_expression=first,
        expression=" … ".join(parts),
        parts=parts,
        components=components,
        previous=dict(ELAPSED),
        revised=dict(ELAPSED),
        basis=dict(
            kind="printed_expression",
            label=parts[0],
            lines=lines,
            statement="The page prints this value in parts with other text between them.",
        ),
    )
    decision.update(changes)
    return decision


class EditionReadingTests(DatabaseCase):
    def database(self):
        db = super().database()
        with db:
            from_text(
                db,
                "composed",
                "9° 9′ 25″",
                "32965",
                dict(degree="9", arcminute="9", arcsecond="25"),
            )
            from_text(db, "sum", "6° 24¼′", "23055", dict(degree="6", arcminute="24 1/4"))
            from_text(db, "minutes", "15′", "900", dict(arcminute="15"))
            from_text(db, "degrees", "3°", "10800", dict(degree="3"))
        return db

    def current(self, db, name):
        return db.execute(
            "SELECT expression,version,value_exact,status,unit FROM catalogue WHERE id=?",
            (reading(name),),
        ).fetchone()

    def test_a_part_of_a_printed_expression_is_completed_from_its_line(self):
        db = self.database()
        with db:
            revised, absorbed = apply_edition_readings(db, [completing()], EDITIONS)
        self.assertEqual((revised, absorbed), ([reading("composed")], []))
        self.assertEqual(
            self.current(db, "composed"), ("5s 9° 9′ 25″", 1, "572965", "exact", "arcsecond")
        )
        intake = db.execute(
            "SELECT q.expression,i.value_exact FROM quantities q JOIN interpretations i "
            "ON i.quantity_id=q.id AND i.version=0 WHERE q.id=?",
            (reading("composed"),),
        ).fetchone()
        self.assertEqual(intake, ("9° 9′ 25″", "32965"))
        review = json.loads(exported(db, "composed")["scientific_metadata_json"])[
            "interpretation_review"
        ]
        self.assertEqual(review["kind"], EDITION_READING)
        self.assertEqual(review["previous_source_expression"], "9° 9′ 25″")
        self.assertEqual(review["previous_value_exact"], "32965")
        self.assertEqual(review["basis"]["source_label"], "composed as 5s 9° 9′ 25″")

    def test_a_reading_the_edition_corrected_takes_the_printed_numerals(self):
        db = self.database()
        decision = completing(
            "sum",
            source_expression="6° 24¼′",
            expression="6° 24⅓′",
            components=dict(degree="6", arcminute="24 1/3"),
            basis=dict(
                kind="printed_expression",
                label="aggregated as 6° 24⅓′",
                lines=[7],
                statement="The edition now reads a third where it read a quarter.",
            ),
        )
        with db:
            apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual(self.current(db, "sum"), ("6° 24⅓′", 1, "23060", "exact", "arcsecond"))

    def test_table_revision_binds_the_heading_and_value_in_one_column(self):
        lines = ["| Angle | Difference |", "| 6° 24¼′ | 6° 24⅓′ |"]
        sha = hashlib.sha256("\n".join(lines).encode()).hexdigest()
        editions = {SOURCE: dict(sha256=sha, lines=lines)}
        decision = completing(
            "sum",
            source_expression="6° 24¼′",
            expression="6° 24⅓′",
            components=dict(degree="6", arcminute="24 1/3"),
            edition_sha256=sha,
            basis=dict(
                kind="printed_table_column",
                label="Difference",
                lines=[1, 2],
                statement="The neighboring angle also contains the earlier figure.",
            ),
        )
        for column in (0, 1, 3, True):
            with self.assertRaises(ValueError):
                apply_edition_readings(self.database(), [dict(decision, column=column)], editions)
        db = self.database()
        with db:
            apply_edition_readings(db, [dict(decision, column=2)], editions)
        self.assertEqual(self.current(db, "sum"), ("6° 24⅓′", 1, "23060", "exact", "arcsecond"))

    def test_the_end_of_a_longer_number_is_not_the_earlier_reading(self):
        db = self.database()
        with db:
            from_text(db, "lessened", "½′", "30", dict(arcminute="1/2"))
        decision = completing(
            "lessened",
            source_expression="½′",
            expression="⅙′",
            components=dict(arcminute="1/6"),
            basis=dict(
                kind="printed_expression",
                label="lessened here by ⅙′",
                lines=[17],
                statement="The edition now reads a sixth where it read a half.",
            ),
        )
        with db:
            apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual(self.current(db, "lessened"), ("⅙′", 1, "10", "exact", "arcsecond"))

    def places(self):
        """A row that printed one place twice, held as the sighted and the tabular reading."""
        db = self.database()
        half = dict(degree="18", arcminute="36 1/2")
        with db:
            from_text(db, "sighted", "18° 36½′", "66990", half)
            from_text(db, "tabular", "18° 36½′", "66990", half)
        return db

    def test_a_reading_changes_beside_a_record_that_still_holds_the_earlier_expression(self):
        decision = completing(
            "sighted",
            source_expression="18° 36½′",
            expression="18° 36⅙′",
            components=dict(degree="18", arcminute="36 1/6"),
            standing=[reading("tabular")],
            basis=dict(
                kind="printed_expression",
                label="| 18° 36⅙′ |",
                lines=[18],
                statement="The edition now reads a sixth in this cell; the tabular place keeps the half.",
            ),
        )
        db = self.places()
        with db:
            apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual(
            self.current(db, "sighted"), ("18° 36⅙′", 1, "66970", "exact", "arcsecond")
        )
        self.assertEqual(self.current(db, "tabular")[:3], ("18° 36½′", 0, "66990"))
        unexplained = (
            [],
            [reading("sum")],
            [reading("sighted")],
            [reading("tabular"), reading("tabular")],
        )
        for named in unexplained:
            with (
                self.subTest(named=named),
                self.assertRaisesRegex(ValueError, "still print the earlier"),
            ):
                apply_edition_readings(self.places(), [dict(decision, standing=named)], EDITIONS)

    def test_a_figure_with_the_editors_correction_takes_the_corrected_value(self):
        portion = dict(CALCULATION, quantity="proportional_minutes")
        share = dict(proportional_minute="41", proportional_second="24")
        arc = dict(degree="4", arcminute="5", arcsecond="34")
        month = " … ".join([MONTH_FIRST, "10^v^"])
        reach = dict(CALCULATION, quantity="distance_in_semidiameters")
        radii = dict(semidiameter="11", semidiameter_minute="22 1/2")
        stands = "11 semidiameters and 22½ sixtieths"
        cases = (
            ("reach", stands, radii, reach, "91/8", "source_semidiameter", 22,
             stands + " [recte: 10 /22½]", dict(radii, semidiameter="10"), "83/8"),
            # A cell with the mark after it, a mark inside a value, and one inside a value in parts.
            ("share", "41 | 24", share, portion, "69/100", "ratio", 10,
             "41 | 24 [recte: 4]", dict(share, proportional_second="4"), "154/225"),
            ("arc", "4° 5 … ′ 34″", arc, CALCULATION, "14734", "arcsecond", 19,
             "4° 5 [recte: 15]′ 34″", dict(arc, arcminute="15"), "15334"),
            ("month", month, MONTH, ELAPSED, "55111172749/21600", "second_of_time", 14,
             MONTH_FIRST + " [recte: 38⁗] 10^v^", dict(MONTH, time_fourth="38"), "55111172629/21600"),
        )  # fmt: skip
        for name, held, parts, typing, value, unit, line, whole, corrected, expected in cases:
            db = self.database()
            decision = completing(
                name,
                source_expression=held,
                expression=whole,
                components=corrected,
                previous=dict(typing),
                revised=dict(typing),
                basis=dict(
                    kind="printed_expression",
                    label=whole,
                    lines=[line],
                    statement="The editor corrects the printed figure, and the value follows him.",
                ),
            )
            with self.subTest(name=name), db:
                from_text(db, name, held, value, parts, typing=typing, unit=unit)
                apply_edition_readings(db, [decision], EDITIONS)
                self.assertEqual(self.current(db, name), (whole, 1, expected, "exact", unit))
                review = json.loads(exported(db, name)["scientific_metadata_json"])[
                    "interpretation_review"
                ]
                self.assertIs(review["editor_correction"], True)
                self.assertEqual(review["previous_value_exact"], value)

    def test_a_correction_stands_where_its_mark_does_and_a_queried_one_is_not_taken(self):
        arc = dict(degree="4", arcminute="5", arcsecond="34")
        other = dict(degree="2", arcminute="33", arcsecond="3")

        def deciding(name, held, whole, components):
            return completing(
                name,
                source_expression=held,
                expression=whole,
                components=components,
                basis=dict(
                    kind="printed_expression",
                    label=whole,
                    lines=[19],
                    statement="The line prints the figure with the editor's mark.",
                ),
            )

        def database():
            db = self.database()
            from_text(db, "arc", "4° 5 … ′ 34″", "14734", arc)
            from_text(db, "other", "2° 33 … ′ 3″", "9183", other)
            return db

        marked, queried = "4° 5 [recte: 15]′ 34″", "2° 33 [recte: 38?]′ 3″"
        db = database()
        with db:
            apply_edition_readings(
                db, [deciding("other", "2° 33 … ′ 3″", queried, other)], EDITIONS
            )
        self.assertEqual(self.current(db, "other"), (queried, 1, "9183", "exact", "arcsecond"))
        review = json.loads(exported(db, "other")["scientific_metadata_json"])[
            "interpretation_review"
        ]
        self.assertNotIn("editor_correction", review)
        cases = (
            ("the printed figure beside a sure mark", deciding("arc", "4° 5 … ′ 34″", marked, arc)),
            (
                "a correction moved to another place",
                deciding("arc", "4° 5 … ′ 34″", marked, dict(arc, degree="15")),
            ),
            (
                "a queried correction",
                deciding("other", "2° 33 … ′ 3″", queried, dict(other, arcminute="38")),
            ),
        )
        for name, decision in cases:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "Components differ"):
                apply_edition_readings(database(), [decision], EDITIONS)

    def unresolved(self, db, name, expression):
        """Add a reading that intake left without a value because its figure was queried."""
        from_text(db, name, expression, None, {})
        flags = '["not_an_additional_raw_reading","source_notation_unresolved"]'
        normalized = dict(
            status="unsupported", unit="arcsecond", magnitude=None, signed_magnitude=None
        )
        original = json.loads(
            db.execute(
                "SELECT original_json FROM quantities WHERE id=?", (reading(name),)
            ).fetchone()[0]
        )
        original.update(flags=json.loads(flags), normalized=normalized)
        db.execute(
            "UPDATE quantities SET original_json=? WHERE id=?", (encoded(original), reading(name))
        )
        db.execute(
            "UPDATE interpretations SET status='unsupported', flags_json=?, normalized_json=? "
            "WHERE quantity_id=?",
            (flags, encoded(normalized), reading(name)),
        )

    def test_a_queried_figure_takes_its_value_once_the_edition_settles_it(self):
        db = self.database()
        decision = completing(
            "cell",
            source_expression="3 59 [?]",
            expression="3 59 [recte: 2 59]",
            components=dict(degree="2", arcminute="59"),
            basis=dict(
                kind="printed_expression",
                label="3 59 [recte: 2 59]",
                lines=[20],
                statement="The edition no longer queries the figure and gives its correction.",
            ),
        )
        with db:
            self.unresolved(db, "cell", "3 59 [?]")
            apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual(
            self.current(db, "cell"), ("3 59 [recte: 2 59]", 1, "10740", "exact", "arcsecond")
        )
        flags = db.execute(
            "SELECT flags_json FROM interpretations WHERE quantity_id=? ORDER BY version",
            (reading("cell"),),
        ).fetchall()
        self.assertEqual(
            [json.loads(row[0]) for row in flags],
            [
                ["not_an_additional_raw_reading", "source_notation_unresolved"],
                ["not_an_additional_raw_reading"],
            ],
        )
        # A figure that the line still queries keeps no value.
        db = self.database()
        doubtful = completing(
            "doubt",
            source_expression="4[?]′",
            expression="51° 4[?]′",
            components=dict(degree="51", arcminute="4"),
            basis=dict(
                kind="printed_expression",
                label="51° 4[?]′",
                lines=[21],
                statement="The line prints the degrees before the queried minutes.",
            ),
        )
        with db:
            self.unresolved(db, "doubt", "4[?]′")
        with self.assertRaises(ValueError):
            apply_edition_readings(db, [doubtful], EDITIONS)

    def printed(self, name, expression, components, line, **changes):
        """A decision that reads the expression from one line."""
        return completing(
            name,
            source_expression=changes.pop("first", expression),
            expression=expression,
            components=components,
            basis=dict(
                kind="printed_expression",
                label=expression,
                lines=[line],
                statement="The line prints this expression.",
            ),
            **changes,
        )

    def review(self, db, name):
        return json.loads(exported(db, name)["scientific_metadata_json"])["interpretation_review"]

    def test_a_reading_that_already_shows_the_correction_takes_its_value(self):
        marked, corrected = "3 59 [recte: 2 59]", dict(degree="2", arcminute="59")
        db = self.database()
        with db:
            self.unresolved(db, "shown", marked)
            apply_edition_readings(db, [self.printed("shown", marked, corrected, 20)], EDITIONS)
        self.assertEqual(self.current(db, "shown"), (marked, 1, "10740", "exact", "arcsecond"))
        self.assertTrue(self.review(db, "shown")["editor_correction"])
        flags = db.execute(
            "SELECT flags_json FROM interpretations WHERE quantity_id=? AND version=1",
            (reading("shown"),),
        ).fetchone()[0]
        self.assertEqual(json.loads(flags), ["not_an_additional_raw_reading"])
        # A queried correction gives no value, and a reading with a value keeps it.
        queried, printed = "2° 33 [recte: 38?]′ 3″", dict(degree="2", arcminute="33", arcsecond="3")
        db = self.database()
        with db:
            self.unresolved(db, "asked", queried)
            from_text(db, "held", marked, "14340", dict(degree="3", arcminute="59"))
        for decision in (
            self.printed("asked", queried, printed, 19),
            self.printed("asked", queried, dict(printed, arcminute="38"), 19),
            self.printed("held", marked, corrected, 20),
        ):
            with self.subTest(decision=decision["quantity_id"]), self.assertRaises(ValueError):
                apply_edition_readings(db, [decision], EDITIONS)

    def test_a_correction_reaches_an_angle_counted_in_sixties_of_degrees(self):
        printed, marked = "5 58 38", "5 58 38 [recte: 5 57 38 — Corrigenda, p. 430]"
        db = self.database()
        with db:
            from_text(
                db, "anomaly", printed, "1291080", dict(sexagena="5", degree="58", arcminute="38")
            )
            decision = self.printed(
                "anomaly",
                marked,
                dict(sexagena="5", degree="57", arcminute="38"),
                27,
                first=printed,
            )
            apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual(self.current(db, "anomaly"), (marked, 1, "1287480", "exact", "arcsecond"))
        self.assertTrue(self.review(db, "anomaly")["editor_correction"])

    def test_a_fraction_after_the_unit_mark_of_its_number_is_corrected_with_it(self):
        printed, marked = "30″ 107/171", "30″ 107/171 [recte: 50″ 107/171]"
        db = self.database()
        with db:
            from_text(db, "motion", printed, "5237/171", dict(arcsecond="30 107/171"))
            decision = self.printed(
                "motion", marked, dict(arcsecond="50 107/171"), 28, first=printed
            )
            apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual(self.current(db, "motion"), (marked, 1, "8657/171", "exact", "arcsecond"))

    def test_a_reviewed_notation_reads_the_correction_as_it_reads_the_printed_figure(self):
        cases = (
            # A point after the last place of a table is a half of that place.
            (
                "tabular_dms_terminal_half",
                CALCULATION,
                "arcsecond",
                "0 0 2.",
                ("5/2", dict(degree="0", arcminute="0", arcsecond="2 1/2")),
                29,
                "0 0 2. [recte: 0 1 2.]",
                ("125/2", dict(degree="0", arcminute="1", arcsecond="2 1/2")),
            ),
            # A second number after the point counts tenths.
            (
                "paired_decimal_tenths",
                COUNT,
                "source_scalar",
                "1. 4",
                ("7/5", dict(scalar="7/5")),
                30,
                "1. 4 [recte: 0. 4]",
                ("2/5", dict(scalar="2/5")),
            ),
        )
        for notation, typing, unit, printed, held, line, marked, corrected in cases:
            for reviewed in (notation, None):
                db = self.database()
                with db:
                    from_text(
                        db,
                        "cell",
                        printed,
                        *held,
                        typing=dict(typing, source_unit_notation=reviewed),
                        unit=unit,
                    )
                decision = self.printed(
                    "cell",
                    marked,
                    corrected[1],
                    line,
                    first=printed,
                    previous=dict(typing),
                    revised=dict(typing),
                )
                with self.subTest(notation=notation, reviewed=reviewed):
                    if reviewed is None:
                        # Without the review of the notation the point is not a number.
                        with self.assertRaisesRegex(ValueError, "printed numerals"):
                            apply_edition_readings(db, [decision], EDITIONS)
                        continue
                    with db:
                        apply_edition_readings(db, [decision], EDITIONS)
                    self.assertEqual(
                        self.current(db, "cell"), (marked, 1, corrected[0], "exact", unit)
                    )

    def test_a_correction_of_the_whole_figure_settles_one_that_cannot_be_read(self):
        whole = "25[?]′ [recte: 53′, per the book's errata]"
        db = self.database()
        with db:
            self.unresolved(db, "blot", "25[?]′")
            decision = self.printed("blot", whole, dict(arcminute="53"), 25, first="25[?]′")
            apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual(self.current(db, "blot"), (whole, 1, "3180", "exact", "arcsecond"))
        flags = db.execute(
            "SELECT flags_json FROM interpretations WHERE quantity_id=? AND version=1",
            (reading("blot"),),
        ).fetchone()[0]
        self.assertEqual(json.loads(flags), ["not_an_additional_raw_reading"])
        # A figure that stays queried beside the corrected one keeps the reading open.
        part = "25 [recte: 52]′ 3[?]″"
        db = self.database()
        with db:
            self.unresolved(db, "part", "25′ 3[?]″")
        decision = self.printed(
            "part", part, dict(arcminute="52", arcsecond="3"), 25, first="25′ 3[?]″"
        )
        with self.assertRaises(ValueError):
            apply_edition_readings(db, [decision], EDITIONS)

    def test_an_alternative_that_the_edition_no_longer_gives_is_withdrawn(self):
        alternative = dict(CALCULATION, role="source_alternative")
        clock = dict(ELAPSED)
        seconds, motion = (
            dict(arcminute="6", arcsecond="56"),
            dict(degree="5", arcminute="7", arcsecond="26"),
        )
        emended = dict(sign_count="5", degree="7", arcminute="26", arcsecond="7")
        db = self.database()
        with db:
            # The first alternative stands in the event of its reading.
            from_text(db, "kept", "6′ 56″", "416", seconds, "event-a")
            from_text(db, "asked", "6′ 56″?", "416", seconds, "event-a", alternative)
            from_text(db, "motion", "5° 7′ 26″", "18446", motion)
            from_text(db, "emended", "5s 7° 26′ 7″", "566767", emended, typing=alternative)
            from_text(
                db, "evening", "8 h 40m", "31200", dict(hour="8", minute="40"), None, clock,
                "second_of_time",
            )  # fmt: skip
            from_text(
                db,
                "twin",
                "8⅔ h",
                "31200",
                dict(hour="8 2/3"),
                None,
                dict(clock, role="source_alternative"),
                "second_of_time",
            )
            for variant, of in (("asked", "kept"), ("emended", "motion"), ("twin", "evening")):
                db.execute(
                    "INSERT INTO quantity_links VALUES (?,?,'variant_of_id')",
                    (reading(variant), reading(of)),
                )
            decisions = [
                # The line no longer queries the figure.
                self.printed("kept", "6′ 56″", seconds, 25, withdrawn=[reading("asked")]),
                # The edition took its emendation back.
                self.printed("motion", "5° 7′ 26″", motion, 26, withdrawn=[reading("emended")]),
                # The reading now prints what the alternative gave.
                self.printed(
                    "evening",
                    "8⅔ h",
                    dict(hour="8 2/3"),
                    26,
                    first="8 h 40m",
                    previous=clock,
                    revised=clock,
                    withdrawn=[reading("twin")],
                ),
            ]
            # A connection that names its columns, as a caller may use.
            db.row_factory = sqlite3.Row
            revised, gone = apply_edition_readings(db, decisions, EDITIONS)
            db.row_factory = None
        self.assertEqual(revised, [reading(name) for name in ("kept", "motion", "evening")])
        self.assertEqual(gone, [reading(name) for name in ("asked", "emended", "twin")])
        self.assertEqual(self.current(db, "kept"), ("6′ 56″", 1, "416", "exact", "arcsecond"))
        self.assertEqual(
            self.current(db, "evening"), ("8⅔ h", 1, "31200", "exact", "second_of_time")
        )
        for name in ("asked", "emended", "twin"):
            for table, column in (("quantities", "id"), ("interpretations", "quantity_id")):
                left = db.execute(
                    f"SELECT count(*) FROM {table} WHERE {column}=?", (reading(name),)
                ).fetchone()[0]
                self.assertEqual(left, 0)
        self.assertEqual(
            [
                (record["id"], record["source_expression"], record["value_exact"])
                for record in self.review(db, "motion")["withdrawn_readings"]
            ],
            [(reading("emended"), "5s 7° 26′ 7″", "566767")],
        )
        self.assertEqual(db.execute("SELECT count(*) FROM quantity_links").fetchone()[0], 0)
        event = db.execute("SELECT event_id FROM quantities WHERE id=?", (reading("kept"),))
        self.assertEqual(event.fetchone()[0], "event-a")
        self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_only_an_alternative_that_the_line_no_longer_gives_is_withdrawn(self):
        alternative = dict(CALCULATION, role="source_alternative")
        seconds = dict(arcminute="6", arcsecond="56")

        def database():
            db = self.database()
            with db:
                from_text(db, "kept", "6′ 56″", "416", seconds)
                from_text(db, "reading", "6′ 56″?", "416", seconds)
                from_text(db, "printed", "53′", "3180", dict(arcminute="53"), typing=alternative)
                from_text(
                    db,
                    "loose",
                    "7′ 1″?",
                    "421",
                    dict(arcminute="7", arcsecond="1"),
                    typing=alternative,
                )
                # One in an event that the reading is not in.
                from_text(
                    db,
                    "apart",
                    "6′ 57″?",
                    "417",
                    dict(arcminute="6", arcsecond="57"),
                    "event-a",
                    alternative,
                )
                # Each is an alternative of the reading by its link, but for one, of another.
                for variant, of in (
                    ("reading", "kept"),
                    ("printed", "kept"),
                    ("loose", "sum"),
                    ("apart", "kept"),
                ):
                    db.execute(
                        "INSERT INTO quantity_links VALUES (?,?,'variant_of_id')",
                        (reading(variant), reading(of)),
                    )
            return db

        for name in ("reading", "printed", "loose", "apart", "kept"):
            decision = self.printed("kept", "6′ 56″", seconds, 25, withdrawn=[reading(name)])
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "no longer gives"):
                apply_edition_readings(database(), [decision], EDITIONS)

    def test_a_record_that_holds_the_rest_of_the_expression_is_merged(self):
        db = self.database()
        with db:
            absorbed = apply_edition_readings(db, [merging()], EDITIONS)[1]
        self.assertEqual(absorbed, [reading("degrees")])
        self.assertEqual(self.current(db, "minutes"), ("3° 15′", 1, "11700", "exact", "arcsecond"))
        for table, column in (("quantities", "id"), ("interpretations", "quantity_id")):
            left = db.execute(
                f"SELECT count(*) FROM {table} WHERE {column}=?", (reading("degrees"),)
            ).fetchone()[0]
            self.assertEqual(left, 0)
        review = json.loads(exported(db, "minutes")["scientific_metadata_json"])[
            "interpretation_review"
        ]
        self.assertEqual(
            [(record["id"], record["source_expression"]) for record in review["absorbed_readings"]],
            [(reading("degrees"), "3°")],
        )
        self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_readings_that_the_line_does_not_print_are_rejected(self):
        thirds = dict(degree="6", arcminute="24 1/3")
        cases = (
            (completing(expression="6s 9° 9′ 25″"), "do not print the reviewed label"),
            (
                completing(components=dict(sign_count="5", degree="9", arcminute="9")),
                "Components differ",
            ),
            (
                completing(components=dict(degree="5", arcminute="9", arcsecond="9", second="25")),
                "component unit mismatch",
            ),
            (
                completing(
                    components=dict(sign_count="9", degree="5", arcminute="9", arcsecond="25")
                ),
                "Components differ",
            ),
            (completing(expression="6° 24⅓′", components=thirds), "still print the earlier"),
            (completing(version=1), "frozen reading"),
            (completing(expression="9° 9′ 25″"), "frozen reading"),
            (completing(absorbed=[reading("degrees")]), "Only the rest"),
            (merging(absorbed=[reading("sum")]), "Only the rest"),
        )
        for decision, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                apply_edition_readings(self.database(), [decision], EDITIONS)

    def test_a_reading_left_incomplete_takes_the_part_that_the_edition_now_prints(self):
        db = self.database()
        with db:
            from_text(db, "open", "6°", None, dict(degree="6"))
            db.execute(
                "UPDATE interpretations SET status='incomplete' WHERE quantity_id=?",
                (reading("open"),),
            )
            decision = completing(
                "open",
                source_expression="6°",
                expression="6° 24⅓′",
                components=dict(degree="6", arcminute="24 1/3"),
                basis=dict(
                    kind="printed_expression",
                    label="aggregated as 6° 24⅓′",
                    lines=[7],
                    statement="The edition now prints the minutes.",
                ),
            )
            apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual(self.current(db, "open"), ("6° 24⅓′", 1, "23060", "exact", "arcsecond"))

    def test_a_second_record_of_the_same_expression_joins_its_reading(self):
        whole = dict(
            source_expression="3° 15′",
            expression="3° 15′",
            components=dict(degree="3", arcminute="15"),
            basis=merging()["basis"],
        )
        db = self.database()
        with db:
            from_text(db, "whole", "3° 15′", "11700", dict(degree="3", arcminute="15"))
            from_text(db, "twin", "3° 15′", "11700", dict(degree="3", arcminute="15"))
            decision = completing("whole", absorbed=[reading("twin")], **whole)
            revised, absorbed = apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual((revised, absorbed), ([reading("whole")], [reading("twin")]))
        self.assertEqual(self.current(db, "whole"), ("3° 15′", 1, "11700", "exact", "arcsecond"))
        self.assertIsNone(self.current(db, "twin"))
        review = json.loads(
            db.execute(
                "SELECT revision_json FROM interpretations WHERE quantity_id=? AND version=1",
                (reading("whole"),),
            ).fetchone()[0]
        )
        self.assertEqual(
            [(record["id"], record["source_expression"]) for record in review["absorbed_readings"]],
            [(reading("twin"), "3° 15′")],
        )

    def test_a_fragment_joins_a_reading_that_already_holds_the_whole_expression(self):
        whole = dict(
            source_expression="3° 15′",
            expression="3° 15′",
            components=dict(degree="3", arcminute="15"),
            basis=merging()["basis"],
        )
        db = self.database()
        with db:
            from_text(db, "whole", "3° 15′", "11700", dict(degree="3", arcminute="15"))
            decision = completing("whole", absorbed=[reading("minutes")], **whole)
            revised, absorbed = apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual((revised, absorbed), ([reading("whole")], [reading("minutes")]))
        self.assertEqual(self.current(db, "whole"), ("3° 15′", 1, "11700", "exact", "arcsecond"))
        self.assertIsNone(self.current(db, "minutes"))
        cases = (
            (completing("whole", **whole), "frozen reading"),
            (
                completing(
                    "whole",
                    absorbed=[reading("minutes")],
                    **dict(whole, components=dict(arcminute="3", arcsecond="15")),
                ),
                "keeps its components",
            ),
        )
        for decision, message in cases:
            db = self.database()
            from_text(db, "whole", "3° 15′", "11700", dict(degree="3", arcminute="15"))
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                apply_edition_readings(db, [decision], EDITIONS)

    def test_the_end_of_a_value_printed_across_a_page_break_joins_its_reading(self):
        spelled = dict(
            source_expression="3 degrees 15 minutes",
            expression="3° 15′",
            components=dict(degree="3", arcminute="15"),
            basis=merging()["basis"],
        )
        decision = completing("spelled", absorbed=[reading("end")], **spelled)

        def database(page, parts):
            db = self.database()
            whole = dict(degree="3", arcminute="15")
            from_text(db, "spelled", "3 degrees 15 minutes", "11700", whole)
            from_text(db, "end", "15 minutes", "900", parts, page=page)
            return db

        db = database(13, dict(arcminute="15"))
        with db:
            absorbed = apply_edition_readings(db, [decision], EDITIONS)[1]
        self.assertEqual(absorbed, [reading("end")])
        self.assertEqual(self.current(db, "spelled"), ("3° 15′", 1, "11700", "exact", "arcsecond"))
        self.assertIsNone(self.current(db, "end"))
        refused = (
            (14, dict(arcminute="15")),
            (13, dict(arcsecond="15")),
            (12, dict(arcminute="15")),
        )
        for page, parts in refused:
            with (
                self.subTest(page=page, parts=parts),
                self.assertRaisesRegex(ValueError, "Only the rest"),
            ):
                apply_edition_readings(database(page, parts), [decision], EDITIONS)

    def test_a_value_set_in_neighboring_cells_takes_all_of_them(self):
        thirds = dict(hour="1", minute="27", second="33", time_third="20")
        share = dict(proportional_minute="41", proportional_second="24")
        portion = dict(CALCULATION, quantity="proportional_minutes")
        cases = (
            ("hours", "1", "1 | 27 | 33 | 20", thirds, ELAPSED, "15760/3", "second_of_time"),
            ("share", "41", "41 | 24", share, portion, "69/100", "ratio"),
        )
        for name, first, cells, parts, typing, value, unit in cases:
            db = self.database()
            decision = completing(
                name,
                source_expression=first,
                expression=cells,
                components=parts,
                previous=dict(typing),
                revised=dict(typing),
                basis=dict(
                    kind="printed_expression",
                    label=cells,
                    lines=[10],
                    statement="The row prints the parts of this value in neighboring cells.",
                ),
            )
            with self.subTest(name=name), db:
                from_text(db, name, first, value, parts, typing=typing, unit=unit)
                apply_edition_readings(db, [decision], EDITIONS)
                self.assertEqual(self.current(db, name), (cells, 1, value, "exact", unit))

    def test_a_value_printed_in_parts_shows_each_part_in_printed_order(self):
        cases = (
            ("year", "365 days", ["365 days, 5^h^", "24^m^ 38^s^"], YEAR, "31555478", [11]),
            ("watch", "7^h^", ["7^h^", "29^m^"], CLOCK, "26940", [12, 13]),
            ("month", MONTH_FIRST, [MONTH_FIRST, "10^v^"], MONTH, "55111172749/21600", [14]),
        )
        for name, first, parts, components, value, lines in cases:
            db = self.database()
            decision = in_parts(name, first, parts, components, lines)
            with self.subTest(name=name), db:
                from_text(db, name, first, value, components, typing=ELAPSED, unit="second_of_time")
                apply_edition_readings(db, [decision], EDITIONS)
                self.assertEqual(
                    self.current(db, name),
                    (" … ".join(parts), 1, value, "exact", "second_of_time"),
                )

    def test_parts_that_the_lines_do_not_print_in_this_order_are_rejected(self):
        whole = dict(hour="7", minute="12")
        cases = (
            (
                "lines cited out of order",
                in_parts("watch", "7^h^", ["7^h^", "29^m^"], CLOCK, [13, 12]),
            ),
            ("an unprinted part", in_parts("watch", "7^h^", ["7^h^", "30^m^"], CLOCK, [12, 13])),
            ("one part", in_parts("watch", "7^h^", ["7^h^ | 12^m^"], whole, [12])),
            (
                "an expression that is not the parts",
                in_parts(
                    "watch", "7^h^", ["7^h^", "29^m^"], CLOCK, [12, 13], expression="7^h^ 29^m^"
                ),
            ),
        )
        for name, decision in cases:
            db = self.database()
            with self.subTest(name=name), db:
                from_text(
                    db, "watch", "7^h^", "26940", CLOCK, typing=ELAPSED, unit="second_of_time"
                )
                with self.assertRaises(ValueError):
                    apply_edition_readings(db, [decision], EDITIONS)

    def test_a_whole_expression_with_a_number_of_no_stated_unit_keeps_no_value(self):
        interval = dict(
            source_expression="2 days 2 hours",
            expression="2 days 2 hours 11⅗",
            components={},
            previous=dict(ELAPSED),
            revised=dict(ELAPSED),
            basis=dict(
                kind="printed_expression",
                label="2 days 2 hours 11⅗",
                lines=[9],
                statement="The line prints a third number without a unit.",
            ),
        )

        def database():
            db = self.database()
            from_text(
                db, "interval", "2 days 2 hours", "180000", dict(day="2", hour="2"), None, ELAPSED,
                "second_of_time",
            )  # fmt: skip
            from_text(
                db, "loose", "11⅗", "58/5", dict(scalar="11 3/5"), None, COUNT, "source_scalar"
            )
            return db

        db = database()
        with db:
            decision = completing("interval", absorbed=[reading("loose")], **interval)
            apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual(
            self.current(db, "interval"), ("2 days 2 hours 11⅗", 1, None, "unsupported", None)
        )
        review = json.loads(exported(db, "interval")["scientific_metadata_json"])[
            "interpretation_review"
        ]
        self.assertEqual(review["previous_value_exact"], "180000")
        # A corrected reading is not a longer one, so it may not lose its value this way.
        corrected = completing(
            "sum", source_expression="6° 24¼′", expression="6° 24⅓′", components={}
        )
        retyped = completing("interval", **dict(interval, revised=dict(CALCULATION)))
        for decision in (corrected, retyped):
            with self.assertRaisesRegex(ValueError, "does not convert"):
                apply_edition_readings(database(), [decision], EDITIONS)

    def test_a_long_number_that_the_edition_groups_is_the_same_number(self):
        db = self.database()
        with db:
            from_text(
                db, "hours", "16h 54′ 13″", "60853", dict(hour="16", minute="54", second="13"),
                None, ELAPSED, "second_of_time",
            )  # fmt: skip
            from_text(
                db, "count", "733805", "733805", dict(scalar="733805"), None, COUNT, "source_scalar"
            )
            decision = completing(
                "hours",
                source_expression="16h 54′ 13″",
                expression="733,805 days 16h 54′ 13″",
                components=dict(day="733805", hour="16", minute="54", second="13"),
                previous=dict(ELAPSED),
                revised=dict(ELAPSED),
                absorbed=[reading("count")],
                basis=dict(
                    kind="printed_expression",
                    label="733,805 days 16h 54′ 13″",
                    lines=[9],
                    statement="The line prints the days before the hours.",
                ),
            )
            apply_edition_readings(db, [decision], EDITIONS)
        self.assertEqual(
            self.current(db, "hours"),
            ("733,805 days 16h 54′ 13″", 1, "63400812853", "exact", "second_of_time"),
        )

    def test_a_reading_is_completed_once_and_a_merged_record_is_gone(self):
        with self.assertRaisesRegex(ValueError, "frozen reading"):
            apply_edition_readings(self.database(), [completing(), completing()], EDITIONS)
        again = completing(
            "degrees",
            source_expression="3°",
            expression="3° 15′",
            components=dict(degree="3", arcminute="15"),
            basis=merging()["basis"],
        )
        with self.assertRaisesRegex(ValueError, "Missing reviewed historical reading"):
            apply_edition_readings(self.database(), [merging(), again], EDITIONS)


PLACE_IN_SIGN = dict(
    quantity="ecliptic_longitude", subject="Mars", reference=None, role="reduction"
)
SIGN_FIELDS = ("zodiac_sign", "longitude_origin", "zodiac_longitude_degrees")


def in_sign(db, name, expression, components, sign):
    """Add a longitude counted from the start of a named sign, as intake records it."""
    normalized = normalize_quantity(
        dict(
            PLACE_IN_SIGN,
            source_expression=expression,
            components=components,
            direction=None,
            flags=[],
            zodiac_sign=sign,
        )
    )
    from_text(db, name, expression, normalized["magnitude"], components, typing=PLACE_IN_SIGN)
    db.execute(
        "UPDATE interpretations SET normalized_json=? WHERE quantity_id=?",
        (encoded(normalized), reading(name)),
    )
    return normalized


def placing(name, held, whole, components, line, **changes):
    return completing(
        name,
        source_expression=held,
        expression=whole,
        components=components,
        previous=dict(PLACE_IN_SIGN),
        revised=dict(PLACE_IN_SIGN),
        basis=dict(
            kind="printed_expression",
            label=whole,
            lines=[line],
            statement="The edition prints the place in its sign this way.",
        ),
        **changes,
    )


LOG_REVIEW = dict(
    kind="log_reading_interpretation",
    role="reduction",
    direction=None,
    source_designation="LOCA SOLIS",
    source_label="Longitude",
    printed_page=12,
    column=6,
    source_unit_rule="places_before_zodiac_sign",
)


def typed_by_the_log(db, name, expression, components, sign):
    """Add a value of a log that intake left untyped and a review of the log typed since."""
    in_sign(db, name, expression, components, sign)
    identifier = reading(name)
    typed = list(
        db.execute("SELECT * FROM interpretations WHERE quantity_id=?", (identifier,)).fetchone()
    )
    typed[1], typed[11], typed[12] = 1, "[]", encoded(LOG_REVIEW)
    db.execute("INSERT INTO interpretations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", typed)
    untyped = dict(
        quantity="unclassified_numeric_expression",
        subject="unassigned table entry",
        role="unresolved",
        flags=["source_notation_unresolved"],
    )
    original = json.loads(
        db.execute("SELECT original_json FROM quantities WHERE id=?", (identifier,)).fetchone()[0]
    )
    db.execute(
        "UPDATE quantities SET role='unresolved', original_json=? WHERE id=?",
        (encoded(dict(original, **untyped)), identifier),
    )
    db.execute(
        "UPDATE interpretations SET quantity=?, subject=?, status='unsupported', value_exact=NULL, "
        "components_json='{}', flags_json=? WHERE quantity_id=? AND version=0",
        (untyped["quantity"], untyped["subject"], encoded(untyped["flags"]), identifier),
    )


def conversion(db, name, version):
    return json.loads(
        db.execute(
            "SELECT normalized_json FROM interpretations WHERE quantity_id=? AND version=?",
            (reading(name), version),
        ).fetchone()[0]
    )


class SignOfLongitudeTests(DatabaseCase):
    def test_a_longitude_keeps_the_sign_it_is_counted_from(self):
        db = self.database()
        with db:
            before = in_sign(db, "place", "♌ 21 35½", dict(degree="21", arcminute="35 1/2"), "Leo")
            decision = placing(
                "place", "♌ 21 35½", "♌ 21 35⅙", dict(degree="21", arcminute="35 1/6"), 23
            )
            apply_edition_readings(db, [decision], EDITIONS)
        after = conversion(db, "place", 1)
        self.assertEqual(before["zodiac_longitude_degrees"], str(141 + Fraction(71, 120)))
        self.assertEqual(after["magnitude"], "77710")
        self.assertEqual(
            [after.get(key) for key in SIGN_FIELDS],
            ["Leo", "start_of_named_sign", str(141 + Fraction(211, 360))],
        )

    def without_its_sign(self):
        """A longitude as an edition reading wrote it through catalog 1.4.0."""
        db = self.database()
        with db:
            before = in_sign(db, "place", "♌ 21 35½", dict(degree="21", arcminute="35 1/2"), "Leo")
            in_sign(db, "other", "♌ 21 37", dict(degree="21", arcminute="37"), "Leo")
            for name, kind in (("place", EDITION_READING), ("other", READING_REVISION)):
                row = list(
                    db.execute(
                        "SELECT * FROM interpretations WHERE quantity_id=?", (reading(name),)
                    ).fetchone()
                )
                bare = {k: v for k, v in json.loads(row[9]).items() if k not in SIGN_FIELDS}
                row[1], row[9], row[12] = (
                    1,
                    encoded(bare),
                    encoded(dict(kind=kind, role="reduction")),
                )
                db.execute("INSERT INTO interpretations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", row)
        return db, before

    def test_a_sign_that_an_earlier_edition_reading_dropped_comes_back(self):
        db, before = self.without_its_sign()
        with db:
            restored = restore_sign_origins(db)
            again = restore_sign_origins(db)
        self.assertEqual((restored, again), ([reading("place")], []))
        self.assertEqual(conversion(db, "place", 1), before)
        self.assertNotIn("zodiac_sign", conversion(db, "other", 1))

    def test_dropped_signs_come_back_whenever_edition_readings_are_applied(self):
        db, before = self.without_its_sign()
        with db:
            apply_edition_readings(db, [], EDITIONS)
        self.assertEqual(conversion(db, "place", 1), before)

    def test_a_value_typed_by_a_review_of_the_log_takes_the_editors_correction(self):
        printed, marked = "15 43 33 ♉", "15 43 33 ♉ [recte: 15 43 13 ♉ — Corrigenda, p. 430]"
        held = dict(degree="15", arcminute="43", arcsecond="33")
        db = self.database()
        with db:
            typed_by_the_log(db, "sun", printed, held, "Taurus")
            decision = placing("sun", printed, marked, dict(held, arcsecond="13"), 31, version=1)
            apply_edition_readings(db, [decision], EDITIONS)
        after = conversion(db, "sun", 2)
        self.assertEqual((after["magnitude"], after["zodiac_sign"]), ("56593", "Taurus"))
        row = exported(db, "sun")
        self.assertEqual((row["expression"], row["role"]), (marked, "reduction"))
        review = json.loads(row["scientific_metadata_json"])["interpretation_review"]
        self.assertEqual((review["kind"], review["editor_correction"]), (EDITION_READING, True))
        # The review of the log that typed the value stays with it.
        typed = {
            key: value
            for key, value in LOG_REVIEW.items()
            if key not in ("kind", "role", "direction")
        }
        self.assertEqual(review["log_interpretation"], typed)
        flags = db.execute(
            "SELECT flags_json FROM interpretations WHERE quantity_id=? AND version=2",
            (reading("sun"),),
        ).fetchone()[0]
        self.assertEqual(flags, "[]")

    def framed(self, db, name, expression, components, sign, glyph):
        """Add a longitude that takes its sign from a glyph printed apart from it."""
        in_sign(db, name, expression, components, sign)
        frame = dict(source_expression=glyph, subject="ecliptic point", zodiac_sign=sign)
        db.execute(
            "INSERT INTO contexts VALUES (?,?,?,?,?,?)",
            ("frame-" + name, SCOPE, "source_coordinate_frame", encoded(frame), SOURCE, "{}"),
        )
        original = json.loads(
            db.execute(
                "SELECT original_json FROM quantities WHERE id=?", (reading(name),)
            ).fetchone()[0]
        )
        original["zodiac_sign_basis_context_id"] = "frame-" + name
        db.execute(
            "UPDATE quantities SET original_json=? WHERE id=?", (encoded(original), reading(name))
        )

    def below(self, name, expression, components, label, **changes):
        """A decision on the sign of a reading in the row below the glyph of its column."""
        return completing(
            name,
            source_expression=expression,
            expression=expression,
            components=components,
            previous=dict(PLACE_IN_SIGN),
            revised=dict(PLACE_IN_SIGN),
            basis=dict(
                kind="printed_table_column",
                label=label,
                lines=[32, 33],
                statement="The longitude takes its sign from the glyph above it in its column.",
            ),
            **changes,
        )

    def test_a_longitude_follows_the_correction_of_the_glyph_it_takes_its_sign_from(self):
        cusp, turn = dict(degree="1", arcminute="0"), dict(previous="Cancer", revised="Capricorn")
        db = self.database()
        with db:
            self.framed(db, "cusp", "1° 0′", cusp, "Cancer", "♋")
            apply_edition_readings(
                db, [self.below("cusp", "1° 0′", cusp, "♋ [recte: ♑]", sign=turn)], EDITIONS
            )
        after = conversion(db, "cusp", 1)
        self.assertEqual(
            [after.get(key) for key in SIGN_FIELDS], ["Capricorn", "start_of_named_sign", "271"]
        )
        row = exported(db, "cusp")
        self.assertEqual((row["expression"], row["value_exact"]), ("1° 0′", "3600"))
        review = json.loads(row["scientific_metadata_json"])["interpretation_review"]
        self.assertEqual(
            (
                review["zodiac_sign"],
                review["previous_zodiac_sign"],
                review["editor_correction"],
                review["basis"]["kind"],
                review["basis"]["source_label"],
            ),
            ("Capricorn", "Cancer", True, "printed_table_column", "♋ [recte: ♑]"),
        )

        def refused(decision, sign="Cancer", glyph="♋", frame=True, held=cusp, printed="1° 0′"):
            db = self.database()
            with db:
                if frame:
                    self.framed(db, "cusp", printed, held, sign, glyph)
                else:
                    in_sign(db, "cusp", printed, held, sign)
            with self.assertRaisesRegex(ValueError, "sign"):
                apply_edition_readings(db, [decision], EDITIONS)

        sound = self.below("cusp", "1° 0′", cusp, "♋ [recte: ♑]", sign=turn)
        with self.subTest("the catalog records no frame for the sign"):
            refused(sound, frame=False)
        with self.subTest("the frame shows another glyph"):
            refused(sound, glyph="♌")
        with self.subTest("the mark corrects the glyph of another sign"):
            refused(sound, sign="Aquarius", glyph="♒")
        with self.subTest("the mark is queried"):
            star = dict(degree="17", arcminute="6 1/2")
            queried = self.below(
                "cusp",
                "17° 6½′",
                star,
                "♍ [Virgo] [recte: ♏?]",
                sign=dict(previous="Virgo", revised="Scorpio"),
            )
            refused(queried, sign="Virgo", glyph="♍", held=star, printed="17° 6½′")

    def test_a_longitude_that_shows_the_corrected_sign_and_holds_none_takes_it(self):
        shown, star = "♐ [recte: ♏] 1 | 58 | 0", dict(degree="1", arcminute="58", arcsecond="0")

        def database():
            db = self.database()
            with db:
                from_text(db, "star", shown, "7080", star, typing=PLACE_IN_SIGN)
            return db

        db = database()
        turn = dict(previous=None, revised="Scorpio")
        with db:
            apply_edition_readings(
                db, [placing("star", shown, shown, star, 34, sign=turn)], EDITIONS
            )
        after = conversion(db, "star", 1)
        self.assertEqual(
            (after["magnitude"], after["zodiac_sign"], after["zodiac_longitude_degrees"]),
            ("7080", "Scorpio", str(211 + Fraction(29, 30))),
        )
        wrong = placing("star", shown, shown, star, 34, sign=dict(previous=None, revised="Libra"))
        with self.assertRaisesRegex(ValueError, "sign"):
            apply_edition_readings(database(), [wrong], EDITIONS)

    def test_a_later_review_keeps_the_review_of_the_log(self):
        typed = dict(source_designation="LOCA SOLIS", source_label="Longitude", column=6)
        earlier = dict(kind=EDITION_READING, role="reduction", log_interpretation=typed)
        kept = carried(dict(revision_json=encoded(earlier), original_json="{}"))
        self.assertEqual(kept["log_interpretation"], typed)

    def test_the_editors_correction_of_a_sign_moves_the_longitude(self):
        pan, sun = dict(degree="13", arcminute="35 1/4"), dict(degree="15", arcminute="21 1/2")
        marked, queried = "13° 35¼′ ♍ [recte: ♏]", "15° 21½′ ♐ [recte: ♑?]"

        def database():
            db = self.database()
            with db:
                in_sign(db, "pan", "13° 35¼′ ♍", pan, "Virgo")
                in_sign(db, "sun", "15° 21½′ ♐", sun, "Sagittarius")
            return db

        db = database()
        turn = dict(previous="Virgo", revised="Scorpio")
        with db:
            apply_edition_readings(
                db, [placing("pan", "13° 35¼′ ♍", marked, pan, 24, sign=turn)], EDITIONS
            )
        after = conversion(db, "pan", 1)
        self.assertEqual(
            [after.get(key) for key in SIGN_FIELDS],
            ["Scorpio", "start_of_named_sign", str(223 + Fraction(141, 240))],
        )
        review = json.loads(exported(db, "pan")["scientific_metadata_json"])[
            "interpretation_review"
        ]
        self.assertEqual(
            (review["zodiac_sign"], review["previous_zodiac_sign"], review["editor_correction"]),
            ("Scorpio", "Virgo", True),
        )
        # Without a decision on the sign the printed one stays, mark or no mark.
        db = database()
        with db:
            apply_edition_readings(db, [placing("pan", "13° 35¼′ ♍", marked, pan, 24)], EDITIONS)
        self.assertEqual(conversion(db, "pan", 1)["zodiac_sign"], "Virgo")
        self.assertNotIn(
            "editor_correction",
            json.loads(exported(db, "pan")["scientific_metadata_json"])["interpretation_review"],
        )
        refused = (
            placing(
                "pan", "13° 35¼′ ♍", marked, pan, 24, sign=dict(previous="Virgo", revised="Libra")
            ),
            placing(
                "pan", "13° 35¼′ ♍", marked, pan, 24, sign=dict(previous="Leo", revised="Scorpio")
            ),
            placing(
                "pan", "13° 35¼′ ♍", marked, pan, 24, sign=dict(previous="Virgo", revised="Virgo")
            ),
            placing(
                "sun",
                "15° 21½′ ♐",
                queried,
                sun,
                24,
                sign=dict(previous="Sagittarius", revised="Capricorn"),
            ),
        )
        for decision in refused:
            with self.subTest(sign=decision["sign"]), self.assertRaisesRegex(ValueError, "sign"):
                apply_edition_readings(database(), [decision], EDITIONS)


class DateRevisionTests(DatabaseCase):
    def test_a_whole_group_moves_to_the_date_its_table_prints(self):
        db = self.database()
        with db:
            moved = apply_date_revisions(db, [redating()], EDITIONS)
        self.assertEqual(moved, [reading("march"), reading("clock")])
        (new,) = db.execute("SELECT date_id FROM group_dates WHERE group_id='event-a'").fetchone()
        claim = json.loads(
            db.execute("SELECT data_json FROM dates WHERE id=?", (new,)).fetchone()[0]
        )
        self.assertEqual((claim["year"], claim["month"], claim["day"]), (1590, 3, 4))
        self.assertEqual((claim["daypart"], claim["calendar"]), ("evening", None))
        self.assertEqual(json.loads(exported(db, "march")["date_claims_json"])[0]["month"], 3)
        self.assertEqual(json.loads(exported(db, "december")["date_claims_json"])[0]["month"], 12)
        for query, expected in (
            ("SELECT context_id FROM locus_contexts WHERE locus_id='l1'", new),
            ("SELECT context_id FROM locus_contexts WHERE locus_id='l2'", OLD),
            ("SELECT context_id FROM group_contexts WHERE id='event-a'", new),
            ("SELECT context_id FROM quantity_contexts WHERE id='assertion-v12-clock'", new),
        ):
            self.assertEqual([row[0] for row in db.execute(query)], [expected], query)
        locus = json.loads(
            db.execute("SELECT data_json FROM source_loci WHERE id='l1'").fetchone()[0]
        )
        self.assertEqual(locus["context_ids"], [dict(context_id=new, scope_id=SCOPE)])
        review = json.loads(exported(db, "clock")["scientific_metadata_json"])[
            "interpretation_review"
        ]
        self.assertEqual(
            (review["kind"], review["previous_date_claim_ids"], review["date_claim_ids"]),
            (DATE_REVISION, [OLD], [new]),
        )
        self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_a_book_claim_is_revised_without_the_notes_on_its_own_date(self):
        book = dict(
            stated(OLD, 12, 20),
            source_id=SOURCE,
            source_clock_qualification="After noon of the preceding day",
            source_date_role="calculation_target",
        )
        del book["volume"]
        db = self.database()
        db.execute("UPDATE dates SET data_json=? WHERE id=?", (encoded(book), OLD))
        with db:
            apply_date_revisions(db, [redating()], EDITIONS)
        (new,) = db.execute("SELECT date_id FROM group_dates WHERE group_id='event-a'").fetchone()
        claim = json.loads(
            db.execute("SELECT data_json FROM dates WHERE id=?", (new,)).fetchone()[0]
        )
        self.assertEqual(set(claim), set(book) - {"source_clock_qualification", "source_date_role"})
        self.assertEqual((claim["source_id"], claim["month"], claim["day"]), (SOURCE, 3, 4))
        # A date tied to a model is not a plain claim. It is refused.
        db = self.database()
        modeled = encoded(dict(book, model_name="Prutenic"))
        db.execute("UPDATE dates SET data_json=? WHERE id=?", (modeled, OLD))
        with self.assertRaisesRegex(ValueError, "plain reviewed claim"), db:
            apply_date_revisions(db, [redating()], EDITIONS)

    def test_a_date_the_page_does_not_print_for_a_group_is_withdrawn(self):
        db = self.database()
        with db:
            moved = apply_date_revisions(db, [redating(date=None)], EDITIONS)
        self.assertEqual(moved, [reading("march"), reading("clock")])
        for name in ("march", "clock"):
            self.assertEqual(json.loads(exported(db, name)["date_claims_json"]), [])
        self.assertEqual(json.loads(exported(db, "december")["date_claims_json"])[0]["month"], 12)
        for query, expected in (
            ("SELECT date_id FROM group_dates WHERE group_id='event-a'", []),
            ("SELECT date_id FROM quantity_dates WHERE quantity_id='assertion-v12-march'", []),
            ("SELECT context_id FROM locus_contexts WHERE locus_id='l1'", []),
            ("SELECT context_id FROM locus_contexts WHERE locus_id='l2'", [OLD]),
            ("SELECT context_id FROM group_contexts WHERE id='event-a'", []),
            ("SELECT context_id FROM quantity_contexts WHERE id='assertion-v12-clock'", []),
            ("SELECT id FROM dates", [OLD]),
        ):
            self.assertEqual([row[0] for row in db.execute(query)], expected, query)
        locus = json.loads(
            db.execute("SELECT data_json FROM source_loci WHERE id='l1'").fetchone()[0]
        )
        self.assertEqual(locus["context_ids"], [])
        review = json.loads(exported(db, "clock")["scientific_metadata_json"])[
            "interpretation_review"
        ]
        self.assertEqual(
            (review["kind"], review["previous_date_claim_ids"], review["date_claim_ids"]),
            (DATE_REVISION, [OLD], []),
        )
        self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_a_claim_the_source_already_states_is_reused(self):
        db = self.database()
        known = "context-v12-" + "1" * 20
        with db:
            db.execute(
                "INSERT INTO dates VALUES (?,?)",
                (known, encoded(dict(stated(known, 3, 4, "evening"), calendar=None))),
            )
            apply_date_revisions(db, [redating()], EDITIONS)
        self.assertEqual([row[0] for row in db.execute("SELECT date_id FROM group_dates")], [known])
        self.assertEqual(db.execute("SELECT count(*) FROM dates").fetchone()[0], 2)

    def test_a_later_reading_revision_keeps_the_revised_date(self):
        db = self.database()
        with db:
            apply_date_revisions(db, [redating()], EDITIONS)
            apply_reading_revisions(
                db,
                [
                    retyping(
                        quantity_id=reading("march"),
                        source_expression="51° 59′ 35″",
                        version=1,
                        previous=dict(
                            quantity="altitude",
                            subject="Venus",
                            reference=None,
                            role="recorded_reading",
                        ),
                        revised=dict(
                            quantity="altitude",
                            subject="Venus",
                            reference=None,
                            role="repeated_reading",
                        ),
                        reckoning=[],
                        basis=dict(
                            kind="printed_label",
                            label="MENSE MARTIO",
                            lines=[4, 5],
                            statement="The table collects readings printed under their own days.",
                        ),
                    )
                ],
                EDITIONS,
            )
        row = exported(db, "march")
        self.assertEqual((row["role"], row["interpretation_version"]), ("repeated_reading", 2))
        self.assertEqual(json.loads(row["date_claims_json"])[0]["day"], 4)

    def test_a_line_that_names_the_last_day_of_its_month_keeps_that_rule(self):
        last = dict(year=1590, month=3, day_rule="last_day_of_month", daypart_original="VESPERI")
        db = self.database()
        with db:
            apply_date_revisions(db, [redating(date=last)], EDITIONS)
        (new,) = db.execute("SELECT date_id FROM group_dates WHERE group_id='event-a'").fetchone()
        claim = json.loads(
            db.execute("SELECT data_json FROM dates WHERE id=?", (new,)).fetchone()[0]
        )
        self.assertEqual(
            (claim["year"], claim["month"], claim["day"], claim["day_rule"], claim["daypart"]),
            (1590, 3, None, "last_day_of_month", "evening"),
        )
        self.assertEqual(claim["component_status"], "partial_named_components")
        (value,) = db.execute(
            "SELECT value_json FROM contexts WHERE context_id=?", (new,)
        ).fetchone()
        self.assertEqual(
            json.loads(value),
            dict(
                year=1590,
                month=3,
                day=None,
                day_rule="last_day_of_month",
                daypart_original="VESPERI",
            ),
        )
        printed = json.loads(exported(db, "march")["date_claims_json"])[0]
        self.assertEqual((printed["day"], printed["day_rule"]), (None, "last_day_of_month"))
        for date in (
            dict(last, day_rule="following_named_day"),
            dict(last, day=31),
            dict(year=1590, month=3, daypart_original=None),
        ):
            db = self.database()
            with (
                self.subTest(date=date),
                self.assertRaisesRegex(ValueError, "complete printed components"),
            ):
                apply_date_revisions(db, [redating(date=date)], EDITIONS)

    def test_a_heading_for_the_night_beside_a_named_day_keeps_that_relation(self):
        night = dict(
            year=1590, month=3, day=4, daypart_original="NOCTE", day_relation="preceding_night"
        )
        db = self.database()
        with db:
            apply_date_revisions(db, [redating(date=night)], EDITIONS)
        (new,) = db.execute("SELECT date_id FROM group_dates WHERE group_id='event-a'").fetchone()
        claim = json.loads(
            db.execute("SELECT data_json FROM dates WHERE id=?", (new,)).fetchone()[0]
        )
        self.assertEqual(
            (
                claim["day"],
                claim["daypart"],
                claim["source_date_role"],
                claim["source_day_relation"],
                claim["component_status"],
            ),
            (4, "night", "observation_label", "preceding_night", "complete_named_components"),
        )
        (value,) = db.execute(
            "SELECT value_json FROM contexts WHERE context_id=?", (new,)
        ).fetchone()
        self.assertEqual(
            json.loads(value), dict(year=1590, month=3, day=4, daypart_original="NOCTE")
        )
        printed = json.loads(exported(db, "march")["date_claims_json"])[0]
        self.assertEqual(printed["source_day_relation"], "preceding_night")
        for date in (
            dict(night, day_relation="same_night"),
            dict(night, daypart_original="VESPERI"),
            dict(night, daypart_original=None),
            dict(
                year=1590,
                month=3,
                day_rule="last_day_of_month",
                **{"daypart_original": "NOCTE", "day_relation": "preceding_night"},
            ),
        ):
            db = self.database()
            with (
                self.subTest(date=date),
                self.assertRaisesRegex(ValueError, "complete printed components"),
            ):
                apply_date_revisions(db, [redating(date=date)], EDITIONS)

    def test_partial_groups_and_unprinted_readings_are_rejected(self):
        cases = (
            (dict(quantity_ids=[reading("march")]), "whole group"),
            (dict(group_ids=[]), "frozen reading"),
            (
                dict(quantity_ids=[reading("march"), reading("clock"), reading("december")]),
                "do not print",
            ),
            (
                dict(date=dict(year=1590, month=12, day=20, daypart_original=None)),
                "repeats the prior claim",
            ),
            (
                dict(date=dict(year=1590, month=13, day=4, daypart_original=None)),
                "complete printed components",
            ),
        )
        for changes, message in cases:
            db = self.database()
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, message):
                apply_date_revisions(db, [redating(**changes)], EDITIONS)


if __name__ == "__main__":
    unittest.main()
