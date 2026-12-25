"""Gravity / cantilever retaining-wall global stability checks (simplified)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class StabilityResult:
    fs_overturning: float
    fs_sliding: float
    ok_overturning: bool
    ok_sliding: bool


def check_stability(
    resisting_moment: float,
    overturning_moment: float,
    resisting_force: float,
    driving_force: float,
    fs_ot_min: float = 2.0,
    fs_sl_min: float = 1.5,
) -> StabilityResult:
    fs_ot = resisting_moment / overturning_moment if overturning_moment else float("inf")
    fs_sl = resisting_force / driving_force if driving_force else float("inf")
    return StabilityResult(fs_ot, fs_sl, fs_ot >= fs_ot_min, fs_sl >= fs_sl_min)
