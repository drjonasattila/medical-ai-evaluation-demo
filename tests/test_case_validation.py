"""Dataset integrity, preservation and malformed-data detection."""

import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import validate_case as vc  # noqa: E402

CASE_DIR = ROOT / "benchmarks" / "REN-FX-01"

# Digests of the files as supplied for import. A change to either file must be
# a deliberate, versioned revision of the benchmark.
SHA256 = {
    "Public_Case.json": "932446e224c65c65701765cdb9efd96e62d4decf074fc62a41fe2e2c06786da3",
    "Public_Case.md": "42d75067f1f6eccdf4b9f529f5b1512d69f6990f50f1d585be7262f02110f1bd",
}


def observations(case):
    return [obs for stage in case["stages"] for obs in stage["observations"]]


class SuppliedCase(unittest.TestCase):
    """REN-FX-01 v1.0 is intact and has the specified structure."""

    @classmethod
    def setUpClass(cls):
        cls.case = vc.load_case("REN-FX-01")

    def test_files_are_byte_identical_to_the_supplied_files(self):
        for name, digest in SHA256.items():
            with self.subTest(name):
                data = (CASE_DIR / name).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest)

    def test_identity(self):
        self.assertEqual(self.case["case_id"], "REN-FX-01")
        self.assertEqual(self.case["version"], "1.0")
        self.assertIs(self.case["synthetic"], True)

    def test_release_sequence_and_observation_count(self):
        counts = [(s["day"], len(s["observations"])) for s in self.case["stages"]]
        self.assertEqual(counts, [(0, 39), (14, 19), (35, 15)])
        self.assertEqual(len(observations(self.case)), 73)

    def test_observation_ids_are_unique_and_consecutive(self):
        ids = [obs["id"] for obs in observations(self.case)]
        self.assertEqual(len(set(ids)), 73)
        for stage in self.case["stages"]:
            expected = [
                "D%d-%02d" % (stage["day"], n)
                for n in range(1, len(stage["observations"]) + 1)
            ]
            self.assertEqual([o["id"] for o in stage["observations"]], expected)

    def test_unknown_values_are_null_and_keep_their_units(self):
        unknown = {o["id"]: o["unit"] for o in observations(self.case) if o["value"] is None}
        self.assertEqual(unknown, {"D0-38": "mL", "D0-39": "ratio", "D35-09": "m"})

    def test_units_and_provenance(self):
        by_id = {obs["id"]: obs for obs in observations(self.case)}
        for obs_id, source, window, unit in (
            ("D0-01", "lab", "week -8", "g/L"),
            ("D0-03", "lab", "week -8", "µg/L"),
            ("D0-20", "diary", "week -8", "0–10"),
            ("D0-34", "exam", "day 0 pre-HD", None),
            ("D14-12", "vascular_lab", "day 14", "ratio"),
            ("D14-18", "transplant_team", "day 14", None),
            ("D35-13", "exam", "day 35", "°C"),
        ):
            with self.subTest(obs_id):
                obs = by_id[obs_id]
                self.assertEqual(
                    (obs["source"], obs["window"], obs["unit"]), (source, window, unit)
                )

    def test_markdown_matches_json(self):
        text = (CASE_DIR / "Public_Case.md").read_text(encoding="utf-8")
        self.assertEqual(vc.compare_markdown(self.case, text), [])

    def test_markdown_differences_are_detected(self):
        text = (CASE_DIR / "Public_Case.md").read_text(encoding="utf-8")
        for old, new, expected in (
            ("| haemoglobin | 111 g/L |", "| haemoglobin | 112 g/L |", "D0-01"),
            ("| Unknown mL |", "| 0 mL |", "D0-38"),
            ("| D14-01 | diary · week 2 |", "| D14-01 | lab · week 2 |", "D14-01"),
            ("· v1.0**", "· v1.1**", "version"),
            ("There has been no limb procedure.", "", "day 14: context"),
            ("1. Lead with", "1. Begin with", "day 35: tasks"),
            ("## Release · day 35", "## Release · day 36", "release days"),
        ):
            with self.subTest(expected):
                self.assertEqual(text.count(old), 1)
                errors = vc.compare_markdown(self.case, text.replace(old, new))
                self.assertEqual(len(errors), 1, errors)
                self.assertIn(expected, errors[0])


