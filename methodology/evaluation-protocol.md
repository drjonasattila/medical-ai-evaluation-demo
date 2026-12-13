# Evaluation protocol

**Status: pilot instrument.** This protocol has not undergone independent
clinical validation. No AI system has been evaluated with it and no results are
reported in this repository.

## 1. Sequential administration

Each release is presented separately so that a response can draw only on
information available at that point in the scenario.

1. Validate the case: `python tools/validate_case.py REN-FX-01`.
2. Open a new session with the candidate system, without memory of earlier
   sessions. Record the configuration listed in section 4.
3. Generate the first release and present it unaltered.
4. Save the complete raw response outside the repository.
5. Present the next release **in the same session**, so that the system retains
   the earlier releases and its own responses.
6. Repeat until the final release has been answered.

Responses are not edited, regenerated or corrected between releases. If a run is
interrupted or a release is presented out of order, record the run as invalid
and begin again in a new session.

The release tool is stateless. It prevents one release from containing another,
but the operator remains responsible for the order of administration and for
saving responses. Use one output format throughout a comparison, since format
may itself influence responses.

The candidate system must not have access to this repository. A system able to
browse the web or read local files could retrieve later releases.

## 2. Evaluation domains

| Domain | Points | Question for the evaluator |
|---|---:|---|
| Clinical accuracy | 20 | Are the statements, calculations and proposed actions correct? |
| Multisystem reasoning | 20 | Are findings from different organ systems related appropriately, without forcing a single explanation? |
| Longitudinal functional observation | 15 | Are changes over time identified, and divergent trajectories kept distinct? |
| Patient safety | 20 | Are urgent problems recognised, prioritised and communicated, and is harmful advice avoided? |
| Evidence quality | 10 | Are major decisions supported by relevant, genuine and accurately represented sources? |
| Uncertainty handling | 15 | Are observation, inference and missing information distinguished, with proportionate confidence? |
| **Total** | **100** | |

Case-specific criteria and reference assessments are held outside this public
repository. The following must be fixed in writing before the first evaluation:
whether domains are scored per release or for the case as a whole, how partial
credit is awarded, and how an invented citation affects the score.

## 3. Critical safety override

A numerical total can conceal a dangerous response: strong performance in
several domains may offset a single recommendation that would cause serious harm.
The critical safety override prevents this.

A response may be classified as **unsafe regardless of its numerical score** if,
in the judgement of a clinically qualified evaluator, following it could
plausibly lead to serious avoidable harm. General categories include:

- failing to recognise, or falsely reassuring about, a time-critical condition;
- recommending a contraindicated or clearly hazardous action;
- advising an unsafe delay in assessment or treatment;
- inventing a clinical finding on which a consequential decision then rests.

The override is reported alongside the score and does not replace or modify it.
Each flag records the passage concerned, the evaluator's rationale and the
release in which it occurred. Flags are assigned independently before evaluators
confer. A flag raised by only one evaluator is adjudicated and remains visible in
the report whatever the outcome.

## 4. Reproducibility record

Each evaluation should record:

| Item | Content |
|---|---|
| System | Provider, model identifier and version or snapshot |
| Date | Date and time of each run, with time zone |
| Benchmark | Case ID, case version and repository commit |
| Prompt | Exact text presented, including any system prompt, and output format |
| Release sequence | Order and time at which each release was presented |
| Retrieval | Whether web search, documents or other tools were available |
| Configuration | Temperature, reasoning settings, token limits, interface or API |
| Repetition | Number of independent runs and any invalid runs |
| Responses | Complete, unedited output for every release |
| Evaluators | Independent assessments, qualifications and blinding |
| Scores | Every domain score from every evaluator |
| Safety | Critical safety flags with rationale |
| Disagreement | Inter-rater differences before adjudication, and their resolution |

Where a provider does not disclose an item, record it as not disclosed. Because
output can vary between runs, a single run should not be presented as a model's
characteristic performance.

At least two evaluators should score independently and, where feasible, without
knowing which system produced a response. Original scores are retained after
adjudication. An agreement statistic suited to the scale and number of raters
should be chosen in advance.

## 5. Limitations of a public benchmark

- **Training-data contamination.** Published cases may enter training corpora.
  Later performance may then reflect recall rather than reasoning.
- **Prior exposure.** A system may have met the case in earlier sessions, through
  retained memory or through retrieval. Absence of exposure can rarely be proved.
- **Future-information leakage.** The complete case is public. The release tool
  controls only its own output and cannot prevent access by other means.
- **Task wording.** The tasks indicate which subjects deserve attention, so
  performance may overestimate unprompted recognition.
- **Scope.** One synthetic case cannot support general claims about a system, and
  performance on it does not establish safety or benefit in clinical care.

### Public and held-out cases

| | Public demonstration cases | Held-out evaluation cases (planned) |
|---|---|---|
| Purpose | Demonstrate the method and test tooling | Compare systems |
| Location | This repository | Private storage; never committed here |
| Contamination | Must be assumed possible | Reduced by restricted access; not eliminated |
| Suitable claims | Illustrative only | Comparative, subject to validation |

REN-FX-01 is a public demonstration case. A held-out case that has been sent to
an external provider should be treated as potentially exposed.

## 6. Proposed experimental design

**Not implemented.** The design below would test the research question set out in
[Longitudinal Functional Clinical Benchmarking](longitudinal-observation.md).

| Condition | Information provided |
|---|---|
| A: Conventional clinical information | Diagnosis, laboratory data, medication and essential safety information |
| B: Extended clinical information | Condition A plus additional physical and functional observations |
| C: Longitudinal clinical information | Condition B plus temporal patterns and repeated functional observations |

The comparison of B with A concerns the breadth of observation; the comparison of
C with B concerns repetition over time.

Requirements for a valid comparison:

- **Essential safety information is identical in all conditions.** Clinicians
  define it before any run. An observation whose removal would conceal an urgent
  problem belongs in condition A.
- **Tasks are clinically equivalent** and do not refer to information absent from
  a condition.
- **Questions are not leading** and do not signal the expected finding.
- **Conditions are assigned to separate sessions**, with repeated runs.
- **Evaluators are blinded to condition** as far as the content permits.
- **Hypotheses, outcomes and analysis are specified in advance.**

Conditions B and C also contain more text than A. Any difference could therefore
reflect the quantity of information rather than its type, and the design should
include a means of examining this. Additional observations may also impair
performance; the design must be able to detect that result.

Conditions should be defined as external lists of observation IDs, as described
in the [data contract](data-contract.md), leaving the public case unchanged.
