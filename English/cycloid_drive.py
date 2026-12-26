# -*- coding: utf-8 -*-
"""
Cycloidal reducer (6:1) - FreeCAD macro
  - Made by Sucheol Lee (YouTube @robotics_expert - https://youtube.com/@robotics_expert)
  - One bearing type, 688ZZ (8x16x5), 8 in total: 7 rollers + 1 in the eccentric crank
  - Eccentric: a 688 is press-fitted off-center in the crank (concentric with the input shaft); the disc center pin (8) goes into it
  - All fasteners are M4x6 bolts (self-tapping straight into PLA, 3.4 pilot hole)
  - Version A: direct 28BYJ-48 motor (crank below the disc) / Version B: hand crank (crank above the disc)
  - Every part is exported to STL in a print orientation that needs no supports
"""
import math, os
import FreeCAD as App
import Part
from FreeCAD import Vector as V

try:
    # the models live in "<repo>/3D Model", next to this language folder
    OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "3D Model")
except NameError:
    OUT_DIR = os.getcwd()          # no __file__ when run via exec(): save to the current folder

# ---------------- Parameters ----------------
N = 7             # number of rollers (688) -> 6 disc lobes, 6:1 ratio
R = 50.0          # roller pitch radius
E = 3.5           # eccentricity
RR = 8.0          # 688 outer diameter / 2
CLR = 0.15        # disc profile clearance
PIN_D = 7.9       # roller pin (688 bore is 8)
CPIN_D = 7.95     # disc center pin (goes into the crank's 688)
SHOULDER_D = 10.0 # shoulder that supports only the 688 inner race
BRG_POCKET_R = 8.05   # press-fit pocket for the 688 outer diameter
DISC_T = 7.0

M4_PILOT, M4_CLEAR, BOLT_L = 3.4, 4.4, 6.0

BASE_T = 5.0
WALL_RI = R + RR + 1.5        # 59.5
WALL_RO = WALL_RI + 6.5       # 66
SCREW_R = WALL_RO - 0.5
LUG_R = 5.5
N_SCREW = 4
SCREW_PHASE = math.pi / 4
COV_T, FLANGE_T = 3.0, 2.0
FLANGE_RO = WALL_RI + 3.0      # the cover rim only covers 3mm inside the wall (lugs excluded)

K_OUT = 6
R_OUT = 26.0
OPIN_D = 10.0
OHOLE_D = OPIN_D + 2 * E + 0.4          # 17.4
OUT_T = 4.0
OUT_PLATE_R = R - SHOULDER_D / 2 - 0.4  # 44.6 : 7 cover bosses guide the output plate's outer edge

COVER_OPEN_R = 41.0   # cover lip tip radius (output plate 44.6 -> 3.6 mm overlap)
LIP_W = 7.0           # width of the lips that hold the output plate (7)
COVER_FILLET = 3.0    # fillet on the cover's inside plan corners (pad-rim, pad-lip), same at all 7
PAD_R = 7.5           # cover pin pad radius (R50 + 7.5 = 1 mm overlap with the rim at 56.5)

CRANK_R = 14.5

STAND_H = 30.0
STAND_RI, STAND_RO = WALL_RI + 1.0, WALL_RO - 0.5
TAB_R = 55.0


def zstack(motor):
    z = {}
    if motor:
        z["crank0"] = 1.6                   # above the motor boss (1.5)
        z["bore_top"] = 10.5                # 28BYJ shaft length is about 10
        z["pocket0"] = z["bore_top"]        # 688 : 10.5~15.5
        z["crank1"] = z["pocket0"] + 5.0
        z["disc0"] = z["crank1"] + 0.5      # disc 16~23 (center pin pointing down)
    else:
        z["disc0"] = BASE_T + 1.0           # disc 6~13 (center pin pointing up)
    z["disc1"] = z["disc0"] + DISC_T
    z["brg0"] = z["disc0"] + 1.0            # roller 688
    z["out0"] = z["disc1"] + 1.0
    z["out1"] = z["out0"] + OUT_T
    z["cov0"] = z["out1"] + 1.0
    z["cov1"] = z["cov0"] + COV_T
    z["wall_top"] = z["cov1"] - FLANGE_T
    if not motor:
        z["pocket0"] = z["disc1"] + 0.5     # 688 : 13.5~18.5 (from the crank's underside)
        z["crank0"] = z["pocket0"]
        z["crank1"] = z["cov1"] + 1.0       # end of the cylindrical part
        z["hex1"] = z["crank1"] + 10.0     # hex 10AF x 10 (shared by handle / motor shaft)
        z["handle0"] = z["crank1"] + 0.5
    return z


