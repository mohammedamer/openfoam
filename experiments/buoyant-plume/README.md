# Hot air injection into a sealed box

A 0.5 m × 0.5 m vertical cross-section starts with still air at 293 K and 101325 Pa. The mesh has 200 × 200 cells in the vertical cross-section and one 0.01 m layer through its depth. The cells are 2.5 mm across in the cross-section, and the 20 mm-wide floor slot spans eight cells. Gravity acts downward. The ceiling, floor outside the slot, and side walls are insulated and no-slip.

The inlet continuously injects air at 423 K and 0.5 m/s throughout the 4 s run. The inlet temperature uses the hot value during inward flow and a zero temperature gradient if flow reverses. There is no outlet, so the injected mass accumulates inside the box as the plume rises and spreads.

The baseline uses ideal-gas air and laminar transport. The transient compressible solver `rhoPimpleFoam` evolves density and absolute pressure as mass enters. The `buoyancyForce` and `buoyancyEnergy` options in `case/constant/fvOptions` add gravity to the momentum and energy equations. The case is designed to show the rise and spreading of the plume under sustained injection in a 2D cross-section.

## Run

From the repository root, start a named run in the background with the OpenCFD OpenFOAM v2506 Docker image.

```sh
docker run -d --name openfoam-plume-baseline --user "$(id -u):$(id -g)" \
  --mount "type=bind,source=$PWD,target=/workspace" \
  opencfd/openfoam-run:2506 /workspace/experiments/buoyant-plume/Allrun baseline
docker logs -f openfoam-plume-baseline
```

Alternatively, in an activated OpenCFD OpenFOAM v2506 shell, run `./experiments/buoyant-plume/Allrun baseline`. To check setup with a single solver step, use a separate run name:

```sh
./experiments/buoyant-plume/Allrun quick-check --dry-run
```

Each run saves the copied case and logs under `runs/<name>/`. Adjust the inlet velocity in `case/0/U`, inlet temperature in `case/0/T`, or duration in `case/system/controlDict` before launching a new named run.

## Inspect

Render an MP4 from the repository root with `uv` and `ffmpeg` on your PATH.

```sh
uv sync
uv run experiments/buoyant-plume/animate.py experiments/buoyant-plume/runs/baseline
```

The output is `plume.mp4` in the run directory. The animation uses a fixed 293–423 K color scale and overlays velocity arrows. Use `--fps 25` for half-speed playback, `--tmax 350` to bring out cooler parts of the plume, or `--no-arrows` for a temperature-only view.

The repository README GIF shows the continuous-inlet 200 × 200 run without velocity arrows. It keeps every fifth snapshot (0.1 s intervals) and plays at 10 fps. To render a GIF from a completed run, use a `.gif` output path.

```sh
uv run experiments/buoyant-plume/animate.py experiments/buoyant-plume/runs/baseline \
  --stride 5 --fps 10 --no-arrows --output experiments/buoyant-plume/runs/baseline/plume.gif
```

Use `T` for the temperature field and `U` to see the circulation. The snapshot interval is 0.02 s. Look for the plume to keep rising and spread sideways once it reaches the lid.

The `inletMassFlux` function writes the sum of `phi` over the injector patch in kg/s. Negative values mean mass is entering. The `gasMass` function writes the volume integral of density in kg. Compare the increase in gas mass to the time integral of the inward flux; gas mass should increase throughout the run. Pressure is available as the absolute field `p`.
