# 사이클로이드 프로파일 수치 검증 (FreeCAD 없이 실행)
import math

N = 7           # 롤러(688) 7개 -> 디스크 로브 6개, 감속비 6:1
R = 50.0        # 롤러 피치원 반지름
E = 3.5         # 편심량
RR = 8.0        # 688 베어링 외경 16 / 2
CLR = 0.15      # 출력 공차(프로파일을 이만큼 안쪽으로)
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

# 1) 루프/언더컷 검사: 접선 방향이 뒤집히는 곳이 없어야 함
bad = 0
for i in range(M):
    a, b, c = pts[i - 1], pts[i], pts[(i + 1) % M]
    t1 = (b[0] - a[0], b[1] - a[1])
    t2 = (c[0] - b[0], c[1] - b[1])
    if t1[0] * t2[0] + t1[1] * t2[1] < 0:
        bad += 1
print("tangent reversals (undercut):", bad)

# 2) 맞물림 검사: 편심 위치 theta에서 모든 핀까지 최소거리가 RR_EFF로 같아야 함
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


