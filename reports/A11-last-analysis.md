# A11 last analysis (descriptive, recompute-only)

Sealed A4.6 outputs, A9.3 mapping unchanged, no generation, no verdict. Precision/recall/F1 use the evaluator's best-F1 reference per question; type is that reference's type. Span-token recall is max recall over extractive references.

## Run 1
### base (mean answer 76.1 words; span recall>=0.8 0.605 of 960 extractive)
| Type | n | P | R | F1 |
|---|---|---|---|---|
| overall | 1451 | 0.217 | 0.623 | 0.269 |
| extractive | 801 | 0.183 | 0.746 | 0.257 |
| abstractive | 338 | 0.134 | 0.517 | 0.179 |
| boolean | 204 | 0.525 | 0.569 | 0.525 |
| none | 108 | 0.148 | 0.148 | 0.148 |

### qwen (mean answer 45.3 words; span recall>=0.8 0.576 of 960 extractive)
| Type | n | P | R | F1 |
|---|---|---|---|---|
| overall | 1451 | 0.303 | 0.626 | 0.360 |
| extractive | 786 | 0.268 | 0.734 | 0.353 |
| abstractive | 342 | 0.179 | 0.471 | 0.225 |
| boolean | 202 | 0.495 | 0.510 | 0.496 |
| none | 121 | 0.554 | 0.554 | 0.554 |

### ft (mean answer 19.5 words; span recall>=0.8 0.447 of 960 extractive)
| Type | n | P | R | F1 |
|---|---|---|---|---|
| overall | 1451 | 0.406 | 0.603 | 0.446 |
| extractive | 776 | 0.338 | 0.649 | 0.404 |
| abstractive | 320 | 0.228 | 0.368 | 0.247 |
| boolean | 210 | 0.686 | 0.686 | 0.686 |
| none | 145 | 0.759 | 0.759 | 0.759 |

## Run 2
### base (mean answer 76.1 words; span recall>=0.8 0.607 of 960 extractive)
| Type | n | P | R | F1 |
|---|---|---|---|---|
| overall | 1451 | 0.218 | 0.623 | 0.269 |
| extractive | 801 | 0.184 | 0.745 | 0.258 |
| abstractive | 338 | 0.135 | 0.518 | 0.180 |
| boolean | 204 | 0.525 | 0.569 | 0.525 |
| none | 108 | 0.148 | 0.148 | 0.148 |

### qwen (mean answer 45.3 words; span recall>=0.8 0.576 of 960 extractive)
| Type | n | P | R | F1 |
|---|---|---|---|---|
| overall | 1451 | 0.303 | 0.626 | 0.360 |
| extractive | 786 | 0.268 | 0.734 | 0.353 |
| abstractive | 342 | 0.179 | 0.471 | 0.225 |
| boolean | 202 | 0.495 | 0.510 | 0.496 |
| none | 121 | 0.554 | 0.554 | 0.554 |

### ft (mean answer 19.5 words; span recall>=0.8 0.447 of 960 extractive)
| Type | n | P | R | F1 |
|---|---|---|---|---|
| overall | 1451 | 0.406 | 0.603 | 0.446 |
| extractive | 776 | 0.338 | 0.649 | 0.404 |
| abstractive | 320 | 0.228 | 0.368 | 0.247 |
| boolean | 210 | 0.686 | 0.686 | 0.686 |
| none | 145 | 0.759 | 0.759 | 0.759 |

## Evidence-F1 wiring check

Gold evidence (first reference) fed as predictions: Evidence F1 0.9998, Answer F1 1.0000, missing 0. The evaluator wiring is correct; the sealed 0.0021 is the exact-string paragraph-match artifact.

## Evaluator integrity

Local qasper_evaluator.py SHA-256 `781aba7cd8e524bef4f0a1b4bf3504e5b02cb1d8d5bf32a8f0a89dfa83e86bfe`; tarball member `781aba7cd8e524bef4f0a1b4bf3504e5b02cb1d8d5bf32a8f0a89dfa83e86bfe`; identical: True (6345 bytes). Crash fix: our call site only: get_answers_and_evidence(data, False) replacing get_answers_and_evidence(str(path)) missing text_evidence_only argument; evaluator file unmodified.