# ---------------- Helpers ----------------
def cyl(r, h, x=0, y=0, z=0):
    return Part.makeCylinder(r, h, V(x, y, z))


def polar(r, a):
    return r * math.cos(a), r * math.sin(a)


def bar(p1, p2, w, z, h):
    (x1, y1), (x2, y2) = p1, p2
    L = math.hypot(x2 - x1, y2 - y1)
    a = math.atan2(y2 - y1, x2 - x1)
    b = Part.makeBox(L, w, h, V(0, -w / 2, 0))
    b = b.fuse([cyl(w / 2, h), cyl(w / 2, h, L, 0)])
    b.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(a))
    b.translate(V(x1, y1, z))
    return b


def ring(ro, ri, h, z=0, x=0, y=0):
    return cyl(ro, h, x, y, z).cut(cyl(ri, h, x, y, z))


def fuse_all(shapes):
    s = shapes[0]
    if len(shapes) > 1:
        s = s.fuse(shapes[1:])
    return s.removeSplitter()


def warren(r_in, r_mid, r_out, n, w, z, h, phase=0.0):
    """Round-plate truss: radial + middle ring + outer zigzag (triangular windows)"""
    m = []
    for k in range(n):
        a = phase + 2 * math.pi * k / n
        m.append(bar(polar(r_in - 2, a), polar(r_mid, a), w, z - 1, h + 2))
        for s in (-1, 1):
            m.append(bar(polar(r_mid, a), polar(r_out + 2, a + s * math.pi / n), w, z - 1, h + 2))
    m.append(ring(r_mid + w / 2, r_mid - w / 2, h + 2, z - 1))
    return m


def concave_fillet(s, r, h):
    """Fillet (radius r) only the vertical concave edges of the plate (inward bends in plan view)"""
    edges = []
    for e in s.Edges:
        if not isinstance(e.Curve, Part.Line) or abs(e.Length - h) > 1e-3:
            continue
        d = e.Vertexes[1].Point - e.Vertexes[0].Point
        if abs(d.normalize().z) < 0.999:
            continue
        fs = s.ancestorsOfType(e, Part.Face)
        if len(fs) != 2:
            continue
        mid = e.valueAt(e.FirstParameter + e.Length / 2)
        n = [f.normalAt(*f.Surface.parameter(mid)) for f in fs]
        if n[0].getAngle(n[1]) < math.radians(5):
            continue
        if s.isInside(mid + n[0] * 0.3 - n[1] * 0.3, 1e-4, True):
            edges.append(e)
    return s.makeFillet(r, edges) if edges else s


def hex_prism(af, h, z):
    f = Part.Face(Part.makePolygon([V(*polar(af / math.sqrt(3), math.pi / 6 + k * math.pi / 3), 0) for k in range(7)]))
    p = f.extrude(V(0, 0, h))
    p.translate(V(0, 0, z))
    return p


def screw_xy():
    return [polar(SCREW_R, SCREW_PHASE + 2 * math.pi * k / N_SCREW) for k in range(N_SCREW)]


BR_POS_R, BR_LUG_R = 70.5, 6.0     # lugs used only by the motor bridge (outside the housing)
HEX_AF = 10.0                      # crank hex (with a 28BYJ double-D hole inside)
MOTOR_DIR = math.pi / 4            # shaft -> motor body center direction (wire cap sits between the arms)


def bridge_xy():
    return [polar(BR_POS_R, 2 * math.pi * k / 4) for k in range(4)]


def tab_angles():
    return [math.pi / 2 + 2 * math.pi * k / 3 for k in range(3)]


def pin_xy(k):
    return polar(R, 2 * math.pi * k / N)


# ---------------- Cycloidal disc (local: z 0~7, center pin +Z) ----------------
def cycloid_pts(n_per_lobe=150):
    rr = RR + CLR
    M = (N - 1) * n_per_lobe
    pts = []
    for i in range(M):
        t = 2 * math.pi * i / M
        psi = math.atan2(math.sin((1 - N) * t), R / (E * N) - math.cos((1 - N) * t))
        x = R * math.cos(t) - rr * math.cos(t + psi) - E * math.cos(N * t)
        y = -R * math.sin(t) + rr * math.sin(t + psi) + E * math.sin(N * t)
        pts.append(V(x, y, 0))
    return pts


