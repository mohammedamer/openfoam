# 3D circular sloshing

A closed, 1 m cube starts 75% full of water, with air in the remaining 25%. The tank translates on a horizontal circle without rotating. A 2 s half-cosine ramp brings the orbital radius to 1.6 mm. The frequency is about 0.875645 Hz, near the predicted first sloshing mode of a 1 m wide tank with 0.75 m water depth. This is a prescribed tank motion, not a fluid-driven vessel motion.

The baseline mesh is 64³ (262,144 cubic cells, 15.625 mm spacing); the liquid surface aligns with a cell layer. All six walls are no-slip. `interFoam` uses laminar water/air flow, 20 s simulation time, adaptive time steps, and 0.2 s output intervals. Four MPI ranks are used.

To run in Docker from the repository root:

```bash
docker run -d --name circular-sloshing-3d --user "$(id -u):$(id -g)" \
  --mount "type=bind,source=$PWD,target=/workspace" \
  opencfd/openfoam-run:2506 \
  /workspace/experiments/circular-sloshing-3d/Allrun baseline
```

Results go to `runs/baseline/`. Check progress with `docker logs circular-sloshing-3d` and `tail -f experiments/circular-sloshing-3d/runs/baseline/log.interFoam`.

## Isometric animation

The [PyVista](https://docs.pyvista.org/api/readers/_autosummary/pyvista.popenfoamreader) renderer reads decomposed OpenFOAM snapshots, integrates `alpha.water` by vertical column to draw a filled water volume and continuous free surface, with a fixed isometric camera. FFmpeg creates a 20 fps MP4 and a 20 fps GIF with a single palette across all frames. Build and launch it from the repository root after the simulation completes:

```bash
docker build -f experiments/circular-sloshing-3d/Dockerfile.render -t openfoam-sloshing-render-3d:local .
docker run -d --name circular-sloshing-render-v2 --user "$(id -u):$(id -g)" \
  --mount "type=bind,source=$PWD,target=/workspace" \
  --entrypoint /bin/bash openfoam-sloshing-render-3d:local \
  /workspace/experiments/circular-sloshing-3d/render.sh \
  /workspace/experiments/circular-sloshing-3d/runs/baseline
```

The outputs are `runs/baseline/isometric-v2.mp4` and `runs/baseline/isometric-v2.gif`.

The repository preview is [circular-sloshing.gif](circular-sloshing.gif), rendered at 20 fps from the baseline run.

![Filled water volume sloshing in a closed cube, viewed isometrically](circular-sloshing.gif)
