# Numerical check of the cycloidal profile (runs without FreeCAD)
import math

N = 7           # 7 rollers (688) -> 6 disc lobes, 6:1 ratio
R = 50.0        # roller pitch radius
E = 3.5         # eccentricity
RR = 8.0        # 688 bearing outer diameter 16 / 2
CLR = 0.15      # output clearance (profile is offset inward by this much)
RR_EFF = RR + CLR


def profile(t, rr=RR_EFF):
    psi = math.atan2(math.sin((1 - N) * t), R / (E * N) - math.cos((1 - N) * t))
    x = R * math.cos(t) - rr * math.cos(t + psi) - E * math.cos(N * t)
    y = -R * math.sin(t) + rr * math.sin(t + psi) + E * math.sin(N * t)
    return x, y


M = 24000
pts = [profile(2 * math.pi * i / M) for i in range(M)]
rs = [math.hypot(*p) for p in pts]
print("disc OD = %.3f  root D = %.3f" % (2 * max(rs), 2 * min(rs)))

# 1) Loop/undercut check: the tangent direction must never reverse
bad = 0
for i in range(M):
    a, b, c = pts[i - 1], pts[i], pts[(i + 1) % M]
    t1 = (b[0] - a[0], b[1] - a[1])
    t2 = (c[0] - b[0], c[1] - b[1])
    if t1[0] * t2[0] + t1[1] * t2[1] < 0:
        bad += 1
print("tangent reversals (undercut):", bad)

# 2) Meshing check: at eccentric angle theta the minimum distance to every pin must equal RR_EFF
for sign in (1, -1):
    worst = 0
    for th in [k * 0.37 for k in range(17)]:
        cx, cy = E * math.cos(th), E * math.sin(th)
        al = sign * th / (N - 1)
        ca, sa = math.cos(al), math.sin(al)
        wp = [(cx + ca * x - sa * y, cy + sa * x + ca * y) for x, y in pts[::4]]
        for k in range(N):
            px, py = R * math.cos(2 * math.pi * k / N), R * math.sin(2 * math.pi * k / N)
            d = min(math.hypot(px - x, py - y) for x, y in wp)
            worst = max(worst, abs(d - RR_EFF))
    print("rotation sign %+d : max |dist - Rr| = %.4f mm" % (sign, worst))


