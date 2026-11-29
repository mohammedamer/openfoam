#!/bin/bash
# Run with systemd-run --user so this can wait without holding a chat turn.
set -euo pipefail
script_dir=$(cd "$(dirname "$0")" && pwd)
repo_dir=$(cd "$script_dir/../.." && pwd)
run_dir="$script_dir/runs/baseline"
notify="$repo_dir/.agents/skills/notify-openfoam-runs/scripts/notify-container-exit.sh"
publisher=/home/amer/workspace/ntfy/notify.sh

if [ "${1:-}" = '--render-now' ]; then
    solver_exit=0
elif [ "$#" -eq 0 ]; then
    solver_exit=$(docker wait projectile-wake-solve)
else
    printf 'Usage: %s [--render-now]\n' "$0" >&2
    exit 2
fi
# Check the actual simulation result. A wrapper can fail after OpenFOAM has
# written and finalized every time step, as happened in the first run.
if [ ! -d "$run_dir/processor0/0.006" ] || \
   ! grep -q 'Finalising parallel run' "$run_dir/log.rhoPimpleFoam"; then
    printf 'No complete 6 ms solver result; skipping animation.\n' >&2
    exit 1
fi
if [ "$solver_exit" != 0 ]; then
    printf 'Solver wrapper exited with code %s, but complete results exist; rendering them.\n' "$solver_exit" >&2
fi
if ! docker build --quiet -f "$script_dir/Dockerfile.render" \
    -t openfoam-projectile-render:local "$repo_dir" > "$run_dir/log.renderBuild" 2>&1; then
    NTFY_PRIORITY=4 "$publisher" 'Projectile solver finished, but the render image build failed. Check log.renderBuild.' '3D projectile animation failed'
    exit 1
fi
if ! docker run -d --name projectile-wake-render --user "$(id -u):$(id -g)" \
    --mount "type=bind,source=$repo_dir,target=/workspace" \
    --entrypoint /bin/bash openfoam-projectile-render:local \
    /workspace/experiments/projectile-wake-3d/render.sh \
    /workspace/experiments/projectile-wake-3d/runs/baseline \
    > "$run_dir/log.renderLaunch" 2>&1; then
    NTFY_PRIORITY=4 "$publisher" 'Projectile solver finished, but the render container could not start. Check log.renderLaunch.' '3D projectile animation failed'
    exit 1
fi
"$notify" projectile-wake-render '3D projectile wake animation'
