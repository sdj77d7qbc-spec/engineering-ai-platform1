"""Reinforced-concrete beam flexural design (ACI 318, simplified).

NOTE: Simplified single-layer tension steel, rectangular section, no compression
steel. For preliminary use only — verify against ACI 318 by a licensed engineer.
"""
from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field


class BeamFlexureInput(BaseModel):
    b: float = Field(..., gt=0, description="Section width (mm)")
    d: float = Field(..., gt=0, description="Effective depth (mm)")
    fc: float = Field(..., gt=0, description="Concrete strength f'c (MPa)")
    fy: float = Field(..., gt=0, description="Steel yield strength fy (MPa)")
    as_provided: float = Field(..., gt=0, description="Tension steel area As (mm^2)")
    mu: float = Field(..., ge=0, description="Factored moment Mu (kN·m)")
    phi: float = Field(0.9, gt=0, le=1, description="Strength reduction factor")


@dataclass
class BeamFlexureResult:
    phi_mn: float  # kN·m
    a: float       # mm, depth of stress block
    adequate: bool


def design_beam_flexure(i: BeamFlexureInput) -> BeamFlexureResult:
    """Return design flexural strength φMn and adequacy vs Mu."""
    # Depth of equivalent rectangular stress block (mm)
    a = (i.as_provided * i.fy) / (0.85 * i.fc * i.b)
    # Nominal moment (N·mm) -> kN·m
    mn = i.as_provided * i.fy * (i.d - a / 2.0) / 1e6
    phi_mn = i.phi * mn
    return BeamFlexureResult(phi_mn=phi_mn, a=a, adequate=phi_mn >= i.mu)
