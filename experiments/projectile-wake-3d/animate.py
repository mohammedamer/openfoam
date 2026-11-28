"""Render velocity around the projectile and its three-dimensional wake."""

import argparse
from pathlib import Path

import numpy as np
import pyvista as pv


FREESTREAM_SPEED = 171.5


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--fps', type=int, default=20)
    parser.add_argument('--stride', type=int, default=1)
    parser.add_argument('--start-time', type=float, default=0.0002)
    parser.add_argument('--max-frames', type=int)
    args = parser.parse_args()
    if args.output.suffix.lower() not in {'.mp4', '.png'}:
        parser.error('output must be .mp4 or .png')
    if args.output.exists():
        parser.error(f'output already exists: {args.output}')
    if args.fps < 1 or args.stride < 1 or (args.max_frames is not None and args.max_frames < 1):
        parser.error('--fps, --stride and --max-frames must be positive')
    marker = args.run / 'projectile.foam'
    stl = args.run / 'constant/triSurface/projectile.stl'
    if not marker.is_file() or not stl.is_file():
        parser.error('run must contain projectile.foam and constant/triSurface/projectile.stl')

    reader = pv.POpenFOAMReader(marker)
    reader.case_type = 'decomposed'
    reader.disable_all_patch_arrays()
    reader.enable_patch_array('internalMesh')
    reader.disable_all_cell_arrays()
    reader.enable_cell_array('U')
    reader.cell_to_point_creation = False
    times = [t for t in reader.time_values if t >= args.start_time]
    times = times[::args.stride][:args.max_frames]
    if not times:
        parser.error('no saved snapshots at or after --start-time')

    plotter = pv.Plotter(off_screen=True, window_size=(1104, 720))
    plotter.set_background('#f6f9fc')
    plotter.camera_position = [(0.08, -0.18, 0.11), (0.055, 0, 0), (0, 0, 1)]
    plotter.camera.parallel_projection = True
    plotter.camera.parallel_scale = 0.075
    plotter.add_mesh(pv.read(stl), color='#9aa5ae', smooth_shading=True,
                     specular=0.35, name='projectile')
    plotter.add_text('Projectile flow  |  Mach 0.5', position='upper_left',
                     font_size=16, color='#253d53', name='title')
    plotter.add_text('Airflow →  |  center-plane speed + 3D wake surface', position='lower_left',
                     font_size=11, color='#526b7c', name='caption')
    if args.output.suffix.lower() == '.mp4':
        plotter.open_movie(str(args.output), framerate=args.fps, quality=8)

    for count, time in enumerate(times, 1):
        reader.set_active_time_value(time)
        mesh = reader.read()['internalMesh']
        mesh.cell_data['speed'] = np.linalg.norm(mesh.cell_data['U'], axis=1)
        mesh.cell_data['speed_change'] = mesh.cell_data['speed'] - FREESTREAM_SPEED
        # Clip away the boundary layer and front stagnation region. The
        # 0.75 U_inf contour shows the coherent low-speed wake envelope.
        points = mesh.cell_data_to_point_data(pass_cell_data=False)
        # A colored center plane shows the velocity field upstream, beside,
        # and behind the body. The translucent isosurface retains the 3D wake.
        field_slice = points.slice(normal=(0, 1, 0), origin=(0, 0, 0))
        field_slice = field_slice.clip_box(
            (-0.055, 0.16, -0.001, 0.001, -0.045, 0.045), invert=False
        )
        field_actor = plotter.add_mesh(
            field_slice, scalars='speed_change', cmap='RdBu_r', clim=(-100, 100),
            opacity=0.75, lighting=False, show_scalar_bar=False, name='field'
        )
        if count == 1:
            plotter.add_scalar_bar('Speed change (m/s)', mapper=field_actor.mapper,
                                   position_x=0.70, position_y=0.10,
                                   width=0.25, height=0.035, vertical=False,
                                   n_labels=3, fmt='%.0f', title_font_size=12,
                                   label_font_size=10)
        surface = points.contour([0.75 * FREESTREAM_SPEED], scalars='speed')
        surface = surface.clip_box((0.021, 0.16, -0.045, 0.045, -0.045, 0.045), invert=False)
        if surface.n_cells:
            plotter.add_mesh(surface, color='#318fc1', opacity=0.45,
                             smooth_shading=True, show_scalar_bar=False, name='wake')
        plotter.add_text(f't = {time * 1000:.2f} ms', position='upper_right',
                         font_size=13, color='#253d53', name='time')
        if args.output.suffix.lower() == '.mp4':
            plotter.write_frame()
        else:
            plotter.screenshot(str(args.output))
        if count == 1 or count % 10 == 0 or count == len(times):
            print(f'Rendered {count}/{len(times)} frames (t={time:g} s)', flush=True)
    plotter.close()
    print(f'Saved {args.output}', flush=True)


if __name__ == '__main__':
    main()
