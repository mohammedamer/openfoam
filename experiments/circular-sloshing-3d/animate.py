"""Render the water surface of a finished 3D circular-sloshing run."""

import argparse
from pathlib import Path

import pyvista as pv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Run directory containing circular-sloshing.foam")
    parser.add_argument("--output", type=Path, required=True, help="Output .mp4 or preview .png")
    parser.add_argument("--stride", type=int, default=1, help="Keep every Nth saved time")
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
    times = reader.time_values[::args.stride][:args.max_frames]
    if not times:
        parser.error("no saved time steps")

    plotter = pv.Plotter(off_screen=True, window_size=(960, 800))
    plotter.set_background("#f6f9fc")
    # Fix the camera in the laboratory frame. The tank's 1.6 mm orbit is
    # visible in its coordinates, but never changes the camera position.
    plotter.camera_position = [(2.2, -2.5, 2.0), (0, 0, 0.5), (0, 0, 1)]
    plotter.camera.parallel_projection = True
    plotter.camera.parallel_scale = 1.12

    # Six edges per cube face would duplicate lines; outline() emits 12 edges.
    tank = pv.Box(bounds=(-0.5, 0.5, -0.5, 0.5, 0, 1)).outline()
    plotter.add_mesh(tank, color="#253d53", line_width=3, name="tank")
    plotter.add_text("3D circular sloshing", position="upper_left", font_size=16,
                     color="#253d53", name="title")
    plotter.add_text("Water: 75%  |  Orbit: 1.6 mm  |  f: 0.876 Hz",
                     position="lower_left", font_size=10, color="#526b7c", name="details")

    if args.output.suffix.lower() == ".mp4":
        plotter.open_movie(str(args.output), framerate=args.fps, quality=8)
    for i, time in enumerate(times, 1):
        reader.set_active_time_value(time)
        mesh = reader.read()["internalMesh"]
        points = mesh.cell_data_to_point_data(pass_cell_data=False)
        surface = points.contour([0.5], scalars="alpha.water")
        if surface.n_cells == 0:
            raise RuntimeError(f"no water surface at t={time}")
        plotter.add_mesh(surface, color="#3d9dcc", smooth_shading=True,
                         ambient=0.35, diffuse=0.65, specular=0.22,
                         show_scalar_bar=False, name="water")
        plotter.add_text(f"t = {time:.1f} s", position="upper_right", font_size=13,
                         color="#253d53", name="time")
        if args.output.suffix.lower() == ".mp4":
            plotter.write_frame()
        else:
            plotter.screenshot(str(args.output))
        if i == 1 or i % 10 == 0 or i == len(times):
            print(f"Rendered {i}/{len(times)} frames (t={time:g} s)", flush=True)
    plotter.close()
    print(f"Saved {args.output}", flush=True)


if __name__ == "__main__":
    main()
