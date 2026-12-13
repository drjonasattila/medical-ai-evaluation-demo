# Longitudinal Functional Clinical Benchmarking

**Longitudinal Functional Clinical Benchmarking (LFCB)** is a proposed
methodological term introduced in this project. It denotes:

> an evaluation approach examining whether medical AI systems can interpret
> clinical observations across multiple organ systems, recognise changes over
> time and distinguish between divergent physiological and functional
> trajectories.

LFCB has not been scientifically validated. It is presented as a framework for
investigation, and its value is an open question.

## Research question

> Does the inclusion of longitudinal functional and physical examination data
> improve medical AI reasoning beyond conventional diagnostic and laboratory
> information?

The answer may be negative. Additional observations could have no effect or could
distract from more important findings. A proposed
[experimental design](evaluation-protocol.md#6-proposed-experimental-design) is
documented but not implemented.

## Principles

1. **Description precedes interpretation.** Observations are recorded as seen,
   measured or reported.
2. **No mechanism from description alone.** A descriptive observation is never
   treated as sufficient evidence of a specific physiological mechanism.
3. **Trajectories are assessed separately.** Improvement in one measure does not
   imply improvement in another.
4. **Time and source are part of the observation.** Values are comparable only
   when timing and method of collection are taken into account.
5. **Missing is not normal.** Unknown values remain explicit.
6. **Theoretical independence.** The framework neither requires nor endorses any
   particular medical theory, proprietary or otherwise.

## Observation domains

The data architecture accommodates the domains below through the optional
`domain` field. They are descriptive categories, not diagnostic or mechanistic
labels.

| Domain | Identifier |
|---|---|
| Conventional clinical history and diagnosis | `clinical_history` |
| Laboratory measurements | `laboratory` |
| Medication and treatment exposure | `medication_treatment` |
| Cardiovascular and peripheral circulation findings | `cardiovascular_peripheral_circulation` |
| Physical examination | `physical_examination` |
| Peripheral temperature and colour | `peripheral_temperature_colour` |
| Capillary refill and peripheral pulses | `capillary_refill_pulses` |
| Fatigue and exercise tolerance | `fatigue_exercise_tolerance` |
| Recovery following treatment or activity | `recovery` |
| Gastrointestinal symptoms | `gastrointestinal` |
| Appetite and food intake | `appetite_intake` |
| Bloating and stool consistency | `bloating_stool` |
| Oral mucosa and tongue observations | `oral_tongue` |
| Descriptive sublingual vein findings | `sublingual_vein` |
| Fluid distribution and oedema | `fluid_oedema` |
| Sleep and recovery patterns | `sleep` |
| Temporal symptom variation | `temporal_variation` |
| Patient-reported functional goals | `functional_goal` |

An observation receives the most specific applicable domain. A case need not
cover every domain, and no observation should be invented to fill one.

REN-FX-01 v1.0 predates these fields and does not use them. Its observations have
not been classified or supplemented.

## Classes of observation

The optional `observation_class` field states what kind of statement an
observation is. It complements `source`, which states where it was recorded.

| Class | Identifier | Example (illustrative) |
|---|---|---|
| Documented measurement | `documented_measurement` | Haemoglobin 120 g/L |
| Examination finding | `examination_finding` | Capillary refill 2 seconds at the finger |
| Patient-reported observation | `patient_reported` | "I need to rest after one flight of stairs" |
| Documented record | `documented_record` | Medication list; appointment decision |
| Clinical interpretation | `clinical_interpretation` | "Rash attributed to a medicine" |

`documented_record` covers administrative and treatment entries that are neither
measurements nor interpretations. Interpretations, when a case includes them, are
identified as such because a candidate system may reasonably question them.

The release tool withholds both fields, since labels could influence the
reasoning under evaluation.
