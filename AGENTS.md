# Repository instructions

Run long-running tasks, including Docker image builds, OpenFOAM simulations, animation renders, and parameter sweeps, in the background. Do not keep a chat turn or foreground command open while waiting for completion. Use detached Docker containers or `nohup` as appropriate, and register an ntfy completion watcher when the shared notification service is available. Verify that the task started, report its name and output location, then return control to the user.

Keep short validation checks in the foreground. Check and report failures that occur at startup. Do not claim that a background job has completed until its exit status and outputs have been verified.
