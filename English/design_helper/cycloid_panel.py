# -*- coding: utf-8 -*-
r"""Cycloidal reducer design helper - a panel that opens inside FreeCAD.
Made by Sucheol Lee (YouTube @robotics_expert - https://youtube.com/@robotics_expert)

Run it from the FreeCAD Python console:
    p = r"<path to repo>\design_helper\cycloid_panel.py"
    exec(open(p, encoding="utf-8").read(), {"__file__": p, "__name__": "__main__"})
  - Pick ratio, roller radius, eccentricity and pitch radius with sliders
  - The preview shows the disc actually meshing, plus whether the design is feasible (undercut etc.)
  - [Apply to FreeCAD] feeds only the chosen values into the real design script (cycloid_drive.py) and builds the model
"""
import math, os, sys, time, importlib

AUTHOR = "Sucheol Lee"
YOUTUBE_URL = "https://youtube.com/@robotics_expert"

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    raise RuntimeError("When running cycloid_panel.py via exec, pass __file__ (see the README)")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import cycloid_math as CM
import cycloid_fc as CF
importlib.reload(CM)
importlib.reload(CF)

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui
try:
    from PySide import QtWidgets
except ImportError:
    QtWidgets = QtGui

C_BG = "#24272c"
C_CARD = "#2f333a"
C_TXT = "#eceef1"
C_SUB = "#9aa1ab"
C_ACC = "#f08c1a"      # disc color (same orange as the model)
C_OK = "#4cc38a"
C_NG = "#ff5a52"

SLIDERS = [  # key, name, min, max, step, display format
    ("ratio", "Ratio", 5, 12, 1, "%d : 1"),
    ("rr", "Roller radius", 5.0, 10.0, 0.5, "%.1f mm"),
    ("e", "Eccentricity", 1.5, 6.0, 0.1, "%.1f mm"),
    ("R", "Roller pitch radius", 40.0, 60.0, 1.0, "%.0f mm"),
]


class Preview(QtWidgets.QWidget):
    """Disc, rollers and output pin holes. As the crank turns, the disc meshes and rotates like the real thing."""

    def __init__(self, panel):
        super().__init__()
        self.panel = panel
        self.phi = 0.0
        self.setMinimumHeight(200)
        self.cache = None
        t = QtCore.QTimer(self)
        t.timeout.connect(self.tick)
        t.start(33)
        self._t = t

    def tick(self):
        self.phi += 0.045
        self.update()

    def invalidate(self):
        self.cache = None
        self.update()

    def paintEvent(self, ev):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QtGui.QColor(C_CARD))
        v = self.panel.values()
        ratio, R, rr, e = v["ratio"], v["R"], v["rr"], v["e"]
        chk = self.panel.result
        sc = (min(w, h) / 2 - 18) / (R + rr + 4)
        cx, cy = w / 2, h / 2
        N = ratio + 1

        def P(x, y):
            return QtCore.QPointF(cx + x * sc, cy - y * sc)

        # rollers (fixed)
        p.setPen(QtGui.QPen(QtGui.QColor("#c9ced6"), 2))
        p.setBrush(QtGui.QColor("#555b64"))
        for k in range(N):
            a = 2 * math.pi * k / N
            p.drawEllipse(P(R * math.cos(a), R * math.sin(a)), rr * sc, rr * sc)

        # disc: its center orbits on the eccentric circle while it spins the opposite way by 1/ratio
        if self.cache is None:
            if chk["ok"] or chk["items"][0][0]:
                self.cache = CM.profile(ratio, R, rr, e, 60)[0]
            else:
                self.cache = []
        phi = self.phi
        a = -phi / ratio
        ca, sa = math.cos(a), math.sin(a)
        ox, oy = e * math.cos(phi), e * math.sin(phi)

        def Q(x, y):
            return P(x * ca - y * sa + ox, x * sa + y * ca + oy)

        if self.cache:
            path = QtGui.QPainterPath()
            path.moveTo(Q(*self.cache[0]))
            for x, y in self.cache[1:]:
                path.lineTo(Q(x, y))
            path.closeSubpath()
            hole_r = chk["hole_d"] / 2
            for k in range(CM.K_OUT):
                b = 2 * math.pi * k / CM.K_OUT
                c = Q(CM.R_OUT * math.cos(b), CM.R_OUT * math.sin(b))
                path.addEllipse(c, hole_r * sc, hole_r * sc)
            fill = QtGui.QColor(C_ACC if chk["ok"] else "#8a4a44")
            fill.setAlpha(235)
            p.setPen(QtGui.QPen(QtGui.QColor("#ffd29a" if chk["ok"] else C_NG), 2))
            p.setBrush(fill)
            path.setFillRule(QtCore.Qt.OddEvenFill)
            p.drawPath(path)
            # mark the undercut locations
            if chk["undercut"]:
                p.setPen(QtGui.QPen(QtGui.QColor(C_NG), 7, QtCore.Qt.SolidLine, QtCore.Qt.RoundCap))
                for i in chk["undercut"][::3]:
                    j = int(i * 60 / 120)
                    if j < len(self.cache):
                        p.drawPoint(Q(*self.cache[j]))
            # output pins (fixed to the output plate, they do not orbit -> they follow only the disc's rotation)
            p.setPen(QtCore.Qt.NoPen)
            p.setBrush(QtGui.QColor("#4fb36b"))
            for k in range(CM.K_OUT):
                b = 2 * math.pi * k / CM.K_OUT + a
                p.drawEllipse(P(CM.R_OUT * math.cos(b), CM.R_OUT * math.sin(b)),
                              CM.OPIN_D / 2 * sc, CM.OPIN_D / 2 * sc)
        # eccentric crank
        p.setPen(QtGui.QPen(QtGui.QColor("#ff6b5e"), 3))
        p.setBrush(QtCore.Qt.NoBrush)
        p.drawLine(P(0, 0), P(ox, oy))
        p.setBrush(QtGui.QColor("#ff6b5e"))
        p.drawEllipse(P(0, 0), 4, 4)
        p.drawEllipse(P(ox, oy), 4, 4)
        p.end()


