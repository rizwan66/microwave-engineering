"""
Example 1 — Basic load analysis on a 50 Ohm system.

Shows how to compute Gamma, VSWR, return loss, and visualize a load
on the Smith Chart together with its constant-VSWR circle.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import matplotlib.pyplot as plt
from src import analyze_load, draw_smith_chart, plot_point, plot_vswr_circle


def main():
    Z0 = 50.0
    loads = [
        (100 + 50j, "blue",  "Z_L = 100 + j50"),
        (25 - 75j,  "red",   "Z_L = 25 - j75"),
        (50 + 0j,   "green", "Z_L = 50 (matched)"),
    ]

    fig, ax = plt.subplots(figsize=(9, 9))
    draw_smith_chart(ax, z0=Z0, title="Example 1: Loads on 50 Ohm System")

    print(f"{'Load (Ohm)':<20} {'|Gamma|':>8} {'VSWR':>8} {'RL (dB)':>9} "
          f"{'ML (dB)':>9}")
    print("-" * 58)
    for z, color, label in loads:
        state = analyze_load(z, Z0)
        plot_point(ax, z, Z0, label=label, color=color)
        plot_vswr_circle(ax, z, Z0, color=color)
        print(f"{str(z):<20} {abs(state.gamma):>8.3f} "
              f"{state.vswr:>8.2f} {state.return_loss_db:>9.2f} "
              f"{state.mismatch_loss_db:>9.3f}")

    plt.tight_layout()
    out = Path(__file__).parent.parent / "outputs" / "example1_basic_loads.png"
    plt.savefig(out, dpi=130, bbox_inches="tight")
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
