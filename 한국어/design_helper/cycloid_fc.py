# -*- coding: utf-8 -*-
"""실제 설계 스크립트(cycloid_drive.py)에 숫자만 바꿔 넣어 FreeCAD 모델을 만든다.

- 원본 설계 파일(.FCStd)과 STL은 건드리지 않는다: 새 문서 "Cycloid_Param" 에만 만들고 저장하지 않는다.
"""
import math, os, re, time

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(os.path.dirname(HERE), "cycloid_drive.py")
DOC = "Cycloid_Param"


def load_design(ratio, R, rr, e):
    src = open(DESIGN, encoding="utf-8-sig").read()
    src = src.split("\n_, manual_parts = build(")[0]          # 원본의 저장·내보내기 실행부는 빼고 함수만
    subs = {"N": ratio + 1, "R": float(R), "E": float(e), "RR": float(rr)}
    for k, v in subs.items():
        src, n = re.subn(r"^%s\s*=\s*[0-9.]+" % k, "%s = %r" % (k, v), src, count=1, flags=re.M)
        assert n == 1, k
    ns = {"__file__": DESIGN, "__name__": "cycloid_design"}
    exec(compile(src, DESIGN, "exec"), ns)
    # 참고용 베어링 모양도 롤러 크기를 따라가게
    ns["bearing688"] = lambda x, y, z: ns["ring"](float(rr), 4.0, 5.0, z, x, y)
    return ns


PARTS = [  # (이름, 만드는 함수, 투명도)  화면에 하나씩 나타나는 순서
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
    """progress(i, n, 부품이름) 를 부품마다 부른다. 걸린 시간(초)을 돌려준다."""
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
        # 빈 문서일 때 미리 카메라를 잡아 둔다 (첫 부품에서 확 확대되는 것 방지)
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


