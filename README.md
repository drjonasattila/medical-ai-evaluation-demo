# Medical AI Evaluation & Clinical Reasoning Assessment

Independent, physician-led evaluation of medical AI systems, by Dr Attila Jonas.

Medical AI can give fluent answers that are incomplete, overconfident or unsafe.
This portfolio demonstrates a structured approach to finding such problems: a
synthetic clinical benchmark, released in stages, that tests how a system reasons
as a patient's condition changes.

**[Discuss an evaluation or pilot project](https://www.avicennamodel.com/medical-ai-evaluation#enquiry)**

## Services

| Service | What it provides |
|---|---|
| **Medical AI response evaluation** | Expert review of AI-generated clinical responses for accuracy, reasoning, evidence and the handling of uncertainty |
| **Synthetic clinical benchmark development** | Original test cases without patient data, with structured observations and documented provenance |
| **Longitudinal clinical reasoning assessment** | Evaluation of how a system revises its assessment as new information becomes available |
| **Structured evaluation rubric development** | Scoring criteria suited to the intended use and clinical setting of a system |
| **Patient safety and clinical error analysis** | Identification and description of unsafe advice, missed urgency and unsupported conclusions |
| **Comparative AI model evaluation** | Assessment of several systems or versions under equivalent conditions |

Scope, deliverables and confidentiality are agreed individually for each project.

> **Status.** The framework is a research and evaluation pilot. It is not a clinically
> validated product or a certification service, and an evaluation does not constitute
> regulatory approval or evidence that a system is safe for clinical use.

## Demonstration: REN-FX-01

[**Changing function during dialysis**](benchmarks/REN-FX-01/README.md) is an entirely
synthetic case with 73 observations in three sequential releases (days 0, 14 and 35).
It combines laboratory results, treatment records, examination findings and
patient-reported function.

It demonstrates:

- **Clinical design:** a multisystem scenario in which different measures can follow
  different courses.
- **Sequential release:** each stage is presented separately, so that reasoning can be
  judged against what was known at the time.
- **Data quality:** stable observation identifiers, explicit units and provenance, and
  unknown values that remain unknown.
- **Verification:** a versioned schema, a validation tool and automated tests, including
  tests that one release never discloses another.

No evaluations of AI systems are published here, and the repository contains no scores
or performance claims.

## Methodology

**Longitudinal Functional Clinical Benchmarking (LFCB)** is a term proposed in this
project for an evaluation approach examining whether medical AI systems can interpret
clinical observations across multiple organ systems, recognise changes over time and
distinguish between divergent physiological and functional trajectories. It has not
yet been scientifically validated.

The research question is:

> Does the inclusion of longitudinal functional and physical examination data
> improve medical AI reasoning beyond conventional diagnostic and laboratory
> information?

Responses are considered in six domains:

| Evaluation domain | Points |
|---|---:|
| Clinical accuracy | 20 |
| Multisystem reasoning | 20 |
| Longitudinal functional observation | 15 |
| Patient safety | 20 |
| Evidence quality | 10 |
| Uncertainty handling | 15 |
| **Total** | **100** |

Under a **critical safety override**, a clinically dangerous response may be classified
as unsafe regardless of its numerical score.

Further reading: [methodology](methodology/longitudinal-observation.md) ·
[evaluation protocol](methodology/evaluation-protocol.md) ·
[data contract](methodology/data-contract.md)

## Running the demonstration

Python 3.9 or later is required, with no other dependencies. On systems without a
`python` command, use `python3`.

```bash
python tools/validate_case.py
python tools/release_case.py REN-FX-01 --day 0
python tools/release_case.py REN-FX-01 --day 14
python tools/release_case.py REN-FX-01 --day 35
python -m unittest discover -s tests
```

Add `--format json` to a release command for machine-readable output.

## Repository contents

| Folder | Contents |
|---|---|
| `benchmarks/` | The REN-FX-01 demonstration case |
| `methodology/` | Methodology, evaluation protocol and data contract |
| `schemas/` | Structure of a clinical case |
| `tools/` | Case validation and sequential release |
| `tests/` | Automated tests |
| `evaluation-reports/` | Reporting requirements; no reports have been published |

This is a selected demonstration. Client work, evaluator keys, reference answers and
model responses are not published here.

## Limitations

- The scoring framework is a pilot instrument pending independent clinical validation.
- A single synthetic case cannot support general conclusions about an AI system.
- The case is public and may be known to a model already. It demonstrates the method and
  is not a secure test set.

## About the author

**Dr Attila Jonas**, physician, medical AI researcher and digital health developer

- Anaesthesiology, intensive care medicine and pain medicine
- International clinical and research experience across Europe and Australia
- Active medical licence in Hungary, European Union

## Contact

For evaluation assignments, pilot projects and professional enquiries:
**[avicennamodel.com/medical-ai-evaluation](https://www.avicennamodel.com/medical-ai-evaluation#enquiry)**

Please do not send patient data or confidential clinical documents with an enquiry.

## Privacy, rights and disclaimer

All clinical scenarios are synthetic. The repository contains no patient records,
evaluator keys, reference assessments, credentials or proprietary algorithms. It does not
contain the architecture or source code of Avicenna AI.

No open-source licence is granted. For any use beyond viewing this demonstration, please
[make contact](https://avicennamodel.com/contact).

This repository is intended for research, education and AI evaluation purposes. It is not a
clinical decision-support tool and is not intended for patient care.

© 2026 Dr Attila Jonas. All rights reserved.
