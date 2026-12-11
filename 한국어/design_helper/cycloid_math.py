# -*- coding: utf-8 -*-
"""사이클로이드 디스크 곡선 계산 + 설계 가능 여부 검사 (FreeCAD 없이도 동작)

입력
  ratio : 감속비 (디스크 로브 수). 롤러 수 N = ratio + 1
  R     : 롤러 피치원 반지름 [mm]
  rr    : 롤러 반지름 [mm] (공차 CLR 포함 전 값)
  e     : 편심량 [mm]
"""
import math

CLR = 0.15        # cycloid_drive.py 와 같은 프로파일 공차
K_OUT = 6         # 출력핀 개수
R_OUT = 26.0      # 출력핀 피치원 반지름
OPIN_D = 10.0     # 출력핀 지름

DEFAULT = {"ratio": 6, "R": 50.0, "rr": 8.0, "e": 3.5}   # 실제 설계값


def profile(ratio, R, rr, e, n_per_lobe=120):
    """디스크 외곽선 점들 [(x, y)] 과 롤러 중심 궤적(트로코이드) 점들"""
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
    """설계 가능 여부. 반환: dict(ok, rho_min, items=[(ok, 문장)], undercut=[점 index])"""
    N = ratio + 1
    r = rr + CLR
    items = []

    # 1) 편심이 너무 크면 곡선 자체가 꼬인다 (R > e*N)
    loop_ok = R > e * N * 1.02
    items.append((loop_ok, "편심 × 롤러 수 < 피치원 반지름  (%.1f < %.1f)" % (e * N, R)))

    # 2) 언더컷: 롤러 반지름이 곡선(롤러 중심 궤적)의 최소 곡률 반경보다 크면 곡선을 파고든다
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
        # 곡률 벡터의 법선 성분 (롤러 쪽 방향 = 디스크 외곽선 쪽)
        nx, ny = (pts[i][0] - x1) / r, (pts[i][1] - y1) / r
        cross = dx * ddy - dy * ddx
        kappa = cross / sp ** 3                              # 부호 있는 곡률
        tx, ty = dx / sp, dy / sp
        kx, ky = -ty * kappa, tx * kappa                     # 곡률 벡터
        kn = kx * nx + ky * ny
        if kn > 1e-9:
            rho = 1.0 / kn
            rho_min = min(rho_min, rho)
            if rho < r:
                bad.append(i)
    cut_ok = loop_ok and not bad
    if loop_ok:
        items.append((cut_ok, "곡선 최소 곡률 반경 %.1f mm > 롤러 반지름 %.1f mm" % (rho_min, r)))
    else:
        items.append((False, "곡선 최소 곡률 반경 계산 불가 (곡선이 꼬임)"))

    # 3) 이웃 롤러끼리 닿지 않음
    gap = 2 * R * math.sin(math.pi / N) - 2 * rr
    items.append((gap > 1.0, "이웃 롤러 사이 틈 %.1f mm" % gap))

    # 4) 출력핀 구멍이 디스크 안에 들어감
    hole_r = (OPIN_D + 2 * e + 0.4) / 2
    root = min(math.hypot(x, y) for x, y in pts) if pts else 0.0
    wall = root - (R_OUT + hole_r)
    items.append((wall > 2.0, "출력핀 구멍 바깥 살 두께 %.1f mm" % wall))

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
