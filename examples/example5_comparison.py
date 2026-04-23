"""
Example 5 — Direct comparison of matching techniques.

Same load, three different matching strategies. Overlay the return-loss
curves to see the bandwidth / complexity trade-off.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from src import (lsection_match, single_stub_match,
                 reflection_coefficient, return_loss_db,
                 impedance_at_distance)
from examples.example3_lsection import network_input_impedance


def stub_input_impedance(z_load: complex, z0: float,
                         d_wl: float, l_wl: float,
                         freq_ratio: float) -> complex:
    """
    Input impedance of: main line (d) + short-circuit shunt stub (l), off design.

    Electrical length scales linearly with frequency: beta*d -> beta*d * freq_ratio.
    """
    d_scaled = d_wl * freq_ratio
    l_scaled = l_wl * freq_ratio
    # Impedance looking into main line just before the stub:
    z_at_d = impedance_at_distance(z_load, z0, d_scaled)
    # Short-circuit stub input impedance: Z_stub = j*Z0*tan(beta*l)
    beta_l = 2 * np.pi * l_scaled
    z_stub = 1j * z0 * np.tan(beta_l)
    # Stub is in shunt: admittances add
    y_total = 1 / z_at_d + 1 / z_stub
    return 1 / y_total


def qwave_input_impedance(z_load_real: float, z0: float,
                          z_match: float, freq_ratio: float) -> complex:
    """Lambda/4 transformer at off-design frequency."""
    beta_l = (np.pi / 2) * freq_ratio
    t = np.tan(beta_l)
    return z_match * (z_load_real + 1j * z_match * t) / \
           (z_match + 1j * z_load_real * t)


def main():
    Z0 = 50.0
    f0 = 1e9

    # Use a load that all three techniques can handle.
    # Quarter-wave needs a real load, so we pick R_L = 150 Ohm.
    # L-section and single stub work for any load.
    Z_load = 150 + 0j

    # L-section solutions
    ls_sols = lsection_match(Z_load, Z0, f0)
    # Stub solutions
    stub_sols = single_stub_match(Z_load, Z0)
    # Quarter-wave
    z_match_qw = np.sqrt(Z0 * Z_load.real)

    print(f"Load: {Z_load} Ohm  |  Z0 = {Z0} Ohm  |  f0 = {f0/1e9} GHz\n")
    print("Matching networks designed:")
    print(f"  - Quarter-wave:      Z_match = {z_match_qw:.2f} Ohm,  "
          f"length = lambda/4")
    for i, s in enumerate(ls_sols, 1):
        print(f"  - L-section #{i}:     shunt {s.shunt_component}, "
              f"series {s.series_component}")
    for i, s in enumerate(stub_sols, 1):
        print(f"  - Stub #{i}:         d = {s.d_wavelengths:.3f}lambda, "
              f"l = {s.l_wavelengths:.3f}lambda")
    print()

    # Sweep frequency and plot return loss for each
    freq_ratios = np.linspace(0.5, 1.5, 601)
    freqs_ghz = freq_ratios * f0 / 1e9

    fig, ax = plt.subplots(figsize=(11, 6.5))

    # Quarter-wave
    rls = [return_loss_db(reflection_coefficient(
        qwave_input_impedance(Z_load.real, Z0, z_match_qw, fr), Z0))
        for fr in freq_ratios]
    ax.plot(freqs_ghz, rls, lw=2.2, color="#0a7",
            label=f"Quarter-wave ({z_match_qw:.1f} Ohm line)")

    # L-section (use solution with better bandwidth)
    colors_ls = ["#2563eb", "#1e40af"]
    for i, sol in enumerate(ls_sols):
        rls = [return_loss_db(reflection_coefficient(
            network_input_impedance(Z_load, sol.B, sol.X, sol.topology, fr), Z0))
            for fr in freq_ratios]
        ax.plot(freqs_ghz, rls, lw=2.2, color=colors_ls[i % 2],
                label=f"L-section #{i+1} ({sol.shunt_component[:3]} shunt, "
                      f"{sol.series_component[:3]} series)")

    # Single stub
    colors_st = ["#dc2626", "#991b1b"]
    for i, sol in enumerate(stub_sols):
        rls = [return_loss_db(reflection_coefficient(
            stub_input_impedance(Z_load, Z0,
                                 sol.d_wavelengths, sol.l_wavelengths, fr), Z0))
            for fr in freq_ratios]
        ax.plot(freqs_ghz, rls, lw=2.2, color=colors_st[i % 2], ls="--",
                label=f"Stub #{i+1} (d={sol.d_wavelengths:.3f}lambda, "
                      f"l={sol.l_wavelengths:.3f}lambda)")

    ax.axhline(10, color="gray", ls=":", lw=1)
    ax.axhline(20, color="green", ls=":", lw=1, alpha=0.6)
    ax.axvline(f0 / 1e9, color="black", ls="--", lw=1, alpha=0.4)
    ax.text(f0/1e9, 58, " design freq", fontsize=9, color="#555", va="top")
    ax.text(1.5, 10.5, "RL = 10 dB", fontsize=9, color="gray", ha="right")
    ax.text(1.5, 20.5, "RL = 20 dB", fontsize=9, color="green", ha="right")

    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("Return Loss (dB)  —  higher is better")
    ax.set_title(f"Matching Technique Comparison  "
                 f"(Z_L = {Z_load.real:.0f} Ohm, design at {f0/1e9:.1f} GHz)")
    ax.set_ylim(0, 60)
    ax.set_xlim(freqs_ghz[0], freqs_ghz[-1])
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=8.5, framealpha=0.95)

    plt.tight_layout()
    out = Path(__file__).parent.parent / "outputs" / "example5_comparison.png"
    plt.savefig(out, dpi=130, bbox_inches="tight")
    print(f"Saved: {out}")

    # Compute 10 dB bandwidth for each
    print("\n10 dB Return-Loss Bandwidth (as fraction of f0):")
    print("-" * 55)

    def bw_at_rl(rl_curve, threshold=10.0):
        above = np.asarray(rl_curve) >= threshold
        if not above.any():
            return 0.0
        idx = np.where(above)[0]
        return (freq_ratios[idx[-1]] - freq_ratios[idx[0]])

    rls_qw = [return_loss_db(reflection_coefficient(
        qwave_input_impedance(Z_load.real, Z0, z_match_qw, fr), Z0))
        for fr in freq_ratios]
    print(f"  Quarter-wave              : {bw_at_rl(rls_qw)*100:.1f}%")
    for i, sol in enumerate(ls_sols, 1):
        rls = [return_loss_db(reflection_coefficient(
            network_input_impedance(Z_load, sol.B, sol.X, sol.topology, fr), Z0))
            for fr in freq_ratios]
        print(f"  L-section #{i}              : {bw_at_rl(rls)*100:.1f}%")
    for i, sol in enumerate(stub_sols, 1):
        rls = [return_loss_db(reflection_coefficient(
            stub_input_impedance(Z_load, Z0,
                                 sol.d_wavelengths, sol.l_wavelengths, fr), Z0))
            for fr in freq_ratios]
        print(f"  Single stub #{i}           : {bw_at_rl(rls)*100:.1f}%")


if __name__ == "__main__":
    main()
