#!/usr/bin/env bash
set -euo pipefail

if (( $# != 2 )) || [[ -z $1 || -z $2 ]]; then
    printf 'Usage: %s CONTAINER RUN_LABEL\n' "$0" >&2
    exit 2
fi

container=$1
label=$2
publisher=${NTFY_NOTIFY_SCRIPT:-/home/amer/workspace/ntfy/notify.sh}

if ! exit_code=$(docker wait "$container"); then
    NTFY_PRIORITY=4 "$publisher" "Could not watch Docker container $container. Check its status manually." "$label watcher failed"
    exit 1
fi

if [[ $exit_code == 0 ]]; then
    title="$label finished"
    message="Docker container $container completed successfully."
else
    title="$label failed"
    message="Docker container $container exited with code $exit_code. Check its logs."
fi

NTFY_PRIORITY=4 "$publisher" "$message" "$title"
