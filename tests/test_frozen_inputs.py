from evaluation.frozen_inputs import load_hold, load_manifest, verify_frozen_inputs


def test_frozen_hashes_match():
    assert verify_frozen_inputs() == []


def test_hold_composition():
    rows = load_hold()
    assert len(rows) == 96
    assert sum(1 for r in rows if r["answerable"]) == 84
    assert sum(1 for r in rows if not r["answerable"]) == 12
    papers = {r["paper_id"] for r in rows}
    assert len(papers) == 24
    for pid in papers:
        assert sum(1 for r in rows if r["paper_id"] == pid) == 4


def test_manifest_matches_hold_papers():
    manifest = load_manifest()
    assert manifest["count"] == 24
    manifest_ids = {p["arxiv_id"] for p in manifest["papers"]}
    hold_ids = {r["paper_id"] for r in load_hold()}
    assert hold_ids == manifest_ids