def make_disc():
    bs = Part.BSplineCurve()
    bs.interpolate(cycloid_pts(), PeriodicFlag=True)
    d = Part.Face(Part.Wire(bs.toShape())).extrude(V(0, 0, DISC_T))
    holes = [cyl(OHOLE_D / 2, DISC_T + 2, *polar(R_OUT, 2 * math.pi * k / K_OUT), z=-1) for k in range(K_OUT)]
    d = d.cut(fuse_all(holes))
    # center pin: shoulder 0.5 + pin 4.9 (688 width is 5)
    d = d.fuse(cyl(SHOULDER_D / 2, 0.5, z=DISC_T))
    d = d.fuse(cyl(CPIN_D / 2, 4.9, z=DISC_T + 0.5))
    return d.removeSplitter()


def place_disc(disc, Z, motor):
    s = disc.copy()
    if motor:     # center pin points down (crank) -> flip (the profile is symmetric about the x axis)
        s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
        s.translate(V(E, 0, Z["disc1"]))
    else:
        s.translate(V(E, 0, Z["disc0"]))
    return s


# ---------------- Crank (eccentric input) ----------------
def make_crank(Z, motor):
    if motor:
        c = cyl(CRANK_R, Z["crank1"] - Z["crank0"], z=Z["crank0"])
        dd = cyl(2.6, Z["bore_top"] - Z["crank0"], z=Z["crank0"] - 0.01).common(
            Part.makeBox(6, 3.15, 20, V(-3, -1.575, Z["crank0"] - 0.01)))      # 28BYJ shaft: 5 mm with a 3 mm double-D flat
        c = c.cut(dd).cut(cyl(2.6, 4.2 - Z["crank0"], z=Z["crank0"] - 0.01))   # round root of the shaft
        c = c.cut(cyl(BRG_POCKET_R, 5.01, E, 0, Z["pocket0"]))
    else:
        c = cyl(CRANK_R, Z["crank1"] - Z["crank0"], z=Z["crank0"])
        c = c.fuse(hex_prism(HEX_AF, Z["hex1"] - Z["crank1"], Z["crank1"]))
        c = c.cut(cyl(BRG_POCKET_R, 5.0, E, 0, Z["pocket0"] - 0.01))
        # 45-degree cone on the pocket ceiling (avoids a large bridge when printing; the bearing rests on its outer race edge)
        c = c.cut(Part.makeCone(BRG_POCKET_R, 4.0, BRG_POCKET_R - 4.0, V(E, 0, Z["pocket0"] + 4.99)))
        # top 28BYJ shaft hole (double-D 3.15, depth 8.5) + round shaft root 2.2
        #  -> motor version: direct motor shaft / manual version: an M4x6 bolt bites on the flat and locks the handle
        top = Z["hex1"]
        dd = cyl(2.6, 8.5, z=top - 8.5).common(Part.makeBox(6, 3.15, 9, V(-3, -1.575, top - 8.5)))
        dd.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(MOTOR_DIR) - 90)
        c = c.cut(dd).cut(cyl(2.6, 2.2, z=top - 2.2 + 0.01))
    return c.removeSplitter()


# ---------------- Housing ----------------
def make_housing(Z, motor):
    h = cyl(WALL_RO, BASE_T).fuse(ring(WALL_RO, WALL_RI, Z["wall_top"] - BASE_T, BASE_T))
    for x, y in screw_xy():
        h = h.fuse(cyl(LUG_R, Z["wall_top"], x, y, 0))
    for x, y in bridge_xy():     # motor bridge lugs (unused in the manual version)
        h = h.fuse(cyl(BR_LUG_R, Z["wall_top"], x, y, 0))
        h = h.fuse(bar(polar(WALL_RO - 3, math.atan2(y, x)), (x, y), 2 * BR_LUG_R, 0, Z["wall_top"])
                   .cut(cyl(WALL_RI, Z["wall_top"] + 2, z=-1)))
        h = h.cut(cyl(M4_PILOT / 2, BOLT_L + 1, x, y, Z["wall_top"] - BOLT_L - 1 + 0.01))
    h = h.cut(ring(40, 24, BASE_T + 2, -1).cut(fuse_all(warren(24, 32, 40, 7, 4, 0, BASE_T))))
    pins = []
    for k in range(N):
        x, y = pin_xy(k)
        pins.append(cyl(SHOULDER_D / 2, Z["brg0"] - BASE_T, x, y, BASE_T))
        pins.append(cyl(PIN_D / 2, Z["cov0"] + COV_T - 0.8 - Z["brg0"], x, y, Z["brg0"]))
    h = h.fuse(pins)
    for x, y in screw_xy():
        h = h.cut(cyl(M4_PILOT / 2, BOLT_L + 1, x, y, Z["wall_top"] - BOLT_L - 1 + 0.01))
    if motor:
        h = h.cut(cyl(CRANK_R + 0.5, BASE_T + 2, z=-1))
        for sx in (-17.5, 17.5):                       # 28BYJ ears (8 mm off the shaft axis)
            h = h.cut(cyl(M4_PILOT / 2, BASE_T + 2, sx, -8, -1))
        for a in tab_angles():
            h = h.cut(cyl(M4_PILOT / 2, BASE_T - 0.5, *polar(TAB_R, a), z=-0.01))
    return h.removeSplitter()


