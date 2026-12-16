"""Guards that deployment copies of the jurisdiction profile match the source."""

from pathlib import Path

CODE_ROOT = Path(__file__).resolve().parents[2]


def test_kubernetes_uk_overlay_profile_matches_source():
    source = (CODE_ROOT / "config" / "jurisdictions" / "uk.yaml").read_text()
    overlay = (CODE_ROOT / "kubernetes" / "overlays" / "uk" / "uk.yaml").read_text()
    assert overlay == source, "copy config/jurisdictions/uk.yaml to kubernetes/overlays/uk/uk.yaml"
