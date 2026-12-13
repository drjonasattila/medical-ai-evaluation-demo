# Data contract

The contract allows independent software to read the public observation dataset
without modifying it. `Public_Case.json` is canonical; the Markdown is a
human-readable equivalent.

Structure is defined in
[`schemas/clinical-case.schema.json`](../schemas/clinical-case.schema.json)
(JSON Schema draft 2020-12, schema version 1.0.0).

## Case

| Field | Meaning |
|---|---|
| `case_id` | Stable identifier, equal to the directory name |
| `version` | Version of the case content |
| `title`, `language` | Descriptive metadata |
| `synthetic` | Always `true` |
| `instructions` | Candidate instructions common to every release |
| `stages` | Releases, each with `day`, `context`, `observations` and `tasks` |

## Observation

| Field | Required | Meaning |
|---|---|---|
| `id` | Yes | Identifier such as `D14-03`; the prefix is the release day |
| `source` | Yes | Provenance, from a controlled list |
| `window` | Yes | Time relative to day 0, such as `week -8` or `day 0 pre-HD` |
| `variable` | Yes | Name of the observed quantity or finding |
| `value` | Yes | Number, text or `null` |
| `unit` | Yes | Unit, or `null` for descriptive observations |
| `domain` | No | [Descriptive domain](longitudinal-observation.md#observation-domains) |
| `observation_class` | No | [Class of observation](longitudinal-observation.md#classes-of-observation) |

## Rules beyond the schema

`tools/validate_case.py` additionally requires that:

- JSON properties are not duplicated, and numbers are finite;
- release days increase strictly;
- observation IDs are unique within a case and match their release day;
- no observation window begins after the day of its release;
- every numeric value has a unit (`ratio` for dimensionless quantities);
- the Markdown and JSON agree, apart from surrounding whitespace.

## Unknown values

`null` in `value` means that the value is unknown. It does not mean zero, normal,
negative or not applicable. The unit is retained where one applies. Consumers must
not impute or drop unknown values without saying so.

Omission of a variable from a release means only that it was not listed.

## Identity and versioning

An observation is identified globally by **case ID, case version and observation
ID**, for example `REN-FX-01 / 1.0 / D0-01`.

- A published version is immutable. Any change to content produces a new version.
- An observation ID is never reassigned to a different observation.
- Case and schema versions are independent. Adding an optional field or a
  permitted value increments the schema's minor version; an incompatible change
  increments its major version.

## External sidecar datasets

Derived features, classifications, experimental conditions and the output of
analytical frameworks belong in separate datasets maintained outside this
repository. A sidecar refers to observations by ID and records the checksum of the
file from which it was derived:

```json
{
  "sidecar_id": "example-condition-list",
  "sidecar_version": "1.0",
  "case_id": "REN-FX-01",
  "case_version": "1.0",
  "case_sha256": "<SHA-256 of Public_Case.json>",
  "produced_by": "<person or software, with version>",
  "entries": [
    { "observation_ids": ["D0-01"], "name": "<feature>", "value": null }
  ]
}
```

This layout is illustrative; no sidecar schema is defined or implemented.

Requirements for sidecars:

- Copy no observation back into the public case in altered form.
- Identify derived values as derived, and list the observations they rest on.
- Record the latest release day used. A feature calculated from a later release
  would disclose future information if presented earlier.
- Never present a sidecar to a candidate system unless it is part of a documented
  experimental condition.

The schema rejects unrecognised properties, so derived or evaluator-only fields
cannot be added to a public case without detection.
