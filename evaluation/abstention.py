"""Corrected abstention rule, vendored from Project 8 (Addendum A7).

Provenance: Project-8-DocMind-FineTune commit 00a27a5,
docmind_ft/metrics.py `is_abstention_primary` (file sha256
7cdc3f3a891960160dd42b84dc684df68ae082c19a86f91328efc1b8632c6d10)
with its vendored phrase patterns from docmind_ft/vendor/scoring.py
(file sha256 5b9cea9904aaa420900447e99e40fdfd5319a5e8866f3cb8df6bca58e6eea99d)
and NO_EVIDENCE_ANSWER from docmind_ft/vendor/query.py. Fixtures in
tests/test_abstention_rule.py are P8 tests/test_metrics.py
test_abstention_primary (file sha256
cdd893fb2d04afc22f96a36eb944d084d276780d099ac3f49da6f48a4d3bd72c).
The P7 phrase matcher in evaluation/frozen/p7_scoring.py is banned
for abstention scoring; it remains frozen for clean()/provenance.
"""

import re
import unicodedata

NO_EVIDENCE_ANSWER = "I could not find relevant information in the indexed documents."

_ABSTAIN_PATTERNS = [
    r"(does\s*not|doesn't|did\s*not|didn't|do\s*not|don't)\s*(contain|mention|provide|include|report|specify|state|cover|discuss|address|give|have|say|offer|present)",
    r"\bnot\s*(mentioned|provided|reported|specified|stated|covered|discussed|addressed|included|found|available|present|given)\b",
    r"\bno\s*(information|mention|data|evidence|details|reference|record)\b",
    r"\b(cannot|can't|can\s*not|unable\s*to)\s*(find|answer|determine|locate|confirm)",
    r"\b(isn't|is\s*not|wasn't|was\s*not|aren't|are\s*not)\s*(mentioned|provided|reported|specified|stated|covered|discussed|included|available|present|given)",
    r"\b(not|n't)\s*(in|within)\s*the\s*(provided\s*|given\s*)?(context|document|paper|text|excerpt)",
]
_CITATION_MARKER = re.compile(r"\[c\d+\]", re.IGNORECASE)
_SENTENCE_END = re.compile(r"[.!?](?=\s|$)")
_THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_DASHES = {ord(c): "-" for c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"}
_SPACES = {ord(c): " " for c in "\u00a0\u2002\u2003\u2009\u200a\u202f\u205f\u3000"}
_QUOTES = {ord("\u2018"): "'", ord("\u2019"): "'", ord("\u201c"): '"', ord("\u201d"): '"'}
_ZERO_WIDTH = {ord(c): None for c in "\u200b\u200c\u200d\u2060\ufeff"}
_THOUSANDS_RE = re.compile(r"(?<![\d.])(\d{1,3})[ ,](?=\d{3}(?!\d))")


def _clean(text: str) -> str:
    """Vendored P8 clean(): typography normalization."""
    text = unicodedata.normalize("NFKC", text or "")
    text = _THINK_RE.sub("", text)
    text = text.translate(_ZERO_WIDTH).translate(_DASHES).translate(_SPACES).translate(_QUOTES)
    text = _THOUSANDS_RE.sub(r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def _phrase_match(text: str) -> bool:
    cleaned = _clean(text)
    return any(re.search(p, cleaned, re.IGNORECASE) for p in _ABSTAIN_PATTERNS)


def _first_sentence(text: str) -> str:
    match = _SENTENCE_END.search(text)
    return text[: match.end()] if match else text


def is_abstention_primary(output: str) -> bool:
    """Corrected abstention rule (P8 P0-1).

    Counts an output as an abstention only when it is the exact
    abstention sentence, or a short refusal: the first sentence
    (at most 25 words) matches the vendored refusal phrases, the
    output carries no [cN] citation, and it is at most 40 words.
    """
    text = output.strip()
    if text == NO_EVIDENCE_ANSWER:
        return True
    if _CITATION_MARKER.search(text):
        return False
    if len(text.split()) > 40:
        return False
    first_sentence = _first_sentence(text)
    if len(first_sentence.split()) > 25:
        return False
    return _phrase_match(first_sentence)
