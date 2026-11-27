"""Render the hot-air injection experiment from saved OpenFOAM snapshots."""

import argparse
from pathlib import Path
import shutil

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.animation import FFMpegWriter, PillowWriter
from matplotlib.colors import PowerNorm
from matplotlib.patches import Rectangle
import numpy as np
import pyvista as pv


def read_mesh(reader, time):
    reader.set_active_time_value(time)
    return reader.read()["internalMesh"]


def render(reader, times, writer, output, tmin, tmax, arrows):
    mesh = read_mesh(reader, times[0])
    xmin, xmax, _, _, zmin, zmax = mesh.bounds
    x, z = mesh.cell_centers(vertex=False).points[:, [0, 2]].round(10).T
    shape = (np.unique(z).size, np.unique(x).size)
    if shape[0] * shape[1] != mesh.n_cells:
        raise ValueError("Expected a single Cartesian layer in the x-z plane")
    order = np.lexsort((x, z)).reshape(shape)

    figure, ax = plt.subplots(figsize=(7, 6), layout="constrained")
    heat = ax.imshow(
        mesh.cell_data["T"][order],
        extent=(xmin, xmax, zmin, zmax),
        origin="lower",
        interpolation="nearest",
        cmap="inferno",
        norm=PowerNorm(gamma=0.55, vmin=tmin, vmax=tmax),
    )
    figure.colorbar(heat, ax=ax, label="Temperature (K)")
    ax.add_patch(Rectangle(
        (xmin, zmin), xmax - xmin, zmax - zmin, fill=False, edgecolor="#43515b",
    ))
    injector_x = (xmin + xmax) / 2
    ax.plot(
        [injector_x - 0.01, injector_x + 0.01], [zmin, zmin],
        color="#4cb8dc", linewidth=4, solid_capstyle="butt", clip_on=False,
    )
    ax.set(xlabel="Horizontal position (m)", ylabel="Height (m)")
    title = ax.set_title("", loc="left")

    if arrows:
        sample = order[4::8, 4::8]
        vectors = mesh.cell_data["U"][sample]
        quiver = ax.quiver(
            x[sample], z[sample], vectors[..., 0], vectors[..., 2],
            color="white", alpha=0.75, angles="xy", scale_units="xy", scale=5,
            width=0.0025, minlength=0,
        )
        ax.quiverkey(quiver, 0.98, 1.035, 0.5, "0.5 m/s", labelpos="W",
                     color="#43515b", labelcolor="#43515b")

    with writer.saving(figure, str(output), dpi=120):
        for index, time in enumerate(times, start=1):
            if index > 1:
                mesh = read_mesh(reader, time)
            heat.set_data(mesh.cell_data["T"][order])
            if arrows:
                vectors = mesh.cell_data["U"][sample]
                quiver.set_UVC(vectors[..., 0], vectors[..., 2])
            title.set_text(f"Hot-air injection   |   t = {time:.2f} s")
            writer.grab_frame()
            if index == 1 or index % 20 == 0 or index == len(times):
                print(f"Rendered {index}/{len(times)} frames (t = {time:g} s)", flush=True)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Run directory containing plume.foam")
    parser.add_argument("--output", type=Path, help="Destination .mp4 or .gif")
    parser.add_argument("--fps", type=float, help="Playback rate, defaulting to simulated time")
    parser.add_argument("--stride", type=int, default=1, help="Keep every Nth saved snapshot")
    parser.add_argument("--max-frames", type=int, help="Limit rendering for a quick preview")
    parser.add_argument("--tmin", type=float, default=293, help="Color scale minimum in K")
    parser.add_argument("--tmax", type=float, default=423, help="Color scale maximum in K")
    parser.add_argument("--no-arrows", action="store_true", help="Show temperature only")
    args = parser.parse_args()
    if args.stride < 1 or (args.max_frames is not None and args.max_frames < 1):
        parser.error("--stride and --max-frames must be positive")
    if args.fps is not None and (not np.isfinite(args.fps) or args.fps <= 0):
        parser.error("--fps must be positive and finite")
    if not (np.isfinite([args.tmin, args.tmax]).all() and args.tmin < args.tmax):
        parser.error("temperature limits must be finite and increasing")

    marker = args.run / "plume.foam"
    if not marker.is_file():
        parser.error(f"missing OpenFOAM marker: {marker}")
    output = args.output or args.run / "plume.mp4"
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
    reader.enable_cell_array("T")
    if not args.no_arrows:
        reader.enable_cell_array("U")
    reader.cell_to_point_creation = False

    times = reader.time_values[::args.stride][:args.max_frames]
    if not times:
        parser.error(f"no saved times in {args.run}")
    fps = args.fps or (1 / np.median(np.diff(times)) if len(times) > 1 else 50)
    if suffix == ".gif":
        writer = PillowWriter(fps=fps)
    else:
        writer = FFMpegWriter(fps=fps, codec="h264", extra_args=["-pix_fmt", "yuv420p"])

    render(reader, times, writer, output, args.tmin, args.tmax, not args.no_arrows)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