# ---------------- Output plate ----------------
def make_output(Z, motor):
    z0 = Z["out0"]
    p = cyl(OUT_PLATE_R, OUT_T, z=z0)
    hub_r = 12.0 if motor else 22.0     # the motor version opens the center so the disc is visible
    m = [cyl(hub_r, OUT_T + 2, z=z0 - 1)]
    for k in range(K_OUT):
        a = 2 * math.pi * k / K_OUT
        bx = polar(R_OUT, a)
        m.append(cyl(7.0, OUT_T + 2, *bx, z=z0 - 1))
        m.append(bar(polar(hub_r - 1, a), bx, 4, z0 - 1, OUT_T + 2))
        m.append(bar(bx, polar(R_OUT, a + 2 * math.pi / K_OUT), 4, z0 - 1, OUT_T + 2))
        for s in (-1, 1):
            m.append(bar(bx, polar(OUT_PLATE_R - 3, a + s * math.pi / K_OUT), 4, z0 - 1, OUT_T + 2))
    p = p.cut(ring(OUT_PLATE_R - 4, hub_r - 1, OUT_T + 2, z0 - 1).cut(fuse_all(m)))
    if motor:
        hr = 7.0
    else:
        p = p.cut(cyl(CRANK_R + 0.3, OUT_T + 2, z=z0 - 1))   # crank bushing
        hr = 18.5
    for k in range(4):                                        # M4x6 for user-mounted parts
        p = p.cut(cyl(M4_PILOT / 2, OUT_T + 2, *polar(hr, math.pi / 4 + k * math.pi / 2), z=z0 - 1))
    p = p.cut(Part.makeBox(4, 2, 1, V(hr - 2 if not motor else 3, -1, z0 + OUT_T - 1)))  # position marker groove
    pins = [cyl(OPIN_D / 2, z0 - (Z["disc0"] + 0.5), *polar(R_OUT, 2 * math.pi * k / K_OUT), z=Z["disc0"] + 0.5)
            for k in range(K_OUT)]
    return p.fuse(pins).removeSplitter()


# ---------------- Cover ----------------
def make_cover(Z):
    z0 = Z["cov0"]
    # Minimal cover: outer rim (fixes to the frame) + 4 lugs + 7 roller pin pads (the lip inside each pad holds the output plate edge so it cannot come off)
    rim_ri = WALL_RI - 3.0
    # Main plate (thickness COV_T): rim + pads + links + lips -> every inside plan corner gets an R(COVER_FILLET) fillet
    c = ring(WALL_RI - 0.2, rim_ri, COV_T, z0)
    for k in range(N):
        a = 2 * math.pi * k / N
        p = pin_xy(k)
        c = c.fuse(cyl(PAD_R, COV_T, *p, z=z0))                                 # pin pad (1 mm overlap with the rim)
        c = c.fuse(bar(p, polar(COVER_OPEN_R + LIP_W / 2, a), LIP_W, z0, COV_T))  # lip that holds the output plate (up to r41)
    c = c.common(cyl(WALL_RI - 0.2, COV_T, z=z0)).removeSplitter()
    c = concave_fillet(c, COVER_FILLET, COV_T)
    c = c.fuse(ring(FLANGE_RO, rim_ri, FLANGE_T, Z["wall_top"]))
    for x, y in screw_xy():   # neck that links to the lug
        c = c.fuse(bar((0.0, 0.0), (x, y), 2 * LUG_R, Z["wall_top"], FLANGE_T).cut(cyl(WALL_RI, 10, z=Z["wall_top"] - 1)))
    for x, y in screw_xy():
        c = c.fuse(cyl(LUG_R, FLANGE_T, x, y, Z["wall_top"]))
    bz = Z["brg0"] + 5 + 0.2
    for k in range(N):
        x, y = pin_xy(k)
        c = c.fuse(cyl(SHOULDER_D / 2, z0 - bz, x, y, bz))      # holds the roller + guides the output plate edge
        c = c.cut(cyl(8.3 / 2, z0 + COV_T - 0.6 - bz, x, y, bz - 0.01))
    for x, y in screw_xy():
        c = c.cut(cyl(M4_CLEAR / 2, COV_T + 2, x, y, z0 - 1))
    return c.removeSplitter()


