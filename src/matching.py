"""
Impedance Matching Networks
===========================

Three classic matching techniques implemented here:

1. L-section (two lumped reactive elements) — narrowband, simplest
2. Quarter-wave transformer — matches real loads via Z_match = sqrt(Z0 * RL)
3. Single-stub tuner (shunt, short-circuited) — adjustable, distributed

All assume lossless elements.
"""

from __future__ import annotations
import numpy as np
from dataclasses import dataclass
from .smith_chart import reflection_coefficient, impedance_at_distance


# ---------------------------------------------------------------------------
# L-section matching
# ---------------------------------------------------------------------------

@dataclass
class LSectionSolution:
    topology: str       # "load_in_unit_circle" or "load_outside_unit_circle"
    # Shunt element (susceptance B) and series element (reactance X)
    B: float
    X: float
    # Human-readable interpretation
    shunt_component: str      # "capacitor" or "inductor"
    series_component: str     # "capacitor" or "inductor"
    shunt_value: float        # Farads or Henries (at given freq)
    series_value: float
    frequency_hz: float
    z0: float


def lsection_match(z_load: complex, z0: float = 50.0,
                   frequency_hz: float = 1e9) -> list[LSectionSolution]:
    """
    Design an L-section matching network to match z_load to z0.

    Topology depends on whether the load sits inside or outside the
    1+jx circle on the Smith Chart (i.e. whether Re(z_norm) > 1).

    Returns up to 2 valid solutions (the L-section typically has two).
    """
    zl = z_load / z0
    RL = zl.real
    XL = zl.imag
    omega = 2 * np.pi * frequency_hz
    solutions: list[LSectionSolution] = []

    if RL > 1:
        # Load resistance greater than Z0 (load is outside the 1+jx circle).
        # Topology: shunt element directly across the load, then series element
        # toward the source.
        # Derivation via admittance:
        #   1) Add shunt susceptance jB across the load so that the resulting
        #      impedance has real part = Z0.
        #   2) Cancel the residual reactance with series X.
        solutions = _lsection_rl_greater_than_1(z_load, z0, omega, frequency_hz)
    else:
        # RL < 1: series element next to load, shunt element toward source.
        solutions = _lsection_rl_less_than_1(zl, z0, omega, frequency_hz)

    return solutions


def _lsection_rl_greater_than_1(z_load: complex, z0: float, omega: float,
                                 freq_hz: float) -> list[LSectionSolution]:
    """
    L-section for Re(Z_L) > Z0. Shunt element next to load, series next to source.
    Y_load = 1/Z_load = G_L + j*B_L. After adding shunt susceptance jB:
        Y_total = G_L + j*(B_L + B)
        Z_total = 1/Y_total
    We want Re(Z_total) = Z0, so:
        G_L / (G_L^2 + (B_L + B)^2) = Z0
        => (B_L + B)^2 = G_L/Z0 - G_L^2
    For a physical solution, G_L/Z0 - G_L^2 >= 0, which holds iff Re(Z_L) >= Z0.
    """
    y_load = 1 / z_load
    G_L = y_load.real
    B_L = y_load.imag
    solutions: list[LSectionSolution] = []
    inside = G_L / z0 - G_L ** 2
    if inside < 0:
        return solutions
    root = np.sqrt(inside)
    for sign in (+1, -1):
        B = sign * root - B_L                          # shunt susceptance (S)
        # Impedance after shunt:
        Y_after = complex(G_L, B_L + B)
        Z_after = 1 / Y_after
        # Series reactance cancels residual imaginary part
        X = -Z_after.imag                              # series reactance (Ohms)
        solutions.append(_build_solution("load_outside_unit_circle",
                                         B, X, omega, z0, freq_hz))
    return solutions


def _lsection_rl_less_than_1(zl_norm: complex, z0: float, omega: float,
                              freq_hz: float) -> list[LSectionSolution]:
    """
    L-section for Re(zL/Z0) < 1. Series element next to load, shunt next to source.
    Following Pozar Ch. 5:
        X = +/- sqrt(RL*(Z0 - RL) - RL^2 * ... )  -- we use the admittance form below.
    We instead solve via admittance for clarity:
        1) Add series reactance jX to the load so that Re(1/(zL+jX/Z0)) = 1
        2) Add shunt susceptance jB to cancel the residual imaginary admittance.
    """
    RL = zl_norm.real * z0
    XL = zl_norm.imag * z0
    solutions: list[LSectionSolution] = []
    inside = RL * (z0 - RL)
    if inside < 0:
        return solutions
    root = np.sqrt(inside)
    for sign in (+1, -1):
        X = sign * root - XL                       # series reactance (Ohms)
        # Admittance after adding X:
        Z_after = complex(RL, XL + X)
        Y_after = 1 / Z_after
        # We want total admittance = 1/Z0 + j*0 -> shunt B = -Im(Y_after)
        B = -Y_after.imag                          # shunt susceptance (S)
        solutions.append(_build_solution("load_inside_unit_circle",
                                         B, X, omega, z0, freq_hz))
    return solutions