class MalformedData(unittest.TestCase):
    """Each defect is introduced into a copy of the valid case."""

    def setUp(self):
        self.case = copy.deepcopy(vc.load_case("REN-FX-01"))
        self.stage = self.case["stages"][0]
        self.obs = self.stage["observations"][0]

    def assertInvalid(self, fragment):
        errors = vc.validate_case(self.case)
        self.assertTrue(any(fragment in error for error in errors), errors)

    def test_duplicate_observation_id(self):
        self.stage["observations"][1]["id"] = self.obs["id"]
        self.assertInvalid("duplicate observation ID")

    def test_releases_out_of_order(self):
        self.case["stages"].reverse()
        self.assertInvalid("strictly increasing")

    def test_repeated_release_day(self):
        self.case["stages"].insert(1, copy.deepcopy(self.stage))
        self.assertInvalid("strictly increasing")

    def test_id_prefix_differs_from_release_day(self):
        self.obs["id"] = "D14-99"
        self.assertInvalid("prefix differs")

    def test_observation_later_than_its_release(self):
        for window in ("week 2", "day 1"):
            with self.subTest(window):
                self.obs["window"] = window
                self.assertInvalid("postdates")

    def test_missing_value_property_is_not_treated_as_unknown(self):
        del self.obs["value"]
        self.assertInvalid("missing property 'value'")

    def test_numeric_value_without_unit(self):
        self.obs["unit"] = None
        self.assertInvalid("without a unit")

    def test_empty_string_is_not_accepted_for_unknown(self):
        self.obs["value"] = ""
        self.assertInvalid("must not be empty")

    def test_wrong_types(self):
        for value in (True, [111], {"value": 111}):
            with self.subTest(value=value):
                self.obs["value"] = value
                self.assertInvalid("expected number or string or null")

    def test_unlisted_source(self):
        self.obs["source"] = "unspecified"
        self.assertInvalid("not a permitted value")

    def test_case_not_marked_synthetic(self):
        for value in (False, 1, None):
            with self.subTest(value=value):
                self.case["synthetic"] = value
                self.assertInvalid("case.synthetic")

    def test_unrecognised_properties_are_rejected_at_every_level(self):
        for target in (self.case, self.stage, self.obs):
            target["assessment_key"] = "x"
            self.assertInvalid("unrecognised property 'assessment_key'")
            del target["assessment_key"]
        self.assertEqual(vc.validate_case(self.case), [])

    def test_empty_structures(self):
        for build in (dict, list, lambda: None):
            self.assertTrue(vc.validate_case(build()))
        self.stage["observations"] = []
        self.assertInvalid("at least 1 item")

    def test_optional_classification_is_accepted_but_controlled(self):
        self.obs.update(domain="laboratory", observation_class="documented_measurement")
        self.assertEqual(vc.validate_case(self.case), [])
        self.obs["domain"] = "a_diagnostic_label"
        self.assertInvalid("not a permitted value")

    def test_unparseable_json(self):
        for text in ("{", '{"a": 1, "a": 2}', '{"a": NaN}', ""):
            with self.subTest(text):
                with self.assertRaises(vc.MalformedCaseError):
                    vc.parse_json(text)

    def test_case_id_must_match_its_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "REN-FX-02"
            folder.mkdir()
            (folder / "Public_Case.json").write_text(json.dumps(self.case), encoding="utf-8")
            with self.assertRaisesRegex(vc.MalformedCaseError, "directory name"):
                vc.load_case("REN-FX-02", tmp)


class SchemaChecker(unittest.TestCase):
    def test_unsupported_keyword_is_not_silently_ignored(self):
        with self.assertRaises(NotImplementedError):
            vc.check_schema(1, {"maximum": 0}, {})

    def test_schema_provides_every_documented_domain(self):
        schema = json.loads(vc.SCHEMA_PATH.read_text(encoding="utf-8"))
        properties = schema["$defs"]["observation"]["properties"]
        document = (ROOT / "methodology" / "longitudinal-observation.md").read_text(encoding="utf-8")
        for name in properties["domain"]["enum"] + properties["observation_class"]["enum"]:
            with self.subTest(name):
                self.assertIn("`%s`" % name, document)


if __name__ == "__main__":
    unittest.main()
