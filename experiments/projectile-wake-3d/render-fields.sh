#!/bin/bash
set -euo pipefail
if [ "$#" -lt 1 ] || [ "$#" -gt 2 ] || { [ "$#" -eq 2 ] && [ "$2" != pressure ] && [ "$2" != temperature ]; }; then
    printf 'Usage: %s FINISHED_RUN_DIR [pressure|temperature]\n' "$0" >&2
    exit 2
fi
run_dir=$1
fields=(pressure temperature)
if [ "$#" -eq 2 ]; then fields=("$2"); fi
script_dir=$(cd "$(dirname "$0")" && pwd)
for field in "${fields[@]}"; do
    if [ -e "$run_dir/$field.mp4" ] || [ -e "$run_dir/$field.gif" ]; then
        printf 'Output already exists for %s\n' "$field" >&2
        exit 2
    fi
done
Xvfb :99 -screen 0 1280x960x24 -nolisten tcp >/tmp/projectile-fields-xvfb.log 2>&1 &
xvfb_pid=$!
trap 'kill "$xvfb_pid" 2>/dev/null || true' EXIT
sleep 2
export DISPLAY=:99
for field in "${fields[@]}"; do
    mp4="$run_dir/$field.mp4"
    gif="$run_dir/$field.gif"
    python "$script_dir/animate.py" "$run_dir" --field "$field" --output "$mp4" --fps 20
    ffmpeg -hide_banner -loglevel error -i "$mp4" \
        -filter_complex '[0:v]fps=20,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=bayer' \
        -loop 0 "$gif"
    printf 'Saved %s and %s\n' "$mp4" "$gif"
done
