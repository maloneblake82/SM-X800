"""Front bezel for the Waveshare 7.9inch HDMI LCD (bare panel). Units: mm.

z=0 is the front face (print it face down), z=T is the back, where the glass sits.
Needs: manifold3d, trimesh, numpy.
"""
import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh

GLASS_L, GLASS_W = 208.0, 70.0      # maker's listed size; tape read about 71 wide
POCKET_L, POCKET_W = 209.5, 71.5    # room around the glass
POCKET_D = 2.0
WIN_L, WIN_W = 192.5, 62.0          # picture area is 191.1 x 60.4
T = 4.0
OUT_L, OUT_W, CUT = 238.0, 100.0, 10.0
HOLE_D, SINK_D = 3.4, 6.5           # M3 countersunk
HX, HY = OUT_L / 2 - 7, OUT_W / 2 - 7
BEVEL = 1.0


def box(l, w, z0, z1):
    return Manifold.cube([l, w, z1 - z0], True).translate([0, 0, (z0 + z1) / 2])


def bezel():
    a, b = OUT_L / 2, OUT_W / 2
    outline = [(-a + CUT, -b), (a - CUT, -b), (a, -b + CUT), (a, b - CUT),
               (a - CUT, b), (-a + CUT, b), (-a, b - CUT), (-a, -b + CUT)]
    part = CrossSection([outline]).extrude(T)
    part -= box(WIN_L, WIN_W, -1, T + 1)
    part -= box(POCKET_L, POCKET_W, T - POCKET_D, T + 1)
    # sloped front edge around the window
    part -= Manifold.hull(box(WIN_L + 2 * BEVEL, WIN_W + 2 * BEVEL, -0.01, 0)
                          + box(WIN_L, WIN_W, BEVEL, BEVEL + 0.01))
    for x in (-HX, HX):
        for y in (-HY, HY):
            hole = Manifold.cylinder(T + 2, HOLE_D / 2, HOLE_D / 2, 64).translate([0, 0, -1])
            sink = Manifold.cylinder(SINK_D / 2 - HOLE_D / 2, SINK_D / 2, HOLE_D / 2, 64)
            part -= (hole + sink.translate([0, 0, -0.001])).translate([x, y, 0])
    return part


def halves(part, gap=0.15):
    """Split across the middle with one dovetail in each long rail."""
    def tab(y, grow):
        pts = [(-1, y - 3), (0, y - 3), (8, y - 4.5), (8, y + 4.5), (0, y + 3), (-1, y + 3)]
        return CrossSection([pts]).offset(grow).extrude(T + 2).translate([0, 0, -1])

    left = box(200, 200, -1, T + 1).translate([-100, 0, 0])
    y_tab = OUT_W / 2 - 6.75
    male = left + tab(y_tab, 0) + tab(-y_tab, 0)
    female = left + tab(y_tab, gap) + tab(-y_tab, gap)
    return part ^ male, part - female


def save(m, name):
    mesh = m.to_mesh()
    t = trimesh.Trimesh(np.array(mesh.vert_properties)[:, :3], np.array(mesh.tri_verts))
    assert t.is_watertight and len(m.decompose()) == 1, name
    t.export(name)
    print(name, "size", np.round(t.extents, 2), "watertight")


if __name__ == "__main__":
    whole = bezel()
    a, b = halves(whole)
    assert (a ^ b).volume() < 1e-6, "halves overlap"
    save(whole, "bezel_7.9in_whole.stl")
    save(a, "bezel_7.9in_half_A.stl")
    save(b, "bezel_7.9in_half_B.stl")