def _build_solution(topology: str, B: float, X: float, omega: float,
                    z0: float, freq_hz: float) -> LSectionSolution:
    """Convert raw B, X into component types and values."""
    # Series element: X > 0 -> inductor (L = X/omega); X < 0 -> capacitor (C = -1/(omega*X))
    if X >= 0:
        series_component = "inductor"
        series_value = X / omega                   # Henries
    else:
        series_component = "capacitor"
        series_value = -1 / (omega * X)            # Farads

    # Shunt element: B > 0 -> capacitor (C = B/omega); B < 0 -> inductor (L = -1/(omega*B))
    if B >= 0:
        shunt_component = "capacitor"
        shunt_value = B / omega
    else:
        shunt_component = "inductor"
        shunt_value = -1 / (omega * B)

    return LSectionSolution(
        topology=topology,
        B=B, X=X,
        shunt_component=shunt_component,
        series_component=series_component,
        shunt_value=shunt_value,
        series_value=series_value,
        frequency_hz=freq_hz,
        z0=z0,
    )


# ---------------------------------------------------------------------------
# Quarter-wave transformer
# ---------------------------------------------------------------------------

@dataclass
class QuarterWaveSolution:
    z_match: float          # characteristic impedance of the quarter-wave section
    length_wavelengths: float  # = 0.25 by definition
    valid: bool
    note: str


def quarter_wave_match(z_load: complex, z0: float = 50.0) -> QuarterWaveSolution:
    """
    Design a quarter-wave transformer. Only works for purely real loads.
    Z_match = sqrt(Z0 * RL).
    """
    if abs(z_load.imag) > 1e-6:
        return QuarterWaveSolution(
            z_match=float("nan"),
            length_wavelengths=0.25,
            valid=False,
            note=("Load has reactive part. A quarter-wave transformer only "
                  "matches real loads directly. First add a line length to "
                  "rotate the load onto the real axis."),
        )
    RL = z_load.real
    if RL <= 0:
        return QuarterWaveSolution(np.nan, 0.25, False, "Non-physical load")
    return QuarterWaveSolution(
        z_match=np.sqrt(z0 * RL),
        length_wavelengths=0.25,
        valid=True,
        note=f"Use a lambda/4 section with Z = {np.sqrt(z0 * RL):.2f} Ohm.",
    )


# ---------------------------------------------------------------------------
# Single shunt short-circuit stub
# ---------------------------------------------------------------------------

@dataclass
class StubSolution:
    d_wavelengths: float    # distance from load to stub
    l_wavelengths: float    # length of short-circuited stub
    y_at_d: complex         # normalized admittance at stub location


def single_stub_match(z_load: complex, z0: float = 50.0) -> list[StubSolution]:
    """
    Short-circuited shunt stub.

    Procedure:
        1) Find distances d where the normalized admittance has real part = 1.
        2) At each d, cancel the residual susceptance with a short-circuit
           stub whose input admittance equals -j*B.
    """
    y_load = 1 / (z_load / z0)   # normalized load admittance
    # Sweep d to find where Re(y(d)) == 1
    d_sweep = np.linspace(0, 0.5, 5001)   # one trip around Smith chart
    solutions: list[StubSolution] = []
    g_minus_one_prev = None
    for d in d_sweep:
        z_d = impedance_at_distance(z_load, z0, d) / z0
        y_d = 1 / z_d
        g_minus_one = y_d.real - 1
        if g_minus_one_prev is not None and g_minus_one_prev * g_minus_one < 0:
            # Crossing detected. Linear-interpolate for precision.
            d_cross = d - (d - (d - d_sweep[1] + d_sweep[0])) * (
                g_minus_one / (g_minus_one - g_minus_one_prev)
            )
            y_cross = 1 / (impedance_at_distance(z_load, z0, d_cross) / z0)
            B = y_cross.imag
            # Short-circuited stub input admittance: Y_stub = -j*cot(beta*l)
            # We need Y_stub = -j*B (so total susceptance = 0).
            # -cot(beta*l) = -B  =>  cot(beta*l) = B  =>  beta*l = arccot(B)
            beta_l = np.arctan(1 / B) if B != 0 else np.pi / 2
            if beta_l < 0:
                beta_l += np.pi
            l_wl = beta_l / (2 * np.pi)
            solutions.append(StubSolution(
                d_wavelengths=d_cross,
                l_wavelengths=l_wl,
                y_at_d=y_cross,
            ))
            if len(solutions) >= 2:
                break
        g_minus_one_prev = g_minus_one
    return solutions