# ---------------- Motor stand (printed upside down) ----------------
def make_stand():
    H = STAND_H
    s = ring(STAND_RO, STAND_RI, H, -H)
    nwin = 10
    for k in range(nwin):
        a = 2 * math.pi * (k + 0.5) / nwin
        hd = 9.0
        dia = Part.Face(Part.makePolygon([V(0, 0, hd), V(0, hd, 0), V(0, 0, -hd), V(0, -hd, 0), V(0, 0, hd)]))
        pr = dia.extrude(V(15, 0, 0))
        pr.translate(V(STAND_RI - 5, 0, -H / 2 - 1))
        pr.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(a))
        s = s.cut(pr)
    for a in tab_angles():
        t = bar(polar(TAB_R - 5, a), polar(STAND_RI + 1, a), 11, -2.0, 2.0).common(cyl(STAND_RO, 2, z=-2))
        s = s.fuse(t).cut(cyl(M4_CLEAR / 2, 4, *polar(TAB_R, a), z=-3))
    return s.removeSplitter()


# ---------------- Handle + knob + knob cap ----------------
HANDLE_L = 42.0
KNOB_H = 28.0


def hz(Z):
    h0 = Z["handle0"]
    k0 = h0 + 6.5
    return h0, k0, k0 + KNOB_H + 0.3


def make_handle(Z):
    h0, k0, pin_top = hz(Z)
    hub_h = Z["hex1"] - h0 + 2.0
    h = cyl(11, hub_h, z=h0).fuse(bar((0, 0), (HANDLE_L, 0), 14, h0, 6))
    h = h.cut(hex_prism(HEX_AF + 0.3, hub_h - 1.8, h0 - 0.01))
    h = h.cut(cyl(M4_CLEAR / 2, 5, z=h0 + hub_h - 3))
    h = h.fuse(cyl(6, 0.5, HANDLE_L, 0, h0 + 6))
    h = h.fuse(cyl(7.95 / 2, pin_top - (h0 + 6.5), HANDLE_L, 0, h0 + 6.5))
    h = h.cut(cyl(M4_PILOT / 2, 7, HANDLE_L, 0, pin_top - 7 + 0.01))
    return h.removeSplitter()


def make_knob(Z):
    _, k0, _ = hz(Z)
    k = cyl(11, KNOB_H, HANDLE_L, 0, k0)
    k = k.cut(cyl(4.25, KNOB_H + 2, HANDLE_L, 0, k0 - 1))
    for i in range(12):
        x, y = polar(11.6, 2 * math.pi * i / 12)
        k = k.cut(cyl(1.5, KNOB_H + 2, HANDLE_L + x, y, k0 - 1))
    return k.removeSplitter()


def make_knob_cap(Z):
    _, _, pin_top = hz(Z)
    return cyl(6.5, 1.5, HANDLE_L, 0, pin_top).cut(cyl(M4_CLEAR / 2, 3, HANDLE_L, 0, pin_top - 1))


# ---------------- Reference models ----------------
def bearing688(x, y, z):
    return ring(8.0, 4.0, 5.0, z, x, y)


def make_motor_dummy():
    m = cyl(14, 19, 0, -8, -19)
    m = m.fuse(Part.makeBox(42, 7, 1.0, V(-21, -11.5, -1.0)))
    m = m.fuse(cyl(4.5, 1.5, z=0))
    m = m.fuse(cyl(2.5, 4.0, z=0))
    m = m.fuse(cyl(2.5, 6.0, z=4.0).common(Part.makeBox(6, 3.0, 6.0, V(-3, -1.5, 4.0))))
    m = m.fuse(Part.makeBox(17, 6, 16.5, V(-8.5, -8 - 14 - 5, -17.5)))
    return m


