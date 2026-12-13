#!/usr/bin/env python3
"""Validate public benchmark cases. Python standard library only.

Usage:
    python tools/validate_case.py              # every case under benchmarks/
    python tools/validate_case.py REN-FX-01    # one case

Exit status: 0 valid, 1 invalid data, 2 invalid request.

Messages identify locations and observation IDs but never quote observed
values, so that an error cannot disclose the content of a later release.
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCHMARKS = ROOT / "benchmarks"
SCHEMA_PATH = ROOT / "schemas" / "clinical-case.schema.json"
CASE_ID = re.compile(r"[A-Z]{2,6}-[A-Z]{2,6}-[0-9]{2,3}")

# Schema keywords that describe rather than constrain.
ANNOTATIONS = {"$schema", "$id", "$defs", "title", "description"}


class UnknownCaseError(ValueError):
    """The case identifier is malformed or no such case exists."""


class MalformedCaseError(ValueError):
    """The case file cannot be used. ``errors`` lists every problem found."""

    def __init__(self, errors):
        super().__init__("; ".join(errors))
        self.errors = errors


# --- Loading -----------------------------------------------------------------

def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise MalformedCaseError(["duplicate JSON property '%s'" % key])
        result[key] = value
    return result


def _reject_constant(name):
    raise MalformedCaseError(["%s is not a valid JSON number" % name])


def parse_json(text):
    """Parse strictly: duplicate properties and NaN/Infinity are errors."""
    try:
        return json.loads(
            text, object_pairs_hook=_unique_keys, parse_constant=_reject_constant
        )
    except json.JSONDecodeError as exc:
        raise MalformedCaseError(
            ["invalid JSON at line %d, column %d" % (exc.lineno, exc.colno)]
        ) from None


def load_case(case_id, benchmarks=BENCHMARKS):
    """Load and fully validate the canonical JSON of one case."""
    if not CASE_ID.fullmatch(case_id):
        raise UnknownCaseError("invalid case identifier: %r" % case_id)
    path = Path(benchmarks) / case_id / "Public_Case.json"
    if not path.is_file():
        raise UnknownCaseError("unknown case: %s" % case_id)
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise MalformedCaseError(["file is not valid UTF-8"]) from None
    case = parse_json(text)
    errors = validate_case(case)
    if not errors and case["case_id"] != case_id:
        errors = ["case_id does not match its directory name"]
    if errors:
        raise MalformedCaseError(errors)
    return case


# --- Schema ------------------------------------------------------------------

def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "number": _is_number,
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "null": lambda v: v is None,
}


def check_schema(value, schema, root, path="case"):
    """Check the subset of JSON Schema that this project's schema uses.

    An unsupported keyword raises an exception rather than being ignored, so
    the schema cannot state a rule that is silently left unenforced.
    """
    errors = []
    for keyword, rule in schema.items():
        if keyword in ANNOTATIONS:
            continue
        if keyword == "$ref":
            target = root
            for part in rule[2:].split("/"):
                target = target[part]
            errors += check_schema(value, target, root, path)
        elif keyword == "type":
            names = rule if isinstance(rule, list) else [rule]
            if not any(TYPES[name](value) for name in names):
                errors.append("%s: expected %s" % (path, " or ".join(names)))
        elif keyword == "const":
            if type(value) is not type(rule) or value != rule:
                errors.append("%s: must be %s" % (path, json.dumps(rule)))
        elif keyword == "enum":
            if value not in rule:
                errors.append("%s: not a permitted value" % path)
        elif keyword == "pattern":
            # fullmatch is stricter than JSON Schema only in refusing a
            # trailing newline; every pattern in the schema is anchored.
            if isinstance(value, str) and not re.fullmatch(rule, value):
                errors.append("%s: does not match the required format" % path)
        elif keyword == "minLength":
            if isinstance(value, str) and len(value) < rule:
                errors.append("%s: must not be empty" % path)
        elif keyword == "minimum":
            if _is_number(value) and value < rule:
                errors.append("%s: must be at least %s" % (path, rule))
        elif keyword == "minItems":
            if isinstance(value, list) and len(value) < rule:
                errors.append("%s: needs at least %d item(s)" % (path, rule))
        elif keyword == "items":
            if isinstance(value, list):
                for index, item in enumerate(value):
                    errors += check_schema(
                        item, rule, root, "%s[%d]" % (path, index)
                    )
        elif keyword == "required":
            if isinstance(value, dict):
                errors += [
                    "%s: missing property '%s'" % (path, name)
                    for name in rule if name not in value
                ]
        elif keyword == "properties":
            if isinstance(value, dict):
                for name, subschema in rule.items():
                    if name in value:
                        errors += check_schema(
                            value[name], subschema, root, "%s.%s" % (path, name)
                        )
        elif keyword == "additionalProperties" and rule is False:
            if isinstance(value, dict):
                errors += [
                    "%s: unrecognised property '%s'" % (path, name)
                    for name in value if name not in schema["properties"]
                ]
        else:
            raise NotImplementedError("unsupported schema keyword: %s" % keyword)
    return errors


# --- Rules beyond the schema -------------------------------------------------

def window_start_day(window):
    """Return the day that begins a window, for example 'week 2' -> 14."""
    period, number = window.split(" ")[:2]
    return int(number) * (7 if period == "week" else 1)


def validate_case(case):
    """Return a list of errors; an empty list means the case is valid."""
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    errors = check_schema(case, schema, schema)
    if errors:
        return errors  # The checks below rely on a sound structure.

    days = [stage["day"] for stage in case["stages"]]
    if any(later <= earlier for earlier, later in zip(days, days[1:])):
        errors.append("release days are not in strictly increasing order")

    seen = set()
    for stage in case["stages"]:
        for obs in stage["observations"]:
            if obs["id"] in seen:
                errors.append("%s: duplicate observation ID" % obs["id"])
            seen.add(obs["id"])
            if obs["id"].split("-")[0] != "D%d" % stage["day"]:
                errors.append("%s: ID prefix differs from release day" % obs["id"])
            if window_start_day(obs["window"]) > stage["day"]:
                errors.append("%s: observation postdates its release" % obs["id"])
            if _is_number(obs["value"]) and obs["unit"] is None:
                errors.append("%s: numeric value without a unit" % obs["id"])
    return errors


# --- Markdown consistency ----------------------------------------------------

def _markdown_row(obs):
    """Render an observation as Public_Case.md presents it."""
    value = "Unknown" if obs["value"] is None else str(obs["value"])
    cells = (
        obs["id"],
        "%s · %s" % (obs["source"].replace("_", " "), obs["window"]),
        obs["variable"].replace("_", " "),
        "%s %s" % (value, obs["unit"] or ""),
    )
    return tuple(cell.strip() for cell in cells)


def compare_markdown(case, text):
    """Return every difference between Public_Case.md and the JSON content.

    Leading and trailing whitespace is ignored. The JSON is canonical.
    """
    errors = []
    header, *sections = re.split(r"^## Release · day ", text, flags=re.MULTILINE)
    lines = [line.strip() for line in header.splitlines()]
    if "# " + case["title"] not in lines:
        errors.append("Markdown: title differs")
    if "· %s · v%s**" % (case["case_id"], case["version"]) not in header:
        errors.append("Markdown: case identifier or version differs")
    if case["instructions"].strip() not in lines:
        errors.append("Markdown: instructions differ")

    days = [section.splitlines()[0].strip() for section in sections]
    if days != [str(stage["day"]) for stage in case["stages"]]:
        return errors + ["Markdown: release days differ"]

    for stage, section in zip(case["stages"], sections):
        where = "Markdown day %d: " % stage["day"]
        prose, rows, tasks = [], [], []
        for line in section.splitlines()[1:]:
            line = line.strip()
            if line.startswith("|"):
                rows.append(tuple(c.strip() for c in line.strip("|").split("|")))
            elif re.match(r"\d+\. ", line):
                tasks.append(line.split(". ", 1)[1])
            elif line:
                prose.append(line)
        if prose != [stage["context"].strip()]:
            errors.append(where + "context differs")
        if tasks != [task.strip() for task in stage["tasks"]]:
            errors.append(where + "tasks differ")
        expected = [_markdown_row(obs) for obs in stage["observations"]]
        actual = rows[2:]  # Skip the heading and separator rows.
        if [row[0] for row in actual] != [row[0] for row in expected]:
            errors.append(where + "observation IDs or their order differ")
        else:
            errors += [
                where + "%s differs" % want[0]
                for want, got in zip(expected, actual) if want != got
            ]
    return errors


# --- Command line ------------------------------------------------------------

def report(case_id, benchmarks=BENCHMARKS):
    """Validate one case, print a summary and return True if it is valid."""
    try:
        case = load_case(case_id, benchmarks)
        markdown = Path(benchmarks) / case_id / "Public_Case.md"
        if not markdown.is_file():
            raise MalformedCaseError(["Public_Case.md is missing"])
        errors = compare_markdown(case, markdown.read_text(encoding="utf-8"))
        if errors:
            raise MalformedCaseError(errors)
    except MalformedCaseError as exc:
        print("%s: INVALID" % case_id)
        for error in exc.errors:
            print("  - " + error)
        return False

    stages = case["stages"]
    observations = [obs for stage in stages for obs in stage["observations"]]
    unknown = [obs["id"] for obs in observations if obs["value"] is None]
    padded = [
        obs["id"] for obs in observations
        if isinstance(obs["value"], str) and obs["value"] != obs["value"].strip()
    ]
    print("%s v%s: VALID" % (case_id, case["version"]))
    print("  observations: %d (%s)" % (len(observations), ", ".join(
        "day %d: %d" % (stage["day"], len(stage["observations"]))
        for stage in stages)))
    print("  recorded as unknown: %s" % (", ".join(unknown) or "none"))
    print("  Markdown and JSON: consistent")
    if padded:
        print("  note: surrounding whitespace in value: " + ", ".join(padded))
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate public benchmark cases.")
    parser.add_argument("case_id", nargs="*", help="default: every case")
    args = parser.parse_args(argv)
    case_ids = args.case_id or sorted(
        path.name for path in BENCHMARKS.iterdir() if path.is_dir()
    )
    try:
        results = [report(case_id) for case_id in case_ids]
    except UnknownCaseError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    return 0 if results and all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
