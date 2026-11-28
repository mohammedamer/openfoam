#!/bin/bash
# Run with systemd-run --user so this can wait without holding a chat turn.
set -euo pipefail
script_dir=$(cd "$(dirname "$0")" && pwd)
repo_dir=$(cd "$script_dir/../.." && pwd)
run_dir="$script_dir/runs/baseline"
notify="$repo_dir/.agents/skills/notify-openfoam-runs/scripts/notify-container-exit.sh"
publisher=/home/amer/workspace/ntfy/notify.sh

solver_exit=$(docker wait projectile-wake-solve)
if [ "$solver_exit" != 0 ]; then
    printf 'Solver exited with code %s; skipping animation.\n' "$solver_exit" >&2
    exit 1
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
