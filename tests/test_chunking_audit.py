import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from chunking.audit import audit_text, chunk_aligned, chunk_fixed, main, split_sentences

TEXT = (
    "Alpha beta gamma delta epsilon zeta. "
    "Eta theta iota kappa lambda mu. "
    "Nu xi omicron pi rho sigma. "
    "Tau upsilon phi chi psi omega."
)


def test_split_sentences_keeps_abbreviations():
    text = "Dr. Smith et al. report gains. The gain holds."
    assert split_sentences(text) == [
        "Dr. Smith et al. report gains.",
        "The gain holds.",
    ]


def test_fixed_chunks_use_word_overlap():
    chunks = chunk_fixed(TEXT, target_words=10, overlap_words=4)
    assert chunks
    assert all(len(chunk.split()) <= 10 for chunk in chunks)
    first, second = chunks[0].split(), chunks[1].split()
    assert first[-4:] == second[:4]


def test_aligned_chunks_never_cut_a_sentence():
    result = audit_text(TEXT, mode="aligned", target_words=10, overlap_words=5)
    assert result.sentences_cut == 0
    assert result.sentence_cut_rate == 0.0
    for sentence in split_sentences(TEXT):
        assert any(sentence in chunk for chunk in chunk_aligned(TEXT, 10, 5))


def test_aligned_oversize_sentence_is_kept_whole_and_flagged():
    long_sentence = " ".join(["word"] * 30) + "."
    text = f"Short one here. {long_sentence} Another short one."
    result = audit_text(text, mode="aligned", target_words=10, overlap_words=3, max_words=20)
    assert result.oversize_chunks == 1
    assert result.sentences_cut == 0


def test_evidence_classification_whole_cut_absent():
    evidence = [
        "Eta theta iota kappa lambda mu.",
        "This sentence is not in the source.",
    ]
    aligned = audit_text(TEXT, mode="aligned", target_words=10, overlap_words=5, evidence=evidence)
    assert aligned.evidence_whole_in_one_chunk == 1
    assert aligned.evidence_cut == 0
    assert aligned.evidence_absent == 1
    assert aligned.evidence_whole_rate_of_present == 1.0


def test_fixed_mode_can_cut_evidence():
    # A 6-word evidence sentence cannot fit whole in a 5-word window.
    result = audit_text(
        TEXT,
        mode="fixed",
        target_words=5,
        overlap_words=1,
        evidence=["Eta theta iota kappa lambda mu."],
    )
    assert result.evidence_cut == 1
    assert result.evidence_whole_rate_of_present == 0.0


def test_cli_audit_json(tmp_path, capsys):
    source = tmp_path / "doc.txt"
    source.write_text(TEXT, encoding="utf-8")
    assert main(["audit", "--input", str(source), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert [row["mode"] for row in payload] == ["fixed", "aligned"]
    assert payload[1]["sentences_cut"] == 0
