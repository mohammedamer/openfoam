---
name: notify-openfoam-runs
description: Arrange phone alerts for Dockerized OpenFOAM simulations in this repository. Use when starting a background run or when asked to notify the user when a run finishes.
---

# OpenFOAM run notifications

This machine has one shared ntfy server managed from `/home/amer/workspace/ntfy`. Its `notify.sh` publishes to the single topic configured there. Use that publisher for every run; do not put the topic name in this repository or create a run-specific topic.

When the user wants a completion alert for a detached Docker run:

1. Check that `/home/amer/workspace/ntfy/notify.sh` exists and the `ntfy` Docker container is running. Start the server with `/home/amer/workspace/ntfy/start.sh` if needed.
2. Start the simulation in a named detached Docker container, retaining the container after exit so `docker wait` can read its status. Follow the repository's run rules and the user's authorization.
3. Register a one-off watcher with `systemd-run --user --collect` and this skill's `scripts/notify-container-exit.sh`, passing the container name and a short run label. Use an absolute path to the watcher script. A user service continues after the chat turn ends.
4. Verify the watcher service is active. Report the container and watcher names. The watcher sends a high-priority success or failure alert through the shared publisher when Docker exits.

If the server, subscription, or user service is unavailable, explain the missing piece instead of promising an alert. Do not keep the chat turn open merely to watch the simulation.