class Panel(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("CycloidHelper")
        self.setStyleSheet(
            "QWidget#CycloidHelper{background:%s;} QLabel{color:%s;}" % (C_BG, C_TXT))
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(14, 8, 14, 8)
        lay.setSpacing(4)

        t = QtWidgets.QLabel("Cycloidal Reducer Design Helper")
        t.setStyleSheet("font-size:15pt; font-weight:700;")
        by = QtWidgets.QLabel("Made by  " + AUTHOR + " · @robotics_expert")
        by.setStyleSheet("font-size:10pt; color:%s;" % C_SUB)
        yt = QtWidgets.QPushButton("▶  Open YouTube channel")
        yt.setCursor(QtCore.Qt.PointingHandCursor)
        yt.setMinimumHeight(30)
        yt.setStyleSheet(
            "QPushButton{font-size:10.5pt;font-weight:700;color:#ffffff;background:#d62d20;border:none;border-radius:6px;padding:2px 12px;}"
            "QPushButton:pressed{background:#a8211a;}")
        yt.clicked.connect(lambda: QtGui.QDesktopServices.openUrl(QtCore.QUrl(YOUTUBE_URL)))
        head = QtWidgets.QHBoxLayout()
        head.addWidget(t)
        head.addStretch(1)
        head.addWidget(yt)
        lay.addLayout(head)
        lay.addWidget(by)


        grid = QtWidgets.QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(2)
        lay.addLayout(grid)
        self.sl, self.val = {}, {}
        for row, (key, name, lo, hi, step, fmt) in enumerate(SLIDERS):
            lb = QtWidgets.QLabel(name)
            lb.setStyleSheet("font-size:11pt;")
            vl = QtWidgets.QLabel()
            vl.setStyleSheet("font-size:13pt; font-weight:700; color:%s;" % C_ACC)
            vl.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
            vl.setMinimumWidth(92)
            grid.addWidget(lb, row, 0)
            grid.addWidget(vl, row, 2)
            sl = QtWidgets.QSlider(QtCore.Qt.Horizontal)
            sl.setMinimumHeight(30)
            grid.addWidget(sl, row, 1)
            sl.setRange(0, int(round((hi - lo) / step)))
            sl.setStyleSheet(
                "QSlider::groove:horizontal{height:8px;background:#454a52;border-radius:4px;}"
                "QSlider::sub-page:horizontal{background:%s;border-radius:4px;}"
                "QSlider::handle:horizontal{background:#ffffff;width:22px;margin:-8px 0;border-radius:11px;}" % C_ACC)
            sl.valueChanged.connect(self.changed)
            self.sl[key] = (sl, lo, step)
            self.val[key] = (vl, fmt)

        self.preview = Preview(self)
        lay.addWidget(self.preview, 1)

        self.checks = []
        for _ in range(4):
            c = QtWidgets.QLabel()
            c.setStyleSheet("font-size:10pt;")
            lay.addWidget(c)
            self.checks.append(c)
        self.verdict = QtWidgets.QLabel()
        self.verdict.setStyleSheet("font-size:12.5pt; font-weight:700;")
        lay.addWidget(self.verdict)

        self.btn = QtWidgets.QPushButton("Apply to FreeCAD  ▶")
        self.btn.setMinimumHeight(44)
        self.btn.setStyleSheet(
            "QPushButton{font-size:14pt;font-weight:700;color:#1d1f23;background:%s;border:none;border-radius:8px;}"
            "QPushButton:pressed{background:#c56f0f;}"
            "QPushButton:disabled{background:#4a4f57;color:#8b919a;}" % C_ACC)
        self.btn.clicked.connect(self.apply)
        lay.addWidget(self.btn)
        self.status = QtWidgets.QLabel(" ")
        self.status.setStyleSheet("font-size:10.5pt; color:%s;" % C_SUB)
        lay.addWidget(self.status)

        self.result = None
        self.set_values(CM.DEFAULT)

    # ---- values ----
    def values(self):
        out = {}
        for k, (sl, lo, step) in self.sl.items():
            v = lo + sl.value() * step
            out[k] = int(round(v)) if k == "ratio" else round(v, 2)
        return out

    def set_values(self, d):
        for k, v in d.items():
            sl, lo, step = self.sl[k]
            sl.blockSignals(True)
            sl.setValue(int(round((v - lo) / step)))
            sl.blockSignals(False)
        self.changed()

    def changed(self, *_):
        v = self.values()
        for k, (lb, fmt) in self.val.items():
            lb.setText(fmt % v[k])
        r = CM.check(v["ratio"], v["R"], v["rr"], v["e"])
        self.result = r
        for c, (ok, txt) in zip(self.checks, r["items"]):
            c.setText(("✔  " if ok else "✖  ") + txt)
            c.setStyleSheet("font-size:10pt; color:%s;" % (C_OK if ok else C_NG))
        if r["ok"]:
            self.verdict.setText("Feasible  ·  %d rollers, %d disc lobes" % (r["N"], v["ratio"]))
            self.verdict.setStyleSheet("font-size:12.5pt; font-weight:700; color:%s;" % C_OK)
        else:
            why = "The roller digs into the curve (undercut)" if r["undercut"] or not r["items"][0][0] else "The dimensions do not fit"
            self.verdict.setText("Not feasible  ·  " + why)
            self.verdict.setStyleSheet("font-size:12.5pt; font-weight:700; color:%s;" % C_NG)
        self.btn.setEnabled(r["ok"])
        self.preview.invalidate()

    # ---- apply ----
    def apply(self):
        v = self.values()
        if not self.result["ok"]:
            return
        self.btn.setEnabled(False)

        def prog(i, n, name):
            if i < n:
                self.status.setText("Building model …  %d / %d   %s" % (i + 1, n, name))
            QtWidgets.QApplication.processEvents()

        try:
            dt = CF.build(v["ratio"], v["R"], v["rr"], v["e"], progress=prog)
            self.status.setText("Done  ·  %d : 1  ·  %d rollers  ·  %.1f s" % (v["ratio"], v["ratio"] + 1, dt))
        except Exception as ex:
            self.status.setText("Build failed: %s" % ex)
            App.Console.PrintError("cycloid helper: %s\n" % ex)
        self.btn.setEnabled(self.result["ok"])

    # ---- automatic demo (for screen recording) ----
    def slide(self, key, target, secs, then):
        sl, lo, step = self.sl[key]
        a, b = sl.value(), int(round((target - lo) / step))
        steps = max(1, int(secs * 30))
        st = {"i": 0}
        tm = QtCore.QTimer(self)

        def go():
            st["i"] += 1
            u = st["i"] / steps
            u = u * u * (3 - 2 * u)
            sl.setValue(int(round(a + (b - a) * u)))
            if st["i"] >= steps:
                tm.stop()
                then()
        tm.timeout.connect(go)
        tm.start(33)
        self._tm = tm

    def press(self, then):
        self.btn.setDown(True)

        def up():
            self.btn.setDown(False)
            self.btn.click()
            QtCore.QTimer.singleShot(2500, then)
        QtCore.QTimer.singleShot(350, up)

    def run(self, steps, done=None):
        steps = list(steps)

        def nxt():
            if not steps:
                if done:
                    done()
                return
            s = steps.pop(0)
            if s[0] == "wait":
                QtCore.QTimer.singleShot(int(s[1] * 1000), nxt)
            elif s[0] == "slide":
                self.slide(s[1], s[2], s[3], nxt)
            elif s[0] == "apply":
                self.press(nxt)
        nxt()


DEMO = [
    ("wait", 2.0),
    ("apply",),                    # 1) the real design values (6:1)
    ("wait", 2.0),
    ("slide", "ratio", 10, 2.5),   # 2) change only the ratio to 10:1
    ("wait", 1.5),
    ("apply",),
    ("wait", 2.0),
    ("slide", "e", 4.3, 3.0),      # 3) raise the eccentricity -> undercut warning
    ("wait", 2.5),
    ("slide", "e", 3.0, 2.0),      #    lower it again -> passes
    ("wait", 1.0),
    ("slide", "rr", 6.5, 1.5),     #    make the rollers a bit smaller too
    ("wait", 1.5),
    ("apply",),
    ("wait", 3.0),
]


def show():
    mw = Gui.getMainWindow()
    old = mw.findChild(QtWidgets.QDockWidget, "CycloidHelperDock")
    if old:
        old.close()
        old.setParent(None)
        old.deleteLater()
    dock = QtWidgets.QDockWidget("Pick the values; only those values are fed into the real design script to build the model", mw)
    dock.setObjectName("CycloidHelperDock")
    panel = Panel()
    dock.setWidget(panel)
    dock.setMinimumWidth(540)
    mw.addDockWidget(QtCore.Qt.RightDockWidgetArea, dock)
    dock.show()
    App._cycloid_panel = panel
    return panel


if __name__ in ("__main__", "cycloid_panel") or True:
    _p = show()