def bolt_dummy(x, y, z_head_bottom, up=True):
    """M4x6 (head 7x4)"""
    if up:
        return cyl(3.5, 4, x, y, z_head_bottom).fuse(cyl(2.0, BOLT_L, x, y, z_head_bottom - BOLT_L))
    return cyl(3.5, 4, x, y, z_head_bottom - 4).fuse(cyl(2.0, BOLT_L, x, y, z_head_bottom))


COL = {
    "Housing": (0.25, 0.45, 0.85), "CycloidDisc": (0.95, 0.55, 0.1),
    "Crank": (0.85, 0.15, 0.15), "OutputPlate": (0.2, 0.7, 0.35),
    "Cover": (0.6, 0.75, 0.95), "Stand": (0.35, 0.35, 0.4),
    "Handle": (0.85, 0.15, 0.15), "Knob": (0.1, 0.1, 0.1), "KnobCap": (0.85, 0.15, 0.15),
    "Bearings688": (0.75, 0.75, 0.78), "Motor": (0.75, 0.75, 0.8), "Bolts": (0.15, 0.15, 0.15),
}


def add(doc, name, shape, transparent=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    if App.GuiUp:
        o.ViewObject.ShapeColor = COL.get(name.split("_")[0], (0.7, 0.7, 0.7))
        o.ViewObject.Transparency = transparent
    return o


def export_stl(shape, path):
    import MeshPart
    for ld in (0.02, 0.01, 0.015, 0.03, 0.05):     # until a closed (watertight) mesh comes out
        m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=ld, AngularDeflection=0.0872665, Relative=False)
        if m.isSolid():
            break
    else:
        print("WARNING: mesh not watertight:", path)
    m.write(path)


def to_bed(shape, flip=False):
    s = shape.copy()
    if flip:
        s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    s.translate(V(0, 0, -s.BoundBox.ZMin))
    return s


def build(motor, export=True):
    tag = "Motor" if motor else "Manual"
    Z = zstack(motor)
    docname = "Cycloid_" + tag
    if docname in App.listDocuments():
        App.closeDocument(docname)
    doc = App.newDocument(docname)

    disc = make_disc()
    parts = {"Housing": make_housing(Z, motor), "CycloidDisc": disc, "Crank": make_crank(Z, motor),
             "OutputPlate": make_output(Z, motor), "Cover": make_cover(Z)}
    add(doc, "Housing", parts["Housing"])
    add(doc, "CycloidDisc", place_disc(disc, Z, motor))
    add(doc, "Crank", parts["Crank"])
    add(doc, "OutputPlate", parts["OutputPlate"])
    add(doc, "Cover", parts["Cover"], 60)

    brg = [bearing688(*pin_xy(k), Z["brg0"]) for k in range(N)]
    brg.append(bearing688(E, 0, Z["pocket0"]))
    bolts = [bolt_dummy(x, y, Z["cov1"]) for x, y in screw_xy()]
    if motor:
        parts["Stand"] = make_stand()
        add(doc, "Stand", parts["Stand"])
        add(doc, "Motor_28BYJ48_ref", make_motor_dummy())
        bolts += [bolt_dummy(sx, -8, -1.0, up=False) for sx in (-17.5, 17.5)]
        bolts += [bolt_dummy(*polar(TAB_R, a), -2.0, up=False) for a in tab_angles()]
    else:
        for n, f in (("Handle", make_handle), ("Knob", make_knob), ("KnobCap", make_knob_cap)):
            parts[n] = f(Z)
            add(doc, n, parts[n])
        h0, k0, pin_top = hz(Z)
        bolts.append(bolt_dummy(0, 0, Z["hex1"] + 2.0))
        bolts.append(bolt_dummy(HANDLE_L, 0, pin_top + 1.5))
    add(doc, "Bearings688_ref", Part.makeCompound(brg))
    add(doc, "Bolts_M4x6_ref", Part.makeCompound(bolts))

    doc.recompute()
    doc.saveAs(os.path.join(OUT_DIR, docname + ".FCStd"))

    if export:
        stl_dir = os.path.join(OUT_DIR, "STL_" + tag)
        os.makedirs(stl_dir, exist_ok=True)
        for f in os.listdir(stl_dir):
            if f.lower().endswith(".stl"):
                os.remove(os.path.join(stl_dir, f))
        flip = {"OutputPlate": True, "Cover": True, "Stand": True}
        for name, shp in parts.items():
            export_stl(to_bed(shp, flip.get(name, False)), os.path.join(stl_dir, name + ".stl"))
    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.ActiveDocument.ActiveView.viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")
    vol = {n: round(s.Volume / 1000.0, 1) for n, s in parts.items()}
    print(tag, "volume cm3:", vol, "total", round(sum(vol.values()), 1),
          "| 688:", len(brg), "| M4x6:", len(bolts))
    return doc, parts


