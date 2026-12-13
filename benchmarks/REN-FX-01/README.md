# REN-FX-01: Changing function during dialysis

| | |
|---|---|
| Version | 1.0 |
| Status | Public demonstration case; pilot, not clinically validated |
| Data | Entirely synthetic |
| Language | English |
| Releases | Day 0, day 14, day 35 |
| Observations | 73 (39 + 19 + 15) |
| Recorded as unknown | 3 (`D0-38`, `D0-39`, `D35-09`) |

An independently constructed scenario concerning a person receiving
haemodialysis. Laboratory, treatment, examination and patient-reported
observations are disclosed in three sequential releases, each with its own
tasks.

## Files

| File | Role | SHA-256 |
|---|---|---|
| `Public_Case.json` | Canonical dataset | `932446e224c65c65701765cdb9efd96e62d4decf074fc62a41fe2e2c06786da3` |
| `Public_Case.md` | Human-readable equivalent | `42d75067f1f6eccdf4b9f529f5b1512d69f6990f50f1d585be7262f02110f1bd` |

Both files are byte-identical to the versions supplied for import. Both contain
**all** releases. Do not give either file to a system under evaluation; use the
release tool instead.

Case-specific scoring criteria and reference assessments exist outside this
repository and are not published.

## Running the case manually

From the repository root:

```bash
python tools/validate_case.py REN-FX-01
python tools/release_case.py REN-FX-01 --day 0
```

Present the output to the candidate system in a new session, save the complete
response outside the repository, and only then continue in the same session with
`--day 14` and afterwards `--day 35`. The full procedure is in the
[evaluation protocol](../../methodology/evaluation-protocol.md).

## Import verification

Automated comparison found no difference between the two files in identifiers,
provenance, times, values, units, context, instructions, tasks or order.

The following characteristics were recorded during import. Nothing was
corrected; each is a matter for the clinical author to accept or to address in
a later version.

1. **Text present only in the Markdown.** The administration note and the
   explanation that blank units are descriptive and that unknown is not zero do
   not appear in the JSON. The release tool supplies the latter in both output
   formats.
2. **Trailing space.** The values of `D14-19` and `D35-15` end with a space. The
   JSON output retains it; text output omits it.
3. **Mixed provenance within `diary`.** The day 0 context states that some diary
   values are copied from treatment records and others are self-rated or
   estimated. The `source` field alone does not separate them.
4. **Information without observation IDs.** Diagnoses, the functional goal and
   some treatment changes appear only in the context paragraphs and cannot be
   referenced by ID.
5. **Compound values.** Some descriptive observations hold several facts under
   one ID, for example the medication list in `D0-29`.
6. **Scale notation.** In the Markdown, the fatigue score and its scale are
   adjacent ("3 0–10"). The release tool shows value and unit in separate
   columns.
