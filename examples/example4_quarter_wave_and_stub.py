"""
Example 4 — Quarter-wave transformer and single shunt-stub tuner.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from src import (quarter_wave_match, single_stub_match,
                 draw_smith_chart, plot_point, plot_vswr_circle,
                 plot_line_trajectory, impedance_at_distance,
                 reflection_coefficient, return_loss_db)


def main():
    Z0 = 50.0

    # --- Quarter-wave transformer for a real load ---
    Z_real = 150.0 + 0j
    qw = quarter_wave_match(Z_real, Z0)
    print("Quarter-wave transformer")
    print("-" * 40)
    print(f"  Load     : {Z_real} Ohm")
    print(f"  Z_match  : {qw.z_match:.2f} Ohm")
    print(f"  Length   : lambda/{1/qw.length_wavelengths:.0f}")
    print(f"  {qw.note}\n")

    # --- Single stub (short-circuited shunt) for a complex load ---
    Z_complex = 60 - 80j
    stubs = single_stub_match(Z_complex, Z0)
    print("Single shunt stub tuner")
    print("-" * 40)
    print(f"  Load     : {Z_complex} Ohm")
    for i, s in enumerate(stubs, 1):
        print(f"  Solution {i}: d = {s.d_wavelengths:.4f} lambda, "
              f"l = {s.l_wavelengths:.4f} lambda  "
              f"(y_at_d = {s.y_at_d.real:.3f}{s.y_at_d.imag:+.3f}j)")

    # --- Visualize stub matching on the Smith Chart ---
    fig, ax = plt.subplots(figsize=(9, 9))
    draw_smith_chart(ax, Z0, title="Example 4: Single Stub Matching")
    plot_point(ax, Z_complex, Z0, label=f"Load {Z_complex}", color="red")
    plot_vswr_circle(ax, Z_complex, Z0, color="red")

    if stubs:
        s = stubs[0]
        # Trajectory from load up to distance d
        plot_line_trajectory(ax, Z_complex, Z0, s.d_wavelengths,
                             color="purple", n=200)
        z_at_d = impedance_at_distance(Z_complex, Z0, s.d_wavelengths)
        plot_point(ax, z_at_d, Z0,
                   label=f"At d = {s.d_wavelengths:.3f}lambda",
                   color="purple", marker="s")
        # After adding the stub we land at Z0 (center of chart)
        plot_point(ax, Z0 + 0j, Z0,
                   label="After stub (matched)", color="green", marker="*")

    plt.tight_layout()
    out = Path(__file__).parent.parent / "outputs" / "example4_stub_match.png"
    plt.savefig(out, dpi=130, bbox_inches="tight")
    print(f"\nSaved: {out}")

    # --- Compare quarter-wave bandwidth to ideal match ---
    freq_ratios = np.linspace(0.5, 1.5, 401)
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    # Quarter-wave line at a different frequency:
    # Z_in = Z_match * (Z_L + jZ_match*tan(beta*l)) / (Z_match + jZ_L*tan(beta*l))
    # At design freq beta*l = pi/2. Off-frequency: beta*l = (pi/2)*freq_ratio.
    rls = []
    for fr in freq_ratios:
        bl = (np.pi / 2) * fr
        t = np.tan(bl)
        z_in = qw.z_match * (Z_real + 1j * qw.z_match * t) / \
               (qw.z_match + 1j * Z_real * t)
        g = reflection_coefficient(z_in, Z0)
        rls.append(return_loss_db(g))
    ax2.plot(freq_ratios, rls, lw=2, color="#0a7", label="Quarter-wave match")
    ax2.axhline(10, color="gray", ls=":", lw=1, label="RL = 10 dB")
    ax2.axhline(20, color="green", ls=":", lw=1, label="RL = 20 dB")
    ax2.axvline(1.0, color="black", ls="--", lw=1, alpha=0.5, label="Design freq")
    ax2.set_xlabel("Frequency / Design frequency")
    ax2.set_ylabel("Return Loss (dB)")
    ax2.set_title(f"Quarter-Wave Transformer Bandwidth (Z_L = {Z_real.real:.0f} Ohm)")
    ax2.set_ylim(0, 60)
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc="upper right", fontsize=9)
    plt.tight_layout()
    out2 = Path(__file__).parent.parent / "outputs" / "example4_qwave_bandwidth.png"
    plt.savefig(out2, dpi=130, bbox_inches="tight")
    print(f"Saved: {out2}")


if __name__ == "__main__":
    main()
