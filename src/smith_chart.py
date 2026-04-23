"""
Smith Chart Core Mathematics
============================

The Smith Chart is a graphical tool in microwave engineering that maps the
complex reflection coefficient Gamma onto the normalized impedance plane.

Key relationships:
    Gamma = (ZL - Z0) / (ZL + Z0)         # Reflection coefficient
    z = ZL / Z0                           # Normalized impedance
    z = (1 + Gamma) / (1 - Gamma)         # Inverse mapping
    VSWR = (1 + |Gamma|) / (1 - |Gamma|)  # Standing wave ratio
    RL = -20*log10(|Gamma|)               # Return loss in dB
"""

from __future__ import annotations
import numpy as np
from dataclasses import dataclass


@dataclass
class TransmissionLineState:
    """Snapshot of a point on a transmission line."""
    z_load: complex         # actual load impedance (Ohms)
    z0: float               # characteristic impedance (Ohms)
    z_norm: complex         # normalized impedance
    gamma: complex          # reflection coefficient
    vswr: float             # voltage standing wave ratio
    return_loss_db: float   # return loss (dB), positive number
    mismatch_loss_db: float # mismatch loss (dB)


def reflection_coefficient(z_load: complex, z0: float = 50.0) -> complex:
    """Compute the reflection coefficient Gamma from a load impedance."""
    return (z_load - z0) / (z_load + z0)


def impedance_from_gamma(gamma: complex, z0: float = 50.0) -> complex:
    """Recover load impedance from reflection coefficient."""
    # Guard against the open-circuit singularity
    if np.isclose(gamma, 1.0 + 0j):
        return complex(np.inf, 0)
    return z0 * (1 + gamma) / (1 - gamma)


def vswr(gamma: complex) -> float:
    """Voltage Standing Wave Ratio. VSWR=1 means perfect match."""
    mag = abs(gamma)
    if mag >= 1.0:
        return np.inf
    return (1 + mag) / (1 - mag)


def return_loss_db(gamma: complex) -> float:
    """Return loss in dB. Higher is better (more power delivered to load)."""
    mag = abs(gamma)
    if mag == 0:
        return np.inf
    return -20 * np.log10(mag)


def mismatch_loss_db(gamma: complex) -> float:
    """Power lost due to mismatch, in dB."""
    mag_sq = abs(gamma) ** 2
    if mag_sq >= 1.0:
        return np.inf
    return -10 * np.log10(1 - mag_sq)


def analyze_load(z_load: complex, z0: float = 50.0) -> TransmissionLineState:
    """Full diagnostic for a load on a transmission line."""
    gamma = reflection_coefficient(z_load, z0)
    return TransmissionLineState(
        z_load=z_load,
        z0=z0,
        z_norm=z_load / z0,
        gamma=gamma,
        vswr=vswr(gamma),
        return_loss_db=return_loss_db(gamma),
        mismatch_loss_db=mismatch_loss_db(gamma),
    )


# ---------------------------------------------------------------------------
# Transmission line transformations
# ---------------------------------------------------------------------------

def gamma_at_distance(gamma_load: complex, beta_d: float) -> complex:
    """
    Transform Gamma from load toward generator by electrical length beta*d.

    On a lossless line, magnitude stays constant and phase rotates by -2*beta*d.
    One full trip around the Smith Chart = half a wavelength (lambda/2).
    """
    return gamma_load * np.exp(-2j * beta_d)


def impedance_at_distance(z_load: complex, z0: float,
                          electrical_length_wavelengths: float) -> complex:
    """
    Input impedance looking into a lossless line of length d (in wavelengths)
    terminated by z_load. This is the classic transmission-line equation.
    """
    beta_d = 2 * np.pi * electrical_length_wavelengths
    tan_bd = np.tan(beta_d)
    numerator = z_load + 1j * z0 * tan_bd
    denominator = z0 + 1j * z_load * tan_bd
    return z0 * numerator / denominator


# ---------------------------------------------------------------------------
# Constant-resistance / constant-reactance circles on the Gamma plane
# ---------------------------------------------------------------------------

def constant_resistance_circle(r: float, n: int = 400) -> tuple[np.ndarray, np.ndarray]:
    """
    Circle of constant normalized resistance r on the Gamma plane.
    Center: (r/(1+r), 0), Radius: 1/(1+r).
    """
    center_x = r / (1 + r)
    radius = 1 / (1 + r)
    theta = np.linspace(0, 2 * np.pi, n)
    return center_x + radius * np.cos(theta), radius * np.sin(theta)


def constant_reactance_circle(x: float, n: int = 400) -> tuple[np.ndarray, np.ndarray]:
    """
    Arc of constant normalized reactance x. These are circles centered at
    (1, 1/x) with radius 1/|x|, clipped to |Gamma| <= 1.
    """
    if x == 0:
        # x=0 is the real axis
        t = np.linspace(-1, 1, n)
        return t, np.zeros_like(t)
    center_y = 1 / x
    radius = 1 / abs(x)
    theta = np.linspace(0, 2 * np.pi, n)
    xs = 1 + radius * np.cos(theta)
    ys = center_y + radius * np.sin(theta)
    # Clip to unit disk
    mask = xs ** 2 + ys ** 2 <= 1.0 + 1e-9
    return xs[mask], ys[mask]
