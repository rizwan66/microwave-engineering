"""
Example 2 — Transmission-line rotation on the Smith Chart.

Walking along a lossless line from the load toward the generator traces
a clockwise arc at constant |Gamma|. One full rotation = lambda/2.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import matplotlib.pyplot as plt
from src import (draw_smith_chart, plot_point, plot_vswr_circle,
                 plot_line_trajectory, impedance_at_distance, analyze_load)


def main():
    Z0 = 50.0
    Z_load = 100 + 80j

    fig, ax = plt.subplots(figsize=(9, 9))
    draw_smith_chart(ax, Z0, title="Example 2: Moving Along a Lossless Line")

    # Plot load
    plot_point(ax, Z_load, Z0, label=f"Load = {Z_load}", color="red")
    plot_vswr_circle(ax, Z_load, Z0, color="red")

    # Trace the line for 0.25 wavelengths (half-way around chart)
    plot_line_trajectory(ax, Z_load, Z0, 0.25, color="purple")

    # Input impedance at a few distances
    print(f"Load: {Z_load} Ohm,  Z0: {Z0} Ohm\n")
    print(f"{'d (lambda)':>12} {'Z_in (Ohm)':>30}")
    print("-" * 45)
    for d in [0.00, 0.05, 0.10, 0.125, 0.20, 0.25]:
        z_in = impedance_at_distance(Z_load, Z0, d)
        print(f"{d:>12.3f} {str(complex(round(z_in.real,2), round(z_in.imag,2))):>30}")

    # Mark the quarter-wavelength point (diametrically opposite on chart)
    z_quarter = impedance_at_distance(Z_load, Z0, 0.25)
    plot_point(ax, z_quarter, Z0,
               label=f"At lambda/4: {z_quarter.real:.1f}{z_quarter.imag:+.1f}j",
               color="purple", marker="s")

    plt.tight_layout()
    out = Path(__file__).parent.parent / "outputs" / "example2_line_rotation.png"
    plt.savefig(out, dpi=130, bbox_inches="tight")
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
