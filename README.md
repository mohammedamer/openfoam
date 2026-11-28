# OpenFOAM experiments

| Experiment | Question | Solver target |
| --- | --- | --- |
| [Sloshing](experiments/sloshing/README.md) | How does water respond to horizontal harmonic motion in a 75%-full tank? | OpenCFD OpenFOAM v2506, `interFoam` |
| [Buoyant plume](experiments/buoyant-plume/README.md) | What happens after hot air is injected into a sealed box? | OpenCFD OpenFOAM v2506, `rhoPimpleFoam` |

Load the experiment's OpenFOAM environment, then run its launcher from the repository root.

```sh
./experiments/sloshing/Allrun baseline
```

Give each distinct physical setup a directory under `experiments/`. Keep the baseline dictionaries in `case/`, the launcher in `Allrun`, and assumptions and measurement instructions in the experiment README. Store generated cases, logs, and output under `runs/`. Each run gets a copy of its inputs so that later baseline changes leave earlier runs reproducible. Add shared tooling when experiments actually need the same workflow.

## Near-resonance tank sloshing

A 75%-full tank oscillates horizontally at 0.76 Hz with 2.16 mm displacement amplitude. This 20 s run uses a 320 × 128 cross-section mesh. [Case setup and run commands](experiments/sloshing/README.md)

![Water sloshing in a horizontally oscillating tank near resonance](experiments/sloshing/sloshing.gif)

## Hot-air injection into a sealed box

A floor slot injects 423 K air into a 0.5 m × 0.5 m box initially at 293 K. This GIF shows an earlier 200 × 200 pulse run, with the inlet closing at 0.5 s. The current case keeps the inlet open throughout the 4 s simulation. [Case setup and run commands](experiments/buoyant-plume/README.md)

![Temperature as hot air rises from the floor slot and spreads beneath the lid](experiments/buoyant-plume/plume.gif)
