"""Shallow-foundation ultimate bearing capacity (Terzaghi, simplified)."""
from __future__ import annotations

import math


def terzaghi_qult(
    c: float, q: float, gamma: float, b: float, nc: float, nq: float, ngamma: float
) -> float:
    """Ultimate bearing capacity q_ult of a strip footing (kPa).

    q_ult = c·Nc + q·Nq + 0.5·γ·B·Nγ
    """
    return c * nc + q * nq + 0.5 * gamma * b * ngamma


def bearing_factors_phi(phi_deg: float) -> tuple[float, float, float]:
    """Return (Nq, Nc, Nγ) bearing-capacity factors for friction angle φ (degrees)."""
    phi = math.radians(phi_deg)
    nq = math.exp(math.pi * math.tan(phi)) * math.tan(math.radians(45) + phi / 2) ** 2
    nc = (nq - 1) / math.tan(phi) if phi_deg != 0 else 5.14
    ngamma = 2 * (nq + 1) * math.tan(phi)
    return nq, nc, ngamma
