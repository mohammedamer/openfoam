"""Generate a closed revolved projectile STL: pointed nose and flat base."""
from pathlib import Path
from math import cos, sin, pi, sqrt
import struct
import sys

RADIUS = 0.010
LENGTH = 0.042
AXIAL_SEGMENTS = 64
AZIMUTHAL_SEGMENTS = 96


def write_stl(path: Path):
    tip_x = -LENGTH / 2
    rings = []
    for axial in range(1, AXIAL_SEGMENTS + 1):
        s = axial / AXIAL_SEGMENTS
        x = tip_x + LENGTH * s
        radius = RADIUS * sqrt(s * (2 - s))
        rings.append([(x, radius * cos(2 * pi * j / AZIMUTHAL_SEGMENTS),
                       radius * sin(2 * pi * j / AZIMUTHAL_SEGMENTS))
                      for j in range(AZIMUTHAL_SEGMENTS)])
    tip = (tip_x, 0., 0.)
    base_center = (tip_x + LENGTH, 0., 0.)
    triangles = []
    for j in range(AZIMUTHAL_SEGMENTS):
        k = (j + 1) % AZIMUTHAL_SEGMENTS
        triangles.append((tip, rings[0][k], rings[0][j]))
    for lower, upper in zip(rings[:-1], rings[1:]):
        for j in range(AZIMUTHAL_SEGMENTS):
            k = (j + 1) % AZIMUTHAL_SEGMENTS
            triangles.extend(((lower[j], lower[k], upper[j]),
                              (upper[j], lower[k], upper[k])))
    for j in range(AZIMUTHAL_SEGMENTS):
        k = (j + 1) % AZIMUTHAL_SEGMENTS
        triangles.append((base_center, rings[-1][j], rings[-1][k]))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('wb') as f:
        f.write(b'pointed 20mm diameter 42mm long projectile'.ljust(80, b' '))
        f.write(struct.pack('<I', len(triangles)))
        for a, b, c in triangles:
            ab = [b[i] - a[i] for i in range(3)]
            ac = [c[i] - a[i] for i in range(3)]
            normal = (ab[1]*ac[2]-ab[2]*ac[1],
                      ab[2]*ac[0]-ab[0]*ac[2],
                      ab[0]*ac[1]-ab[1]*ac[0])
            magnitude = sqrt(sum(v*v for v in normal))
            normal = tuple(v/magnitude for v in normal)
            f.write(struct.pack('<12fH', *(normal+a+b+c), 0))
    print(f'Wrote {len(triangles)} triangles to {path}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(f'Usage: {sys.argv[0]} OUTPUT_STL')
    write_stl(Path(sys.argv[1]))
