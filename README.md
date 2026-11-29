# OpenFOAM experiments

| Experiment | Question | Solver target |
| --- | --- | --- |
| [Sloshing](experiments/sloshing/README.md) | How does water respond to horizontal harmonic motion in a 75%-full tank? | OpenCFD OpenFOAM v2506, `interFoam` |
| [3D circular sloshing](experiments/circular-sloshing-3d/README.md) | How does water slosh in a closed cube moving on a horizontal circle? | OpenCFD OpenFOAM v2506, `interFoam` |
| [3D projectile wake](experiments/projectile-wake-3d/README.md) | What wake forms behind a pointed, flat-base projectile at Mach 0.5? | OpenCFD OpenFOAM v2506, `rhoPimpleFoam` |
| [Buoyant plume](experiments/buoyant-plume/README.md) | What happens after hot air is injected into a sealed box? | OpenCFD OpenFOAM v2506, `rhoPimpleFoam` |

Load the experiment's OpenFOAM environment, then run its launcher from the repository root.

```sh
./experiments/sloshing/Allrun baseline
```

Give each distinct physical setup a directory under `experiments/`. Keep the baseline dictionaries in `case/`, the launcher in `Allrun`, and assumptions and measurement instructions in the experiment README. Store generated cases, logs, and output under `runs/`. Each run gets a copy of its inputs so that later baseline changes leave earlier runs reproducible. Add shared tooling when experiments actually need the same workflow.

## Near-resonance tank sloshing

A 75%-full tank oscillates horizontally at 0.76 Hz with 2.16 mm displacement amplitude. This 20 s run uses a 320 × 128 cross-section mesh. [Case setup and run commands](experiments/sloshing/README.md)

![Water sloshing in a horizontally oscillating tank near resonance](experiments/sloshing/sloshing.gif)

## 3D circular sloshing

A closed 1 m cube, 75% full of water, follows a 1.6 mm radius horizontal orbit near its first sloshing resonance at 0.875645 Hz. The isometric animation shows the filled water volume and free surface over the 20 s run. [Case setup and run commands](experiments/circular-sloshing-3d/README.md)

![Isometric view of water sloshing inside a closed cube moving on a horizontal circle](experiments/circular-sloshing-3d/circular-sloshing.gif)

## 3D projectile wake at Mach 0.5

A pointed, flat-base projectile with a 20 mm diameter and 42 mm length sits in a 171.5 m/s air stream. The 6 ms transient run shows the velocity-deficit wake in 3D and the temperature field on a center-plane slice. [Case setup and run commands](experiments/projectile-wake-3d/README.md)

![Three-dimensional low-speed wake behind the projectile at Mach 0.5](experiments/projectile-wake-3d/wake.gif)

![Air temperature around and behind the projectile, rendered with inferno colors](experiments/projectile-wake-3d/temperature-inferno.gif)

## Hot-air injection into a sealed box

A floor slot continuously injects 423 K air at 0.5 m/s into a 0.5 m × 0.5 m box initially at 293 K. The GIF shows the 200 × 200 mesh over the 4 s run as the hot plume rises and spreads beneath the lid. [Case setup and run commands](experiments/buoyant-plume/README.md)

![Temperature as hot air continuously enters through the floor slot and spreads beneath the lid](experiments/buoyant-plume/plume.gif)
