"""
Jurisdiction profiles: rules that differ by jurisdiction, loaded as configuration.
Reference: Implementation & Operations, IMP-5, IMP-9, IMP-10, IMP-21

The values live in code/implementation/config/jurisdictions/<id>.yaml. The UK file is
the worked example. Code reads the profile; it never hard-codes a threshold,
retention period or residency region.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG_DIR = Path(__file__).resolve().parents[2] / "config" / "jurisdictions"


@dataclass(frozen=True)
class SegmentLimits:
    single: Decimal
    daily: Decimal


@dataclass(frozen=True)
class JurisdictionProfile:
    """Typed view over a jurisdiction YAML file."""

    id: str
    name: str
    currency: str
    allowed_regions: tuple[str, ...]
    allow_inference_outside_region: bool
    retention: dict[str, Any]
    human_review_threshold: Decimal
    step_up_auth_threshold: Decimal
    new_payee_requires_confirmation: bool
    significant_decision_requires_human: bool
    payment_limits: dict[str, SegmentLimits]
    max_message_chars: int
    max_requests_per_minute: int
    pii_entities: tuple[str, ...]
    contact: dict[str, str] = field(default_factory=dict)

    def limits_for(self, segment: str | None) -> SegmentLimits:
        """Payment limits for a customer segment, falling back to 'default'."""
        if segment and segment in self.payment_limits:
            return self.payment_limits[segment]
        return self.payment_limits["default"]

    def region_allowed(self, region: str) -> bool:
        return region in self.allowed_regions

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> JurisdictionProfile:
        j = raw["jurisdiction"] if "jurisdiction" in raw else raw
        residency = j["data_residency"]
        review = j["human_review"]
        limits = {
            name: SegmentLimits(Decimal(str(v["single"])), Decimal(str(v["daily"])))
            for name, v in j["payment_limits"]["segments"].items()
        }
        if "default" not in limits:
            raise ValueError("payment_limits must define a 'default' segment")
        return cls(
            id=j["id"],
            name=j["name"],
            currency=j["currency"],
            allowed_regions=tuple(residency.get("allowed_regions", [])),
            allow_inference_outside_region=bool(
                residency.get("allow_model_inference_outside_region", False)
            ),
            retention=dict(j.get("retention", {})),
            human_review_threshold=Decimal(str(review["payment_amount_threshold"])),
            step_up_auth_threshold=Decimal(str(review["step_up_auth_threshold"])),
            new_payee_requires_confirmation=bool(review.get("new_payee_requires_confirmation", True)),
            significant_decision_requires_human=bool(
                review.get("significant_decision_requires_human", True)
            ),
            payment_limits=limits,
            max_message_chars=int(j["input_limits"]["max_message_chars"]),
            max_requests_per_minute=int(j["input_limits"]["max_requests_per_minute"]),
            pii_entities=tuple(j.get("pii_entities", [])),
            contact=dict(j.get("contact", {})),
        )


def load_jurisdiction(
    jurisdiction_id: str | None = None,
    config_dir: str | os.PathLike[str] | None = None,
) -> JurisdictionProfile:
    """Load a profile by id (default: $JURISDICTION or 'uk')."""
    jurisdiction_id = jurisdiction_id or os.getenv("JURISDICTION", "uk")
    directory = Path(config_dir or os.getenv("JURISDICTION_CONFIG_DIR", DEFAULT_CONFIG_DIR))
    path = directory / f"{jurisdiction_id}.yaml"
    if not path.is_file():
        raise FileNotFoundError(f"No jurisdiction profile at {path}")
    with path.open(encoding="utf-8") as fh:
        return JurisdictionProfile.from_dict(yaml.safe_load(fh))
