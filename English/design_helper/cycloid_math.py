# -*- coding: utf-8 -*-
"""Cycloidal disc curve + design feasibility checks (works without FreeCAD)

Inputs
  ratio : reduction ratio (number of disc lobes). Roller count N = ratio + 1
  R     : roller pitch radius [mm]
  rr    : roller radius [mm] (before the CLR clearance is applied)
  e     : eccentricity [mm]
"""
import math

CLR = 0.15        # same profile clearance as cycloid_drive.py
K_OUT = 6         # number of output pins
R_OUT = 26.0      # output pin pitch radius
OPIN_D = 10.0     # output pin diameter

DEFAULT = {"ratio": 6, "R": 50.0, "rr": 8.0, "e": 3.5}   # values of the real design


def profile(ratio, R, rr, e, n_per_lobe=120):
    """Disc outline points [(x, y)] and the roller-center locus (trochoid) points"""
    N = ratio + 1
    r = rr + CLR
    M = ratio * n_per_lobe
    pts, tro = [], []
    for i in range(M):
        t = 2 * math.pi * i / M
        psi = math.atan2(math.sin((1 - N) * t), R / (e * N) - math.cos((1 - N) * t))
        tx = R * math.cos(t) - e * math.cos(N * t)
        ty = -R * math.sin(t) + e * math.sin(N * t)
        tro.append((tx, ty))
        pts.append((tx - r * math.cos(t + psi), ty + r * math.sin(t + psi)))
    return pts, tro


def check(ratio, R, rr, e):
    """Is the design feasible? Returns: dict(ok, rho_min, items=[(ok, message)], undercut=[point index])"""
    N = ratio + 1
    r = rr + CLR
    items = []

    # 1) With too much eccentricity the curve itself loops (needs R > e*N)
    loop_ok = R > e * N * 1.02
    items.append((loop_ok, "eccentricity x roller count < pitch radius  (%.1f < %.1f)" % (e * N, R)))

    # 2) Undercut: if the roller radius exceeds the curve's (roller-center locus) minimum radius of curvature, the roller digs into the curve
    rho_min = float("inf")
    bad = []
    pts, tro = profile(ratio, R, rr, e) if loop_ok else ([], [])
    M = len(tro)
    for i in range(M):
        (x0, y0), (x1, y1), (x2, y2) = tro[i - 1], tro[i], tro[(i + 1) % M]
        dx, dy = (x2 - x0) / 2, (y2 - y0) / 2
        ddx, ddy = x2 - 2 * x1 + x0, y2 - 2 * y1 + y0
        sp = math.hypot(dx, dy)
        if sp < 1e-12:
            continue
        # normal component of the curvature vector (toward the roller = toward the disc outline)
        nx, ny = (pts[i][0] - x1) / r, (pts[i][1] - y1) / r
        cross = dx * ddy - dy * ddx
        kappa = cross / sp ** 3                              # signed curvature
        tx, ty = dx / sp, dy / sp
        kx, ky = -ty * kappa, tx * kappa                     # curvature vector
        kn = kx * nx + ky * ny
        if kn > 1e-9:
            rho = 1.0 / kn
            rho_min = min(rho_min, rho)
            if rho < r:
                bad.append(i)
    cut_ok = loop_ok and not bad
    if loop_ok:
        items.append((cut_ok, "curve min. radius of curvature %.1f mm > roller radius %.1f mm" % (rho_min, r)))
    else:
        items.append((False, "min. radius of curvature cannot be computed (the curve loops)"))

    # 3) Neighbouring rollers do not touch
    gap = 2 * R * math.sin(math.pi / N) - 2 * rr
    items.append((gap > 1.0, "gap between neighbouring rollers %.1f mm" % gap))

    # 4) The output pin holes fit inside the disc
    hole_r = (OPIN_D + 2 * e + 0.4) / 2
    root = min(math.hypot(x, y) for x, y in pts) if pts else 0.0
    wall = root - (R_OUT + hole_r)
    items.append((wall > 2.0, "wall outside the output pin holes %.1f mm" % wall))

    ok = all(o for o, _ in items)
    return {"ok": ok, "rho_min": rho_min, "items": items, "undercut": bad,
            "N": N, "hole_d": 2 * hole_r}


if __name__ == "__main__":
    import sys
    for ratio, R, rr, e in [(6, 50, 8, 3.5), (10, 50, 8, 3.5), (10, 50, 8, 2.5), (10, 50, 8, 4.3),
                            (10, 50, 6, 2.5), (8, 50, 8, 3.0), (12, 50, 6, 2.0), (6, 50, 8, 5.5), (6, 50, 8, 6.5)]:
        c = check(ratio, R, rr, e)
        print(ratio, R, rr, e, "OK" if c["ok"] else "NG", round(c["rho_min"], 2), len(c["undercut"]),
              [s for o, s in c["items"] if not o])
