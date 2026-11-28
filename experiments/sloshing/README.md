# Horizontally forced tank sloshing

The closed tank is 1 m long and 0.4 m high, with initially still water up to 0.3 m and air above it. The mesh uses 320 × 128 cells in the vertical cross-section and one 0.01 m-thick cell in the out-of-plane direction, with empty front and back patches. The tank walls are no-slip. Both phases are incompressible, with laminar transport and surface tension.

The mesh translates rigidly about its initial centerline at x = 0. Its displacement is `A r(t) sin(2π f t)`, where the half-cosine ramp `r(t)` rises from zero to one over the first 2 s. The mesh moves in the lab frame, so ParaView shows both tank motion and water motion. The baseline uses `A = 0.005 m` and `f = 0.5 Hz`, giving a steady forcing amplitude of about 0.049 m/s².

## Run

Use an activated OpenCFD OpenFOAM v2506 environment. The launcher accepts a unique run name, followed optionally by displacement amplitude in metres, frequency in hertz, and end time in seconds. Baseline defaults are 0.005 m, 0.5 Hz, and 20 s.

```sh
./experiments/sloshing/Allrun still 0 0.5 2
./experiments/sloshing/Allrun baseline
./experiments/sloshing/Allrun near-resonance 0.00216 0.76 20
```

The near-resonance example keeps peak acceleration close to the baseline value after the ramp. The linear estimate for the first mode is 0.76 Hz, from `ω₁² = g k tanh(k h)` with `k = π / L` and `h = 0.3 m`.

## Inspect

From the repository root, render a finished run with Python and `uv`. MP4 output uses `ffmpeg` on your PATH.

```sh
uv sync
uv run experiments/sloshing/animate.py experiments/sloshing/runs/baseline
```

This writes `sloshing.mp4` inside the run directory. The side view shows the moving tank and the water surface, with measured tank displacement below. Use `--tank-frame` to keep the tank centered or `--fps 10` for half-speed playback of the baseline.

For a short GIF preview, keep every second snapshot and limit the frame count.

```sh
uv run experiments/sloshing/animate.py experiments/sloshing/runs/baseline \
  --stride 2 --max-frames 40 --output experiments/sloshing/runs/baseline/preview.gif
```

The animation draws the `alpha.water = 0.5` contour. Compare surface height near opposite end walls using probes that follow the tank, or subtract its prescribed x displacement from the coordinates. Check that the unforced surface stays close to 0.3 m and that the domain-average water fraction reported in `log.interFoam` stays close to 0.75. For a quantitative frequency sweep, compare end-wall surface amplitudes after the startup transient and check their sensitivity to mesh and time-step refinement.
