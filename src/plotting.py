"""
Smith Chart plotting utilities.
"""
from __future__ import annotations
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from .smith_chart import (
    constant_resistance_circle,
    constant_reactance_circle,
    reflection_coefficient,
    impedance_at_distance,
)


def draw_smith_chart(ax=None, z0: float = 50.0, title: str = "Smith Chart"):
    """Draw an empty Smith Chart. Returns the axis."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 8))

    # Unit circle (|Gamma| = 1 boundary)
    unit = Circle((0, 0), 1, fill=False, color="black", lw=1.5)
    ax.add_patch(unit)

    # Constant-resistance circles (r = 0, 0.2, 0.5, 1, 2, 5)
    for r in [0, 0.2, 0.5, 1, 2, 5]:
        xs, ys = constant_resistance_circle(r)
        ax.plot(xs, ys, color="#888", lw=0.6)
        if r > 0:
            # Label on the real axis
            x_label = (r - 1) / (r + 1)
            ax.text(x_label, -0.03, f"{r:g}", fontsize=8, color="#555",
                    ha="center", va="top")

    # Constant-reactance arcs (x = +/-0.2, +/-0.5, +/-1, +/-2, +/-5)
    for x in [0.2, 0.5, 1, 2, 5, -0.2, -0.5, -1, -2, -5]:
        xs, ys = constant_reactance_circle(x)
        if len(xs) > 0:
            ax.plot(xs, ys, color="#888", lw=0.6)

    # Horizontal axis (x = 0)
    ax.plot([-1, 1], [0, 0], color="#888", lw=0.6)

    # Key labels
    ax.text(-1.02, 0, "Short\n(0)", ha="right", va="center", fontsize=9, color="#333")
    ax.text(1.02, 0, "Open\n(inf)", ha="left", va="center", fontsize=9, color="#333")
    ax.text(0, 0, "Match\n(Z0)", ha="center", va="center", fontsize=8, color="#0a7",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#0a7", alpha=0.8))

    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-1.25, 1.25)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{title}  (Z0 = {z0:.0f} Ohm)", fontsize=12)
    return ax


def plot_point(ax, z_load: complex, z0: float = 50.0,
               label: str | None = None, color: str = "red", marker: str = "o"):
    """Place a load impedance point on the chart."""
    gamma = reflection_coefficient(z_load, z0)
    ax.plot(gamma.real, gamma.imag, marker=marker, color=color, markersize=10,
            markeredgecolor="black", zorder=5)
    if label is None:
        label = f"{z_load.real:.1f}{z_load.imag:+.1f}j"
    ax.annotate(label, xy=(gamma.real, gamma.imag),
                xytext=(gamma.real + 0.08, gamma.imag + 0.08),
                fontsize=10, color=color, fontweight="bold")
    return gamma


def plot_vswr_circle(ax, z_load: complex, z0: float = 50.0, color: str = "red"):
    """Draw the constant-|Gamma| circle (also the constant-VSWR circle)."""
    gamma = reflection_coefficient(z_load, z0)
    mag = abs(gamma)
    theta = np.linspace(0, 2 * np.pi, 400)
    ax.plot(mag * np.cos(theta), mag * np.sin(theta),
            color=color, ls="--", lw=1.2, alpha=0.7)


def plot_line_trajectory(ax, z_load: complex, z0: float,
                         length_wavelengths: float, color: str = "red",
                         n: int = 200):
    """
    Plot the arc traced on the Smith Chart as we move from the load
    toward the generator along a lossless line. It's a circular arc
    at constant |Gamma|, going clockwise.
    """
    ds = np.linspace(0, length_wavelengths, n)
    gammas = []
    for d in ds:
        z_in = impedance_at_distance(z_load, z0, d)
        gammas.append(reflection_coefficient(z_in, z0))
    gammas = np.array(gammas)
    ax.plot(gammas.real, gammas.imag, color=color, lw=2)
    # Arrow at the end showing direction
    if len(gammas) >= 2:
        ax.annotate("", xy=(gammas[-1].real, gammas[-1].imag),
                    xytext=(gammas[-2].real, gammas[-2].imag),
                    arrowprops=dict(arrowstyle="->", color=color, lw=2))
