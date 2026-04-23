"""
Example 3 — L-section impedance matching.

Design an L-section to match a load at a given frequency, then sweep
frequency to see the bandwidth behavior.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from src import lsection_match, reflection_coefficient, return_loss_db


def network_input_impedance(z_load: complex, B: float, X: float,
                             topology: str, freq_ratio: float) -> complex:
    """
    Compute the input impedance of the matched network at a frequency that
    is freq_ratio x the design frequency. B and X scale linearly with omega
    for ideal L/C elements:
        L -> jX scales as freq_ratio
        C -> jX scales as 1/freq_ratio
    We encoded signs so: X>0 means inductor, X<0 means capacitor.
    Same logic for B: B>0 shunt capacitor (scales with freq), B<0 shunt inductor.
    """
    # Scale series reactance X with frequency
    if X >= 0:   # inductor
        X_scaled = X * freq_ratio
    else:        # capacitor
        X_scaled = X / freq_ratio

    if B >= 0:   # shunt capacitor
        B_scaled = B * freq_ratio
    else:        # shunt inductor
        B_scaled = B / freq_ratio

    if topology == "load_inside_unit_circle":
        # Series element next to load, shunt next to source
        z_after_series = z_load + 1j * X_scaled
        y_after_series = 1 / z_after_series
        y_in = y_after_series + 1j * B_scaled
        return 1 / y_in
    else:
        # "load_outside_unit_circle": shunt next to load, series next to source
        y_load = 1 / z_load
        y_after_shunt = y_load + 1j * B_scaled
        z_after_shunt = 1 / y_after_shunt
        return z_after_shunt + 1j * X_scaled


def main():
    Z0 = 50.0
    f0 = 1e9                   # 1 GHz design frequency
    Z_load = 25 - 40j          # a reactive, low-resistance load

    sols = lsection_match(Z_load, Z0, f0)
    print(f"Load: {Z_load} Ohm at f = {f0/1e9:.2f} GHz\n")
    print(f"Found {len(sols)} L-section solution(s):\n")
    for i, s in enumerate(sols, 1):
        print(f"--- Solution {i} ---")
        print(f"  Topology        : {s.topology}")
        print(f"  Series element  : {s.series_component:9s} "
              f"X = {s.X:+8.2f} Ohm  "
              f"-> {_fmt_component(s.series_component, s.series_value)}")
        print(f"  Shunt  element  : {s.shunt_component:9s} "
              f"B = {s.B:+8.4f} S    "
              f"-> {_fmt_component(s.shunt_component, s.shunt_value)}\n")

    # Plot the bandwidth (return loss vs frequency)
    freq_ratios = np.linspace(0.5, 1.5, 401)
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#2563eb", "#dc2626"]

    for i, sol in enumerate(sols):
        rls = []
        for fr in freq_ratios:
            z_in = network_input_impedance(Z_load, sol.B, sol.X,
                                           sol.topology, fr)
            g = reflection_coefficient(z_in, Z0)
            rls.append(return_loss_db(g))
        ax.plot(freq_ratios * f0 / 1e9, rls,
                color=colors[i % 2], lw=2,
                label=f"Solution {i+1}: shunt {sol.shunt_component}, "
                      f"series {sol.series_component}")

    ax.axhline(10, color="gray", ls=":", lw=1, label="RL = 10 dB")
    ax.axhline(20, color="green", ls=":", lw=1, label="RL = 20 dB")
    ax.axvline(f0 / 1e9, color="black", ls="--", lw=1, alpha=0.5)
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("Return Loss (dB)")
    ax.set_title(f"L-Section Matching Bandwidth  "
                 f"(Z_L = {Z_load} Ohm at {f0/1e9:.1f} GHz)")
    ax.set_ylim(0, 60)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=9)

    plt.tight_layout()
    out = Path(__file__).parent.parent / "outputs" / "example3_lsection_bandwidth.png"
    plt.savefig(out, dpi=130, bbox_inches="tight")
    print(f"Saved: {out}")


def _fmt_component(kind: str, value: float) -> str:
    if kind == "inductor":
        if value >= 1e-6:
            return f"L = {value*1e6:.2f} uH"
        return f"L = {value*1e9:.2f} nH"
    else:
        if value >= 1e-9:
            return f"C = {value*1e12:.2f} pF"
        return f"C = {value*1e15:.2f} fF"


if __name__ == "__main__":
    main()
