"""Render the sloshing case in a fixed lab-frame side view."""

import argparse
from pathlib import Path
import shutil

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.animation import FFMpegWriter, PillowWriter
from matplotlib.patches import Rectangle
import numpy as np
import pyvista as pv


def read_frame(reader, time):
    reader.set_active_time_value(time)
    mesh = reader.read()["internalMesh"]
    centers = mesh.cell_centers(vertex=False).points
    # This case uses one Cartesian layer in y. Round away mesh roundoff
    # before grouping cells into horizontal rows.
    x, z = centers[:, [0, 2]].round(10).T
    columns = np.unique(x)
    rows = np.unique(z)
    if columns.size * rows.size != mesh.n_cells:
        raise ValueError("Expected a single Cartesian layer in the x-z plane")

    xmin, xmax, _, _, zmin, zmax = mesh.bounds
    order = np.lexsort((x, z))
    alpha = np.asarray(mesh.cell_data["alpha.water"])[order].reshape(rows.size, columns.size)
    return (
        (xmin, xmax, zmin, zmax),
        np.r_[xmin, columns, xmax],
        np.r_[zmin, rows, zmax],
        np.pad(alpha.clip(0, 1), 1, mode="edge"),
    )


def render(reader, times, writer, output, tank_frame, dpi):
    bounds, *_ = read_frame(reader, times[0])
    left, right, bottom, top = bounds
    origin = (left + right) / 2
    width = right - left
    height = top - bottom

    figure, (tank, motion) = plt.subplots(
        2, 1, figsize=(9, 5.4), height_ratios=(4, 1), layout="constrained"
    )
    end = times[-1] if len(times) > 1 else times[0] + 0.05
    saved_times, shifts = [], []

    with writer.saving(figure, str(output), dpi):
        for index, time in enumerate(times, start=1):
            (xmin, xmax, zmin, zmax), x, z, alpha = read_frame(reader, time)
            frame_width = xmax - xmin
            displacement = (xmin + xmax) / 2 - origin
            if tank_frame:
                x = x - displacement
                xmin -= displacement

            tank.clear()
            tank.add_patch(Rectangle(
                (xmin, zmin), frame_width,
                zmax - zmin, facecolor="#eef3f6", edgecolor="none",
            ))
            if alpha.max() > 0.5:
                tank.contourf(x, z, alpha, levels=[0.5, 1.01], colors=["#4097ca"])
            if alpha.min() < 0.5 < alpha.max():
                tank.contour(x, z, alpha, levels=[0.5], colors=["#123e5c"], linewidths=1.3)
            tank.add_patch(Rectangle(
                (xmin, zmin), frame_width, zmax - zmin, fill=False, edgecolor="#233540", linewidth=1.5,
            ))
            tank.set(
                xlim=(left - width * 0.08, right + width * 0.08),
                ylim=(bottom - height * 0.08, top + height * 0.12),
                aspect="equal", ylabel="Height (m)",
                xlabel="Tank x (m)" if tank_frame else "Lab x (m)",
            )
            tank.set_title(f"Tank sloshing   |   t = {time:.2f} s", loc="left")

            saved_times.append(time)
            shifts.append(displacement * 1000)
            motion.clear()
            motion.axhline(0, color="#aab6bf", linewidth=0.8)
            motion.plot(saved_times, shifts, color="#2679a4", linewidth=1.3)
            motion.plot(time, shifts[-1], "o", color="#2679a4", markersize=3)
            span = max(1, max(abs(shift) for shift in shifts) * 1.1)
            motion.set(xlim=(times[0], end), ylim=(-span, span),
                       xlabel="Simulation time (s)", ylabel="Shift (mm)")

            writer.grab_frame()
            if index == 1 or index % 20 == 0 or index == len(times):
                print(f"Rendered {index}/{len(times)} frames (t = {time:g} s)", flush=True)

    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Run directory containing sloshing.foam")
    parser.add_argument("--output", type=Path, help="Destination .mp4 or .gif")
    parser.add_argument("--fps", type=float, help="Playback frames per second")
    parser.add_argument("--stride", type=int, default=1, help="Keep every Nth saved time")
    parser.add_argument("--max-frames", type=int, help="Limit rendering for a quick preview")
    parser.add_argument("--tank-frame", action="store_true", help="Keep the tank centered")
    args = parser.parse_args()
    if args.stride < 1 or (args.max_frames is not None and args.max_frames < 1):
        parser.error("--stride and --max-frames must be positive")
    if args.fps is not None and (not np.isfinite(args.fps) or args.fps <= 0):
        parser.error("--fps must be positive and finite")

    marker = args.run / "sloshing.foam"
    if not marker.is_file():
        parser.error(f"missing OpenFOAM marker: {marker}")
    output = args.output or args.run / "sloshing.mp4"
    suffix = output.suffix.lower()
    if suffix not in {".mp4", ".gif"}:
        parser.error("output must end in .mp4 or .gif")
    if output.exists():
        parser.error(f"output already exists: {output}")
    if suffix == ".mp4" and shutil.which("ffmpeg") is None:
        parser.error("MP4 output requires ffmpeg on PATH")

    reader = pv.OpenFOAMReader(marker)
    reader.skip_zero_time = False
    reader.disable_all_patch_arrays()
    reader.enable_patch_array("internalMesh")
    reader.disable_all_cell_arrays()
    reader.enable_cell_array("alpha.water")
    reader.cell_to_point_creation = False
    times = reader.time_values[::args.stride][:args.max_frames]
    if not times:
        parser.error(f"no saved times in {args.run}")

    fps = args.fps or (1 / np.median(np.diff(times)) if len(times) > 1 else 20)
    if suffix == ".gif":
        writer = PillowWriter(fps=fps)
    else:
        writer = FFMpegWriter(fps=fps, codec="h264", extra_args=["-pix_fmt", "yuv420p"])
    render(reader, times, writer, output, args.tank_frame, dpi=120)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
