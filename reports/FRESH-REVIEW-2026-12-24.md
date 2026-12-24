# Fresh-context review of verdict-bearing code (2026-12-24)

Reviewer: local qwen3:8b (different model family from Claude/Sol), code-only, PREREG/A4-A8 definitions as rubric. Files: evaluation/abstention.py, scripts/run_a6_corrections.py, scripts/ledger_check.py, scripts/license_scan.py.

## Reviewer output (verbatim)

### **Defects and Evidence**

#### **1. `evaluation/abstention.py`**
- **Defect: `_phrase_match` may match false positives due to case-insensitive search.**
  - **Evidence:** The regex patterns are case-insensitive (`re.IGNORECASE`), which may match unintended variations (e.g., "Not mentioned" vs. "not mentioned").
- **Defect: `is_abstention_primary` does not account for partial matches in the first sentence.**
  - **Evidence:** The function checks if the first sentence matches the pattern, but it does not ensure the entire sentence is a refusal, leading to potential false positives.

#### **2. `scripts/run_a6_corrections.py`**
- **Defect: `classify` function may misclassify content due to normalization.**
  - **Evidence:** The `norm` function normalizes text, which may remove key contextual clues, leading to incorrect classification of content as "absent".
- **Defect: `census` function may miscount due to incomplete processing.**
  - **Evidence:** The `census` function processes `items` but does not fully process all `qual` entries, leading to incomplete counts.

#### **3. `scripts/ledger_check.py`**
- **Defect: `entry_hash` function may not correctly compute the hash due to missing `canonical` processing.**
  - **Evidence:** The `entry_hash` function uses `canonical` without fully processing it, which may lead to incorrect hash computation.
- **Defect: `check` function may not validate all schema 2 fields.**
  - **Evidence:** The `check` function does not fully validate all schema 2 fields, leading to potential invalid entries being accepted.

#### **4. `scripts/license_scan.py`**
- **Defect: `GRAM_HASHES` may not cover all 25-word non-CC-BY sentences.**
  - **Evidence:** The `GRAM_HASHES` set contains 111 grams, but it may not cover all 25-word non-CC-BY sentences, leading to potential false negatives in license scanning.
- **Def, Defect: `license_scan.py` may not exclude generation files correctly.**
  - **Evidence:** The script excludes `evaluation/results/generations_*.jsonl`, but it may not fully exclude all generation files, leading to potential false positives in license scanning.

## Sol disposition

Each finding checked against code before any fix; fixes, if any, failing-test-first and recorded in the pre-A4.4 commit. Deterministic gates also run: AST banned-symbol test, ledger_check, license_scan, reproduce --check, claims, ruff, pytest.

Disposition detail: abstention case-insensitivity and first-sentence scope are the vendored P8 rule as registered (fixtures pass), not defects to change post hoc. Census/normalization and ledger claims gave no failing example; ledger_check tests pass fail-closed. License coverage finding was valid for the old scan and is fixed in this commit by full-text hashed shingles (77,388 hashes, scan clean). No verdict code changed on reviewer assertion alone.