# ================= Motor version (shares parts with the manual version) =================
# Shared: Housing / CycloidDisc / Crank / OutputPlate / Cover
# The motor hangs upside down on the bridge and its shaft goes straight into the double-D hole inside the crank hex (no coupler)
# Motor-only part: MotorBridge
FOOT_T = 2.0          # bridge leg base (bolt 6 = 2 + 4 housing lug)
LEG_RO, LEG_RI = 7.0, 4.2
WEB_T = 5.0
HUB_R = 26.0
ARM_W = 14.0
PLATE_T = 5.0          # motor ear (1) + plate (5) = bolt 6
ROUND_R = 4.0          # plan-view fillet


def motor_ears():
    bx, by = polar(8.0, MOTOR_DIR)
    ex, ey = polar(17.5, MOTOR_DIR + math.pi / 2)
    return [(bx + ex, by + ey), (bx - ex, by - ey)]


def motor_z(Z):
    face = Z["hex1"] + 2.0          # motor boss (1.5) + 0.5 clearance; the shaft tip sits 0.5 above the crank hole bottom
    return {"face": face, "plate0": face - PLATE_T}


def make_bridge(Z):
    M = motor_z(Z)
    p0, p1 = M["plate0"], M["face"]
    zf = Z["wall_top"]
    z_low = Z["cov1"] + 0.6
    r_leg_in = BR_POS_R - LEG_RO + 0.3          # outside the cover rim (62.5)

    # 1) Plate: hub + arms + leg circles -> plan-view fillet (R4)
    plan = [cyl(HUB_R, 1)]
    for x, y in bridge_xy():
        plan.append(bar((0, 0), (x, y), ARM_W, 0, 1))
        plan.append(cyl(LEG_RO, 1, x, y))
    sec = fuse_all(plan).slice(V(0, 0, 1), 0.5)
    face = Part.Face(sorted(sec, key=lambda w: -w.BoundBox.DiagonalLength)[0])
    face = face.makeOffset2D(ROUND_R, join=0).makeOffset2D(-ROUND_R, join=0)
    face.translate(V(0, 0, p0 - 0.5))
    b = face.extrude(V(0, 0, PLATE_T))

    # 2) Legs
    for x, y in bridge_xy():
        b = b.fuse(cyl(LEG_RO, p1 - zf, x, y, zf))

    # 3) Arch ribs (R curves that join the plate tangentially and drop vertically onto the legs)
    r_in = 12.0
    arc = [(r_in + (r_leg_in - r_in) * math.sin(t), z_low + (p0 - z_low) * math.cos(t))
           for t in [i * (math.pi / 2) / 24 for i in range(25)]]
    pts = [(r_in, p1), (BR_POS_R, p1), (BR_POS_R, zf), (r_leg_in, zf)] + arc[::-1]
    wf = Part.Face(Part.makePolygon([V(x, -WEB_T / 2, z) for x, z in pts + pts[:1]]))
    web = wf.extrude(V(0, WEB_T, 0))
    for x, y in bridge_xy():
        w = web.copy()
        w.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(y, x)))
        b = b.fuse(w)

    # 4) Ring ribs (hub rim + around the shaft hole)
    b = b.fuse(ring(HUB_R, HUB_R - 3, 4.0, p0 - 4.0))
    b = b.fuse(ring(12.5, 9.5, 4.0, p0 - 4.0))

    # 5) Holes
    for x, y in bridge_xy():
        b = b.cut(cyl(LEG_RI, p1 - zf - FOOT_T + 1, x, y, zf + FOOT_T))    # wrench access
        b = b.cut(cyl(M4_CLEAR / 2, FOOT_T + 2, x, y, zf - 1))
    b = b.cut(cyl(7.0, PLATE_T + 10, z=p0 - 6))                            # crank hex + motor boss
    for ex, ey in motor_ears():
        b = b.cut(cyl(M4_PILOT / 2, PLATE_T + 2, ex, ey, p0 - 1))
    for a in (MOTOR_DIR, MOTOR_DIR + math.pi):                             # hub lightening windows
        b = b.cut(cyl(3.5, PLATE_T + 2, *polar(17.0, a), z=p0 - 1))
    return b.removeSplitter()


