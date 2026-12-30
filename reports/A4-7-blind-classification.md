# A4.7 Blind classification addendum (2026-12-31)

Hamza completed all 25 pre-registered blind loss cases before the
2027-01-02 deadline. Labels were recorded case by case without
revealing the script/Sol labels or per-case correctness.

Exact-label agreement was 4/25 (16.0%). Cohen's kappa was 0.028
(observed agreement 0.160; chance agreement 0.136).

This low agreement must not be read as a clean human validation of
the loss taxonomy. The label sets were not identical: Hamza was
offered `bearing-answered-but-scorer-miss` and `bearing-refused`,
while the stored Sol labels used `bearing-answered` and contained
no refused cases. No post-hoc label mapping was applied. The
presentation also showed the question, gold fact, evidence sentence,
and model answer, but not the retrieved context, so retrieval-state
labels could not always be determined from the displayed material.

Conclusion: A4.7 was completed on time, but it does not establish
human agreement for the script-assigned loss categories. The
categories remain descriptive, and no headline result depends on
them.

Hamza label counts: absent 2; present-not-bearing 3;
bearing-not-answered 4; bearing-answered-but-scorer-miss 8;
bearing-refused 0; other 8.

Stored Sol label counts: absent 5; present-not-bearing 5;
bearing-not-answered 5; bearing-answered 5; other 5.
