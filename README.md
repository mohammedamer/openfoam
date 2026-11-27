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
