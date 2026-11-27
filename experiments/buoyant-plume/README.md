# Hot air injection into a sealed box

A 0.5 m × 0.5 m vertical cross-section starts with still air at 293 K and 101325 Pa. The mesh has 200 × 200 cells in the vertical cross-section and one 0.01 m layer through its depth. The cells are 2.5 mm across in the cross-section, and the 20 mm-wide floor slot spans eight cells. Gravity acts downward. The ceiling, floor outside the slot, and side walls are insulated and no-slip.

The inlet injects air at 423 K. The upward velocity ramps from zero to 0.5 m/s over the first 0.05 s, holds until 0.45 s, and ramps back to zero at 0.5 s. The inlet temperature uses the hot value during inward flow and a zero temperature gradient once flow stops. There is no outlet. The injected mass stays inside the box, while the hot air continues to rise and mix during the rest of the 4 s run.

The baseline uses ideal-gas air and laminar transport. The transient compressible solver `rhoPimpleFoam` evolves density and absolute pressure as mass enters. The `buoyancyForce` and `buoyancyEnergy` options in `case/constant/fvOptions` add gravity to the momentum and energy equations. The case is designed to show the rise, spreading below the lid, and return flow of the plume in a 2D cross-section.

## Run

From the repository root, use the local Podman launcher or call the experiment directly with OpenCFD OpenFOAM v2506 loaded.

```sh
./run-buoyant-plume.ign.sh
# In an OpenCFD OpenFOAM v2506 shell
./experiments/buoyant-plume/Allrun baseline
```

To check setup with a single solver step, use a separate run name.

```sh
./run-buoyant-plume.ign.sh quick-check --dry-run
```

Each run saves the copied case and logs under `runs/<name>/`. Adjust the pulse in `case/0/U`, inlet temperature in `case/0/T`, or duration in `case/system/controlDict` before launching a new named run.

## Inspect

Render an MP4 from the repository root with `uv` and `ffmpeg` on your PATH.

```sh
uv sync
uv run experiments/buoyant-plume/animate.py experiments/buoyant-plume/runs/baseline
```

The output is `plume.mp4` in the run directory. The animation uses a fixed 293–423 K color scale and overlays velocity arrows. Use `--fps 25` for half-speed playback, `--tmax 350` to bring out cooler parts of the plume, or `--no-arrows` for a temperature-only view.

The repository README uses a temperature-only GIF from the 200 × 200 mesh, with one frame per 0.1 simulated seconds. To generate a fresh copy in the run directory, use a `.gif` output path.

```sh
uv run experiments/buoyant-plume/animate.py experiments/buoyant-plume/runs/mesh-200 \
  --stride 5 --fps 8 --no-arrows --output experiments/buoyant-plume/runs/mesh-200/plume.gif
```

Use `T` for the temperature field and `U` to see the circulation. The snapshot interval is 0.02 s. Look for the plume to keep rising after the inlet closes at 0.5 s and spread sideways once it reaches the lid.

The `inletMassFlux` function writes the sum of `phi` over the injector patch in kg/s. Negative values mean mass is entering. The `gasMass` function writes the volume integral of density in kg. Compare the increase in gas mass to the time integral of the inward flux, and check that gas mass stays approximately constant after shutoff. Pressure is available as the absolute field `p`.
