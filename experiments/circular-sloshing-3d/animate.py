"""Render a filled, seam-free water volume in a fixed isometric view."""

import argparse
from pathlib import Path

import numpy as np
import pyvista as pv


CELLS_PER_AXIS = 64


def water_height(mesh):
    """Integrate water fraction in each vertical column of the Cartesian mesh."""
    n = CELLS_PER_AXIS
    xmin, xmax, ymin, ymax, zmin, zmax = mesh.bounds
    dx, dy, dz = (xmax - xmin) / n, (ymax - ymin) / n, (zmax - zmin) / n
    centers = mesh.cell_centers(vertex=False).points
    i = np.rint((centers[:, 0] - xmin) / dx - 0.5).astype(int)
    j = np.rint((centers[:, 1] - ymin) / dy - 0.5).astype(int)
    if mesh.n_cells != n**3 or np.any((i < 0) | (i >= n) | (j < 0) | (j >= n)):
        raise ValueError("Expected the undeformed 64³ Cartesian tank mesh")
    alpha = np.asarray(mesh.cell_data["alpha.water"]).clip(0, 1)
    columns = np.bincount(j * n + i, weights=alpha, minlength=n * n).reshape(n, n)
    heights = zmin + columns * dz
    # Extend cell-column heights to wall vertices. The four-neighbour average
    # makes a continuous surface even across decomposed processor boundaries.
    padded = np.pad(heights, 1, mode="edge")
    vertices = (padded[:-1, :-1] + padded[1:, :-1] + padded[:-1, 1:] + padded[1:, 1:]) / 4
    return vertices, np.linspace(xmin, xmax, n + 1), np.linspace(ymin, ymax, n + 1), zmin


def wall_panel(horizontal, fixed, heights, zmin, along_x):
    coords = np.repeat(horizontal[:, None], 2, axis=1)
    fixed_coords = np.full_like(coords, fixed)
    z = np.column_stack((np.full_like(heights, zmin), heights))
    if along_x:
        return pv.StructuredGrid(coords, fixed_coords, z).extract_surface(algorithm="dataset_surface")
    return pv.StructuredGrid(fixed_coords, coords, z).extract_surface(algorithm="dataset_surface")


def water_geometry(mesh):
    heights, x, y, zmin = water_height(mesh)
    xx, yy = np.meshgrid(x, y, indexing="ij")
    top = pv.StructuredGrid(xx, yy, heights.T).extract_surface(algorithm="dataset_surface")
    front = wall_panel(x, y[0], heights[0, :], zmin, along_x=True)
    right = wall_panel(y, x[-1], heights[:, -1], zmin, along_x=False)
    return top, front, right


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Run directory containing circular-sloshing.foam")
    parser.add_argument("--output", type=Path, required=True, help="Output .mp4 or preview .png")
    parser.add_argument("--stride", type=int, default=1, help="Keep every Nth saved time")
    parser.add_argument("--start-time", type=float, default=0, help="Start at the first saved time >= this")
    parser.add_argument("--max-frames", type=int, help="Limit frames for a quick preview")
    parser.add_argument("--fps", type=int, default=20)
    args = parser.parse_args()
    if args.stride < 1 or args.fps < 1 or (args.max_frames is not None and args.max_frames < 1):
        parser.error("--stride, --max-frames and --fps must be positive")
    if args.output.suffix.lower() not in {".png", ".mp4"}:
        parser.error("output must be .png or .mp4")
    if args.output.exists():
        parser.error(f"output already exists: {args.output}")
    marker = args.run / "circular-sloshing.foam"
    if not marker.is_file():
        parser.error(f"missing OpenFOAM marker: {marker}")

    reader = pv.POpenFOAMReader(marker)
    reader.case_type = "decomposed"
    reader.skip_zero_time = False
    reader.disable_all_patch_arrays()
    reader.enable_patch_array("internalMesh")
    reader.disable_all_cell_arrays()
    reader.enable_cell_array("alpha.water")
    reader.cell_to_point_creation = False
    times = [time for time in reader.time_values if time >= args.start_time]
    times = times[::args.stride][:args.max_frames]
    if not times:
        parser.error("no saved time steps at or after --start-time")

    plotter = pv.Plotter(off_screen=True, window_size=(960, 800))
    plotter.set_background("#f6f9fc")
    plotter.camera_position = [(2.2, -2.5, 2.0), (0, 0, 0.5), (0, 0, 1)]
    plotter.camera.parallel_projection = True
    plotter.camera.parallel_scale = 1.12
    plotter.add_text("3D circular sloshing", position="upper_left", font_size=16,
                     color="#253d53", name="title")
    plotter.add_text("Water: 75%  |  Orbit: 1.6 mm  |  f: 0.876 Hz",
                     position="lower_left", font_size=10, color="#526b7c", name="details")

    if args.output.suffix.lower() == ".mp4":
        plotter.open_movie(str(args.output), framerate=args.fps, quality=8)
    for count, time in enumerate(times, 1):
        reader.set_active_time_value(time)
        mesh = reader.read()["internalMesh"]
        top, front, right = water_geometry(mesh)
        plotter.add_mesh(front, color="#348fb9", show_scalar_bar=False, name="front")
        plotter.add_mesh(right, color="#22769e", show_scalar_bar=False, name="right")
        plotter.add_mesh(top, color="#4ba9cf", smooth_shading=True,
                         ambient=0.4, diffuse=0.6, specular=0.15,
                         show_scalar_bar=False, name="surface")
        plotter.add_mesh(pv.Box(bounds=mesh.bounds).outline(), color="#253d53",
                         line_width=3, name="tank")
        plotter.add_text(f"t = {time:.1f} s", position="upper_right", font_size=13,
                         color="#253d53", name="time")
        if args.output.suffix.lower() == ".mp4":
            plotter.write_frame()
        else:
            plotter.screenshot(str(args.output))
        if count == 1 or count % 10 == 0 or count == len(times):
            print(f"Rendered {count}/{len(times)} frames (t={time:g} s)", flush=True)
    plotter.close()
    print(f"Saved {args.output}", flush=True)


if __name__ == "__main__":
    main()
