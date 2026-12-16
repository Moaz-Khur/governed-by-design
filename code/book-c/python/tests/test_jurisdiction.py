from decimal import Decimal

import pytest
import yaml

from governance.jurisdiction import DEFAULT_CONFIG_DIR, JurisdictionProfile, load_jurisdiction


def test_uk_profile_loads(uk):
    assert uk.id == "uk"
    assert uk.currency == "GBP"
    assert uk.human_review_threshold == Decimal("10000")
    assert uk.retention["aml_records_years"] == 5
    assert "UK_NI_NUMBER" in uk.pii_entities


def test_unknown_segment_falls_back_to_default(uk):
    assert uk.limits_for("no-such-segment") == uk.payment_limits["default"]
    assert uk.limits_for(None) == uk.payment_limits["default"]


def test_region_check(uk):
    assert uk.region_allowed("uksouth")
    assert not uk.region_allowed("us-east-1")


def test_another_jurisdiction_is_just_another_file(tmp_path):
    raw = yaml.safe_load((DEFAULT_CONFIG_DIR / "uk.yaml").read_text())
    j = raw["jurisdiction"]
    j.update(id="xx", name="Example", currency="EUR")
    j["human_review"]["payment_amount_threshold"] = 5000
    j["data_residency"]["allowed_regions"] = ["eu-central-1"]
    (tmp_path / "xx.yaml").write_text(yaml.safe_dump(raw))

    xx = load_jurisdiction("xx", config_dir=tmp_path)
    assert xx.currency == "EUR"
    assert xx.human_review_threshold == Decimal("5000")
    assert xx.region_allowed("eu-central-1") and not xx.region_allowed("uksouth")


def test_missing_default_segment_rejected():
    raw = yaml.safe_load((DEFAULT_CONFIG_DIR / "uk.yaml").read_text())
    del raw["jurisdiction"]["payment_limits"]["segments"]["default"]
    with pytest.raises(ValueError):
        JurisdictionProfile.from_dict(raw)


def test_missing_profile_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_jurisdiction("nowhere", config_dir=tmp_path)