def motor_dummy_top(Z):
    m = make_motor_dummy()
    m.rotate(V(0, 0, 0), V(1, 0, 0), 180)       # shaft below, body above, body center (0, +8)
    m.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(MOTOR_DIR) - 90)
    m.translate(V(0, 0, motor_z(Z)["face"]))
    return m


def build_motor_shared():
    Z = zstack(False)
    M = motor_z(Z)
    docname = "Cycloid_Motor"
    if docname in App.listDocuments():
        App.closeDocument(docname)
    doc = App.newDocument(docname)
    add(doc, "Housing", make_housing(Z, False))
    add(doc, "CycloidDisc", place_disc(make_disc(), Z, False))
    add(doc, "Crank", make_crank(Z, False))
    add(doc, "OutputPlate", make_output(Z, False))
    add(doc, "Cover", make_cover(Z), 60)
    bridge = make_bridge(Z)
    add(doc, "MotorBridge", bridge, 30)
    add(doc, "Motor_28BYJ48_ref", motor_dummy_top(Z))
    brg = [bearing688(*pin_xy(k), Z["brg0"]) for k in range(N)]
    brg.append(bearing688(E, 0, Z["pocket0"]))
    bolts = [bolt_dummy(x, y, Z["cov1"]) for x, y in screw_xy()]
    bolts += [bolt_dummy(x, y, Z["wall_top"] + FOOT_T) for x, y in bridge_xy()]
    bolts += [bolt_dummy(ex, ey, M["face"] + 1.0) for ex, ey in motor_ears()]
    add(doc, "Bearings688_ref", Part.makeCompound(brg))
    add(doc, "Bolts_M4x6_ref", Part.makeCompound(bolts))
    doc.recompute()
    doc.saveAs(os.path.join(OUT_DIR, docname + ".FCStd"))
    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.ActiveDocument.ActiveView.viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")
    print("Motor: bridge cm3", round(bridge.Volume / 1000, 1), "| face z", M["face"],
          "| 688:", len(brg), "| M4x6:", len(bolts))
    return bridge


# ================= STL export =================
#  STL_Common : shared by both versions   STL_Manual : manual only   STL_Motor : motor only
#  CycloidDisc was already printed -> copy the existing file as-is (check the shape is identical)
def export_all(manual_parts, bridge):
    import shutil, filecmp
    d_common = os.path.join(OUT_DIR, "STL_Common")
    d_manual = os.path.join(OUT_DIR, "STL_Manual")
    d_motor = os.path.join(OUT_DIR, "STL_Motor")
    for d in (d_common, d_manual, d_motor):
        os.makedirs(d, exist_ok=True)
    printed_disc = os.path.join(d_manual, "CycloidDisc.stl")
    if not os.path.exists(printed_disc):
        printed_disc = os.path.join(d_common, "CycloidDisc.stl")
    tmp = os.path.join(OUT_DIR, "_disc_check.stl")
    export_stl(to_bed(manual_parts["CycloidDisc"]), tmp)
    same = filecmp.cmp(tmp, printed_disc, shallow=False)
    os.remove(tmp)
    print("CycloidDisc identical to printed:", same)
    if os.path.abspath(printed_disc) != os.path.abspath(os.path.join(d_common, "CycloidDisc.stl")):
        shutil.copy2(printed_disc, os.path.join(d_common, "CycloidDisc.stl"))
    for d in (d_manual, d_motor):
        for f in os.listdir(d):
            if f.lower().endswith(".stl"):
                os.remove(os.path.join(d, f))
    flip = {"OutputPlate": True, "Cover": True}
    for n in ("Housing", "Crank", "OutputPlate", "Cover"):
        export_stl(to_bed(manual_parts[n], flip.get(n, False)), os.path.join(d_common, n + ".stl"))
    for n in ("Handle", "Knob", "KnobCap"):
        export_stl(to_bed(manual_parts[n]), os.path.join(d_manual, n + ".stl"))
    export_stl(to_bed(bridge, True), os.path.join(d_motor, "MotorBridge.stl"))   # plate on the bed


_, manual_parts = build(False, export=False)
bridge = build_motor_shared()
export_all(manual_parts, bridge)
print("DONE")


