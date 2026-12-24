import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from run_a4_4_hy5c import answered, span_recall


def test_span_recall_threshold():
    assert span_recall("the model uses attention heads", "attention heads") == 1.0
    assert answered("attention only", ["attention heads mechanism"]) == 0
    assert answered("attention heads mechanism shown", ["attention heads mechanism"]) == 1
