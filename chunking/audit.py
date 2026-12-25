"""Minimal chunking audit (S6).

Stdlib-only, deterministic. Compares the two chunking schemes used in
Project 9 on a plain-text input:

- ``fixed``: global word stream, ``target_words`` per chunk with
  ``overlap_words`` of word overlap (the R0-R2 baseline, 150/25).
- ``aligned``: sentence-aligned chunks, target ``target_words``,
  never cutting a sentence, overlap by whole sentences covering at
  least ``overlap_words``, hard maximum ``max_words`` (the R3 scheme;
  a single sentence longer than ``max_words`` is emitted whole and
  flagged oversize rather than cut).

The audit reports chunk sizes and how many source sentences survive
whole inside at least one chunk. With ``--evidence`` (one evidence
sentence per line) it also classifies each evidence sentence as
whole-in-one-chunk, cut (present in the source but whole in no
chunk), or absent from the source. That last ratio is a chunking
property only: it is not retrieval bearing, which additionally
requires the chunk to be retrieved.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

_ABBREVIATIONS = {
    "al",
    "dr",
    "e.g",
    "eq",
    "etc",
    "fig",
    "i.e",
    "mr",
    "mrs",
    "ms",
    "no",
    "prof",
    "sec",
    "st",
    "vs",
}
_SENTENCE_END = re.compile(r"[.!?]+[\"')\]]*\s+(?=[A-Z0-9\"'(\[])")
_WORD = re.compile(r"\S+")


def split_sentences(text: str) -> list[str]:
    """Split text into sentences, keeping terminal punctuation.

    Deterministic and deliberately simple: a boundary is terminal
    punctuation followed by whitespace and a capital, digit, quote,
    or opening bracket, unless the word before the punctuation is a
    known abbreviation. Blank lines also end a sentence.
    """
    sentences: list[str] = []
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = " ".join(paragraph.split())
        if not paragraph:
            continue
        start = 0
        for match in _SENTENCE_END.finditer(paragraph):
            head = paragraph[start : match.start()]
            last_word = head.rsplit(" ", 1)[-1].strip("\"'()[]").lower()
            last_word = last_word.rstrip(".")
            if last_word in _ABBREVIATIONS:
                continue
            sentence = paragraph[start : match.end()].strip()
            if sentence:
                sentences.append(sentence)
            start = match.end()
        tail = paragraph[start:].strip()
        if tail:
            sentences.append(tail)
    return sentences


def _words(text: str) -> list[str]:
    return _WORD.findall(text)


def chunk_fixed(text: str, target_words: int = 150, overlap_words: int = 25) -> list[str]:
    """Fixed word-window chunks (R0-R2 baseline scheme)."""
    if target_words <= 0:
        raise ValueError("target_words must be positive")
    if not 0 <= overlap_words < target_words:
        raise ValueError("overlap_words must be in [0, target_words)")
    words = _words(text)
    if not words:
        return []
    step = target_words - overlap_words
    chunks = []
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start : start + target_words]))
        if start + target_words >= len(words):
            break
    return chunks


def chunk_aligned(
    text: str,
    target_words: int = 150,
    overlap_words: int = 25,
    max_words: int = 250,
) -> list[str]:
    """Sentence-aligned chunks (R3 scheme); never cuts a sentence."""
    if target_words <= 0 or max_words < target_words:
        raise ValueError("require 0 < target_words <= max_words")
    if overlap_words < 0:
        raise ValueError("overlap_words must be non-negative")
    sentences = split_sentences(text)
    counts = [len(_words(s)) for s in sentences]
    chunks: list[str] = []
    index = 0
    while index < len(sentences):
        total = 0
        end = index
        while end < len(sentences):
            if end > index and total + counts[end] > max_words:
                break
            total += counts[end]
            end += 1
            if total >= target_words:
                break
        chunks.append(" ".join(sentences[index:end]))
        if end >= len(sentences):
            break
        # Overlap: step back over whole sentences covering at least
        # overlap_words, but always advance by at least one sentence.
        back = end
        covered = 0
        while back > index + 1 and covered < overlap_words:
            back -= 1
            covered += counts[back]
        index = back if covered >= overlap_words else end
    return chunks


def _normalize(text: str) -> str:
    return " ".join(text.lower().split())


def _percentile(values: list[int], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = min(len(ordered) - 1, int(pct * len(ordered)))
    return float(ordered[rank])


@dataclass
class AuditResult:
    mode: str
    n_words: int
    n_sentences: int
    n_chunks: int
    chunk_words_mean: float
    chunk_words_min: int
    chunk_words_max: int
    chunk_words_p95: float
    oversize_chunks: int
    sentences_whole_in_one_chunk: int
    sentences_cut: int
    sentence_cut_rate: float
    evidence_total: int | None = None
    evidence_whole_in_one_chunk: int | None = None
    evidence_cut: int | None = None
    evidence_absent: int | None = None
    evidence_whole_rate_of_present: float | None = None


def audit_text(
    text: str,
    mode: str = "aligned",
    target_words: int = 150,
    overlap_words: int = 25,
    max_words: int = 250,
    evidence: list[str] | None = None,
) -> AuditResult:
    """Audit one chunking mode on ``text``."""
    if mode == "fixed":
        chunks = chunk_fixed(text, target_words, overlap_words)
    elif mode == "aligned":
        chunks = chunk_aligned(text, target_words, overlap_words, max_words)
    else:
        raise ValueError(f"unknown mode: {mode!r} (expected fixed|aligned)")
    sentences = split_sentences(text)
    normalized_chunks = [_normalize(c) for c in chunks]
    whole = sum(1 for s in sentences if any(_normalize(s) in chunk for chunk in normalized_chunks))
    sizes = [len(_words(c)) for c in chunks]
    result = AuditResult(
        mode=mode,
        n_words=len(_words(text)),
        n_sentences=len(sentences),
        n_chunks=len(chunks),
        chunk_words_mean=round(sum(sizes) / len(sizes), 2) if sizes else 0.0,
        chunk_words_min=min(sizes) if sizes else 0,
        chunk_words_max=max(sizes) if sizes else 0,
        chunk_words_p95=_percentile(sizes, 0.95),
        oversize_chunks=sum(1 for size in sizes if size > max_words),
        sentences_whole_in_one_chunk=whole,
        sentences_cut=len(sentences) - whole,
        sentence_cut_rate=(
            round((len(sentences) - whole) / len(sentences), 4) if sentences else 0.0
        ),
    )
    if evidence is not None:
        normalized_source = _normalize(text)
        whole_ev = cut_ev = absent_ev = 0
        for item in evidence:
            needle = _normalize(item)
            if not needle:
                continue
            if needle not in normalized_source:
                absent_ev += 1
            elif any(needle in chunk for chunk in normalized_chunks):
                whole_ev += 1
            else:
                cut_ev += 1
        present = whole_ev + cut_ev
        result.evidence_total = whole_ev + cut_ev + absent_ev
        result.evidence_whole_in_one_chunk = whole_ev
        result.evidence_cut = cut_ev
        result.evidence_absent = absent_ev
        result.evidence_whole_rate_of_present = round(whole_ev / present, 4) if present else None
    return result


def _read_input(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m chunking",
        description="Chunking audit for Project 9 schemes (S6).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    audit = subparsers.add_parser("audit", help="Audit fixed vs sentence-aligned chunking.")
    audit.add_argument("--input", required=True, help="Text file, or - for stdin.")
    audit.add_argument(
        "--evidence",
        help="Optional file with one evidence sentence per line.",
    )
    audit.add_argument(
        "--mode",
        choices=["fixed", "aligned", "both"],
        default="both",
    )
    audit.add_argument("--target-words", type=int, default=150)
    audit.add_argument("--overlap-words", type=int, default=25)
    audit.add_argument("--max-words", type=int, default=250)
    audit.add_argument("--json", action="store_true", help="Emit JSON.")
    args = parser.parse_args(argv)

    text = _read_input(args.input)
    evidence = None
    if args.evidence:
        evidence = [
            line.strip()
            for line in Path(args.evidence).read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    modes = ["fixed", "aligned"] if args.mode == "both" else [args.mode]
    results = [
        audit_text(
            text,
            mode=mode,
            target_words=args.target_words,
            overlap_words=args.overlap_words,
            max_words=args.max_words,
            evidence=evidence,
        )
        for mode in modes
    ]
    if args.json:
        print(json.dumps([asdict(r) for r in results], indent=2))
    else:
        for result in results:
            print(f"[{result.mode}]")
            for key, value in asdict(result).items():
                if key != "mode" and value is not None:
                    print(f"  {key}: {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
