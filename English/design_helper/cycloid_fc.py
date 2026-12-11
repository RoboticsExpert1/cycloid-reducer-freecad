# -*- coding: utf-8 -*-
"""Builds the FreeCAD model by feeding new numbers into the real design script (cycloid_drive.py).

- The original design files (.FCStd) and STLs are never touched: everything goes into a new document "Cycloid_Param", which is not saved.
"""
import math, os, re, time

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(os.path.dirname(HERE), "cycloid_drive.py")
DOC = "Cycloid_Param"


def load_design(ratio, R, rr, e):
    src = open(DESIGN, encoding="utf-8-sig").read()
    src = src.split("\n_, manual_parts = build(")[0]          # drop the original's save/export part and keep only the functions
    subs = {"N": ratio + 1, "R": float(R), "E": float(e), "RR": float(rr)}
    for k, v in subs.items():
        src, n = re.subn(r"^%s\s*=\s*[0-9.]+" % k, "%s = %r" % (k, v), src, count=1, flags=re.M)
        assert n == 1, k
    ns = {"__file__": DESIGN, "__name__": "cycloid_design"}
    exec(compile(src, DESIGN, "exec"), ns)
    # make the reference bearing shape follow the roller size too
    ns["bearing688"] = lambda x, y, z: ns["ring"](float(rr), 4.0, 5.0, z, x, y)
    return ns


PARTS = [  # (name, builder function, transparency)  in the order parts appear on screen
    ("Housing", lambda d, Z: d["make_housing"](Z, False), 0),
    ("Bearings688_ref", None, 0),
    ("CycloidDisc", lambda d, Z: d["place_disc"](d["make_disc"](), Z, False), 0),
    ("Crank", lambda d, Z: d["make_crank"](Z, False), 0),
    ("OutputPlate", lambda d, Z: d["make_output"](Z, False), 0),
    ("Cover", lambda d, Z: d["make_cover"](Z), 60),
    ("Handle", lambda d, Z: d["make_handle"](Z), 0),
    ("Knob", lambda d, Z: d["make_knob"](Z), 0),
    ("KnobCap", lambda d, Z: d["make_knob_cap"](Z), 0),
]


def build(ratio, R, rr, e, gui=True, progress=None):
    """Calls progress(i, n, part_name) for every part. Returns the elapsed time in seconds."""
    import FreeCAD as App
    import Part
    t0 = time.time()
    d = load_design(ratio, R, rr, e)
    Z = d["zstack"](False)
    if DOC in App.listDocuments():
        App.closeDocument(DOC)
    doc = App.newDocument(DOC)
    gui = gui and App.GuiUp
    if gui:
        import FreeCADGui as Gui
        # set the camera up front for an empty document (avoids a sudden zoom on the first part)
        Gui.updateGui()
        v = Gui.ActiveDocument.ActiveView
        v.viewIsometric()
        box = Part.makeBox(2 * (R + rr + 18), 2 * (R + rr + 18), 75,
                           App.Vector(-(R + rr + 18), -(R + rr + 18), 0))
        tmp = doc.addObject("Part::Feature", "_frame")
        tmp.Shape = box
        tmp.ViewObject.Visibility = True
        tmp.ViewObject.DisplayMode = "Shaded"
        tmp.ViewObject.Transparency = 100
        Gui.updateGui()
        Gui.SendMsgToActiveView("ViewFit")
        doc.removeObject("_frame")
        Gui.updateGui()
    n = len(PARTS)
    for i, (name, fn, tr) in enumerate(PARTS):
        if progress:
            progress(i, n, name)
        if fn is None:
            shp = Part.makeCompound([d["bearing688"](*d["pin_xy"](k), Z["brg0"]) for k in range(d["N"])])
        else:
            shp = fn(d, Z)
        d["add"](doc, name, shp, tr)
        doc.recompute()
        if gui:
            Gui.updateGui()
    if gui:
        Gui.updateGui()
    if progress:
        progress(n, n, "")
    return time.time() - t0


