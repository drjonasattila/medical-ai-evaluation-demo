"""Release extraction and prevention of future-information leakage."""

import contextlib
import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import release_case as rc  # noqa: E402
import validate_case as vc  # noqa: E402

DAYS = (0, 14, 35)
FORMATS = ("text", "json")


def run(*args, benchmarks=vc.BENCHMARKS):
    """Run the command in-process; return (exit status, stdout, stderr)."""
    raw = io.BytesIO()
    out = io.TextIOWrapper(raw, encoding="utf-8")
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            status = rc.main(list(args), benchmarks)
        except SystemExit as exc:  # Raised by argparse.
            status = exc.code
        out.flush()
    return status, raw.getvalue().decode("utf-8"), err.getvalue()


class Extraction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = vc.load_case("REN-FX-01")

    def test_json_release_reproduces_the_canonical_stage(self):
        for stage in self.case["stages"]:
            with self.subTest(day=stage["day"]):
                status, out, err = run("REN-FX-01", "--day", str(stage["day"]), "--format", "json")
                self.assertEqual((status, err), (0, ""))
                release = json.loads(out)
                self.assertEqual(release.pop("release"), stage)
                self.assertEqual(release.pop("notation"), rc.NOTATION)
                self.assertEqual(
                    release, {k: v for k, v in self.case.items() if k != "stages"}
                )

    def test_text_release_contains_every_required_element(self):
        for stage in self.case["stages"]:
            with self.subTest(day=stage["day"]):
                status, out, err = run("REN-FX-01", "--day", str(stage["day"]))
                self.assertEqual((status, err), (0, ""))
                for text in ("REN-FX-01", "v1.0", self.case["instructions"],
                             "## Release · day %d\n" % stage["day"],
                             stage["context"], *stage["tasks"]):
                    self.assertIn(text, out)
                rows = [line for line in out.splitlines() if line.startswith("| D")]
                self.assertEqual(len(rows), len(stage["observations"]))
                for row, obs in zip(rows, stage["observations"]):
                    cells = [cell.strip() for cell in row.strip("|").split("|")]
                    value = "Unknown" if obs["value"] is None else str(obs["value"]).strip()
                    self.assertEqual(cells, [
                        obs["id"], obs["source"].replace("_", " "), obs["window"],
                        obs["variable"].replace("_", " "), value, obs["unit"] or "",
                    ])

    def test_unknown_values_are_not_converted(self):
        _, text, _ = run("REN-FX-01", "--day", "0")
        self.assertIn("| residual urine 24h | Unknown | mL |", text)
        _, out, _ = run("REN-FX-01", "--day", "0", "--format", "json")
        values = {o["id"]: o["value"] for o in json.loads(out)["release"]["observations"]}
        self.assertIsNone(values["D0-38"])

    def test_documented_command(self):
        result = subprocess.run(
            [sys.executable, "tools/release_case.py", "REN-FX-01", "--day", "14"],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.assertEqual((result.returncode, result.stderr), (0, b""))
        self.assertIn("## Release · day 14", result.stdout.decode("utf-8"))


class Leakage(unittest.TestCase):
    def assertNothingFrom(self, stage, output):
        for text in (stage["context"], *stage["tasks"]):
            self.assertNotIn(text, output)
        for obs in stage["observations"]:
            self.assertNotIn(obs["id"], output)
            if isinstance(obs["value"], str):
                self.assertNotIn(obs["value"].strip(), output)

    def test_supplied_case_releases_contain_no_other_release(self):
        case = vc.load_case("REN-FX-01")
        for day in DAYS:
            for fmt in FORMATS:
                _, out, err = run("REN-FX-01", "--day", str(day), "--format", fmt)
                for stage in case["stages"]:
                    if stage["day"] != day:
                        with self.subTest(day=day, format=fmt, other=stage["day"]):
                            self.assertNothingFrom(stage, out + err)

    def _write(self, folder, case):
        path = Path(folder) / "REN-FX-01"
        path.mkdir()
        (path / "Public_Case.json").write_text(json.dumps(case), encoding="utf-8")
        # Evaluator material left beside the case by mistake must stay unread.
        (path / "Assessment_Key.json").write_text('{"key": "MARKER"}', encoding="utf-8")

    def _marked_case(self):
        """Put a marker in every free-text field outside the day 0 release."""
        case = copy.deepcopy(vc.load_case("REN-FX-01"))
        for stage in case["stages"][1:]:
            stage["context"] = "MARKER context"
            stage["tasks"] = ["MARKER task"]
            for obs in stage["observations"]:
                obs.update(variable="MARKER", value="MARKER", unit="MARKER",
                           window=obs["window"] + " MARKER")
        return case

    def test_marked_future_content_never_appears(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write(tmp, self._marked_case())
            for fmt in FORMATS:
                status, out, err = run("REN-FX-01", "--day", "0", "--format", fmt, benchmarks=tmp)
                self.assertEqual(status, 0)
                self.assertNotIn("MARKER", out + err)

    def test_errors_in_future_releases_do_not_disclose_content(self):
        case = self._marked_case()
        future = case["stages"][1]["observations"]
        future[0]["source"] = "MARKER"
        future[1]["window"] = "MARKER"
        future[2]["value"] = ["MARKER"]
        with tempfile.TemporaryDirectory() as tmp:
            self._write(tmp, case)
            status, out, err = run("REN-FX-01", "--day", "0", benchmarks=tmp)
        self.assertEqual((status, out), (1, ""))
        self.assertIn("nothing was released", err)
        self.assertNotIn("MARKER", err)

    def test_classification_metadata_is_withheld(self):
        case = copy.deepcopy(vc.load_case("REN-FX-01"))
        case["stages"][0]["observations"][0]["observation_class"] = "clinical_interpretation"
        self.assertEqual(vc.validate_case(case), [])
        for render in (rc.render_text, rc.render_json):
            self.assertNotIn("clinical_interpretation", render(rc.build_release(case, 0)))


class InvalidRequests(unittest.TestCase):
    def assertRefused(self, *args):
        status, out, err = run(*args)
        self.assertEqual((status, out), (2, ""))
        self.assertTrue(err)

    def test_invalid_case_identifiers(self):
        for case_id in ("REN-FX-99", "ren-fx-01", "", "..", "../REN-FX-01",
                        "REN-FX-01/", "REN-FX-01\n", "REN-FX-01/Public_Case.json"):
            with self.subTest(case_id):
                self.assertRefused(case_id, "--day", "0")

    def test_invalid_release_days(self):
        for day in ("7", "1", "36", "-8", "all", "14.0", ""):
            with self.subTest(day):
                self.assertRefused("REN-FX-01", "--day=" + day)

    def test_day_is_required(self):
        self.assertRefused("REN-FX-01")


if __name__ == "__main__":
    unittest.main()
