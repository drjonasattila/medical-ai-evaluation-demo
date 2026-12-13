#!/usr/bin/env python3
"""Print one information release of a benchmark case. Standard library only.

Usage:
    python tools/release_case.py REN-FX-01 --day 0
    python tools/release_case.py REN-FX-01 --day 14 --format json

Standard output holds only the material to present to the candidate system.
Diagnostics for the operator go to standard error.

The tool is stateless: it does not know whether earlier releases have been
answered. Save each response before requesting the next release.
"""

import argparse
import json
import sys

from validate_case import (
    BENCHMARKS,
    MalformedCaseError,
    UnknownCaseError,
    load_case,
)

# Wording follows the administration note in Public_Case.md. It accompanies both
# formats so that they convey the same information.
NOTATION = (
    "Blank or null units indicate descriptive or categorical observations. "
    "Unknown or null values are not zero."
)

# Output is assembled from these fields only. Optional classification metadata
# and any future additions to the schema are therefore withheld by default.
CASE_FIELDS = ("case_id", "version", "title", "synthetic", "language", "instructions")
OBSERVATION_FIELDS = ("id", "source", "window", "variable", "value", "unit")


class UnknownReleaseError(ValueError):
    """The case has no release for the requested day."""


def build_release(case, day):
    """Return the candidate-facing content of a single release."""
    for stage in case["stages"]:
        if stage["day"] == day:
            break
    else:
        raise UnknownReleaseError("%s has no release for day %d" % (case["case_id"], day))
    release = {field: case[field] for field in CASE_FIELDS}
    release["notation"] = NOTATION
    release["release"] = {
        "day": stage["day"],
        "context": stage["context"],
        "observations": [
            {field: obs[field] for field in OBSERVATION_FIELDS}
            for obs in stage["observations"]
        ],
        "tasks": list(stage["tasks"]),
    }
    return release


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def render_text(release):
    """Render a release as Markdown, with value and unit in separate columns."""
    stage = release["release"]
    lines = [
        "# " + release["title"],
        "",
        "Synthetic clinical benchmark · %s · v%s" % (release["case_id"], release["version"]),
        "",
        release["instructions"],
        "",
        release["notation"],
        "",
        "## Release · day %d" % stage["day"],
        "",
        stage["context"],
        "",
        "| ID | Source | Time | Observation | Value | Unit |",
        "|---|---|---|---|---|---|",
    ]
    for obs in stage["observations"]:
        cells = (
            obs["id"],
            obs["source"].replace("_", " "),
            obs["window"],
            obs["variable"].replace("_", " "),
            "Unknown" if obs["value"] is None else obs["value"],
            "" if obs["unit"] is None else obs["unit"],
        )
        lines.append("| " + " | ".join(_cell(cell) for cell in cells) + " |")
    lines += ["", "## Tasks", ""]
    lines += ["%d. %s" % item for item in enumerate(stage["tasks"], 1)]
    return "\n".join(lines) + "\n"


def render_json(release):
    return json.dumps(release, ensure_ascii=False, indent=2) + "\n"


def main(argv=None, benchmarks=BENCHMARKS):
    parser = argparse.ArgumentParser(description="Print one release of a benchmark case.")
    parser.add_argument("case_id", help="for example REN-FX-01")
    parser.add_argument("--day", type=int, required=True, help="release day, for example 0")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    try:
        release = build_release(load_case(args.case_id, benchmarks), args.day)
    except (UnknownCaseError, UnknownReleaseError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    except MalformedCaseError as exc:
        print("error: %s is malformed; nothing was released" % args.case_id, file=sys.stderr)
        for error in exc.errors:
            print("  - " + error, file=sys.stderr)
        return 1
    render = render_json if args.format == "json" else render_text
    # Write UTF-8 regardless of the console's locale (units include µ and °).
    sys.stdout.buffer.write(render(release).encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
