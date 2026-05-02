"""Data model for SOC 2 control inventory."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

VALID_STATUS = {"implemented", "partial", "planned", "not_applicable", "missing"}

# Weight per control category for readiness scoring. Higher = more impactful gap.
CATEGORY_WEIGHT = {
    "CC1": 1.0,    # Control environment
    "CC2": 1.0,    # Communication
    "CC3": 1.0,    # Risk assessment
    "CC4": 1.0,    # Monitoring
    "CC5": 1.0,    # Control activities
    "CC6": 1.5,    # Logical access — highest-impact for software companies
    "CC7": 1.5,    # System operations / monitoring
    "CC8": 1.2,    # Change management
    "CC9": 1.0,    # Risk mitigation
    "A1": 1.0,     # Availability
    "C1": 1.2,     # Confidentiality
    "PI1": 1.0,    # Processing integrity
    "P": 1.0,      # Privacy
}


@dataclass
class Control:
    id: str
    category: str = ""
    title: str = ""
    status: str = "missing"
    owner: str = ""
    evidence: str = ""
    last_review: str = ""
    notes: str = ""

    def validate(self) -> list[str]:
        errs: list[str] = []
        if not self.id:
            errs.append("control: id is required")
        if self.status not in VALID_STATUS:
            errs.append(f"{self.id}: invalid status '{self.status}'")
        return errs

    @property
    def weight(self) -> float:
        # Take the prefix before the first dot or digit-separator.
        # CC6.1 -> CC6, A1.1 -> A1, P3 -> P
        prefix = self.id.split(".")[0]
        return CATEGORY_WEIGHT.get(prefix, 1.0)


@dataclass
class ControlInventory:
    controls: list[Control] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ControlInventory":
        return cls(controls=[Control(**c) for c in data.get("controls", [])])

    def validate(self) -> list[str]:
        errs: list[str] = []
        seen: set[str] = set()
        for c in self.controls:
            errs.extend(c.validate())
            if c.id in seen:
                errs.append(f"duplicate control id: {c.id}")
            seen.add(c.id)
        return errs

    # --- summary helpers ---

    def by_status(self) -> dict[str, int]:
        out = {s: 0 for s in VALID_STATUS}
        for c in self.controls:
            out[c.status] += 1
        return out

    def readiness_percent(self) -> int:
        """Weighted percentage. 'partial' counts half. NA excluded from denom."""
        total_weight = 0.0
        achieved = 0.0
        for c in self.controls:
            if c.status == "not_applicable":
                continue
            total_weight += c.weight
            if c.status == "implemented":
                achieved += c.weight
            elif c.status == "partial":
                achieved += c.weight * 0.5
        if total_weight == 0:
            return 0
        return round(100 * achieved / total_weight)

    def top_gaps(self, n: int = 5) -> list[Control]:
        """Highest-weighted missing or partial controls."""
        gaps = [c for c in self.controls if c.status in ("missing", "partial")]
        gaps.sort(key=lambda c: (-c.weight, c.id))
        return gaps[:n]

    def by_category(self) -> dict[str, list[Control]]:
        out: dict[str, list[Control]] = {}
        for c in self.controls:
            out.setdefault(c.category or "Uncategorized", []).append(c)
        return out
