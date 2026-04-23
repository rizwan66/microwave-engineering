# Microwave Engineering: Smith Chart & Impedance Matching

A hands-on Python project for building intuition about microwave transmission
lines, reflection, and impedance matching. Every formula is implemented from
first principles — no hidden scikit-rf calls — so you can trace every step.

## What's inside

```
src/
  smith_chart.py   Core math: Gamma, VSWR, return loss, line transforms
  matching.py      L-section, quarter-wave, single-stub matching
  plotting.py      Draw the Smith Chart and overlay trajectories
examples/
  example1_basic_analysis.py         Gamma, VSWR, return loss on a chart
  example2_line_rotation.py          Walking a lossless line -> clockwise arc
  example3_lsection.py               L-section design + bandwidth sweep
  example4_quarter_wave_and_stub.py  lambda/4 transformer and shunt stub
  example5_comparison.py             All three techniques on one plot
outputs/           Plots land here after running the examples
```

## Running an example

```bash
cd microwave_engineering
python examples/example1_basic_analysis.py
```

## Key concepts implemented

**Reflection coefficient** — `Gamma = (Z_L - Z0) / (Z_L + Z0)`. Zero means a
perfect match. Magnitude 1 means full reflection (open, short, or purely
reactive load).

**VSWR** — `(1 + |Gamma|) / (1 - |Gamma|)`. A scalar summary of mismatch.
VSWR = 1 is ideal; anything under ~1.5 is usually considered well-matched.

**Smith Chart** — the complex Gamma plane overlaid with a grid of
constant-resistance circles and constant-reactance arcs. Every load maps to
one point inside the unit disk.

**Moving along a line** — on a lossless line, |Gamma| stays constant and the
phase rotates by `-2*beta*d`. A full rotation around the chart is lambda/2.
A quarter-wavelength of line inverts the normalized impedance.

**L-section matching** — two reactive elements, positioned differently
depending on whether the load lies inside or outside the r=1 circle on the
chart. Up to two valid solutions per load; they are equivalent at the
design frequency but have different bandwidth characteristics.

**Quarter-wave transformer** — match a real load `R_L` to `Z0` with a
lambda/4 section of characteristic impedance `sqrt(Z0 * R_L)`. Narrowband
and requires the load to already be real.

**Single shunt stub** — move along the main line until the normalized
admittance has real part = 1, then add a short-circuited stub that cancels
the residual susceptance. Works for any passive load.

## What each example teaches

| File | Observation |
|------|-------------|
| example1 | How highly-mismatched vs. matched loads sit on the chart and what their VSWR circles look like |
| example2 | Why a quarter-wave line acts as an impedance inverter |
| example3 | Why a matching network that is "perfect" at design frequency can still be narrowband — and that two solutions can have very different Q |
| example4 | The quarter-wave transformer's classic bandwidth curve and the geometric logic of stub tuning |
| example5 | Direct bandwidth comparison of all three matching techniques on the same load |

## Extending it

Good next steps:

1. **Double-stub tuner** — add a second stub with fixed separation and
   re-derive which loads are matchable.
2. **Lossy transmission lines** — replace `exp(-2j*beta*d)` with
   `exp(-2*(alpha+j*beta)*d)` and watch the trajectory spiral inward.
3. **S-parameters** — extend the analysis to 2-port networks and compute
   stability circles, gain circles, noise circles.
4. **Chebyshev / binomial multisection transformers** — trade complexity
   for bandwidth.

## Worked formulas reference

Reflection coefficient and normalized impedance:
```
Gamma = (Z_L - Z0) / (Z_L + Z0)
z = Z_L / Z0 = (1 + Gamma) / (1 - Gamma)
```

Input impedance of a lossless line of length d terminated by Z_L:
```
Z_in = Z0 * (Z_L + j*Z0*tan(beta*d)) / (Z0 + j*Z_L*tan(beta*d))
```

Quarter-wave transformer:
```
Z_match = sqrt(Z0 * R_L)
```

L-section with R_L < Z0 (series element next to load, shunt next to source):
```
X = +/- sqrt(R_L*(Z0 - R_L)) - X_L
B = -Im(1 / (R_L + j*(X_L + X)))
```

Short-circuited shunt stub input admittance:
```
Y_stub = -j * cot(beta*l) / Z0
```
