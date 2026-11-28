#!/bin/bash
set -euo pipefail

if [ "$#" -ne 1 ]; then
    printf 'Usage: %s RUN_DIR\n' "$0" >&2
    exit 2
fi
run_dir=$1
script_dir=$(cd "$(dirname "$0")" && pwd)
mp4="$run_dir/isometric-v2.mp4"
gif="$run_dir/isometric-v2.gif"
if [ -e "$mp4" ] || [ -e "$gif" ]; then
    printf 'Output already exists: %s or %s\n' "$mp4" "$gif" >&2
    exit 2
fi
Xvfb :99 -screen 0 1280x960x24 -nolisten tcp >/tmp/circular-sloshing-xvfb.log 2>&1 &
xvfb_pid=$!
trap 'kill "$xvfb_pid" 2>/dev/null || true' EXIT
sleep 2
export DISPLAY=:99
python "$script_dir/animate.py" "$run_dir" --output "$mp4" --fps 20
ffmpeg -hide_banner -loglevel error -i "$mp4" \
    -filter_complex '[0:v]fps=20,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=bayer' \
    -loop 0 "$gif"
printf 'Saved %s and %s\n' "$mp4" "$gif"
