# -*- coding: utf-8 -*-
"""
사이클로이드 감속기 (6:1) - FreeCAD 매크로
  - 만든 사람: 이수철 (유튜브 @robotics_expert · https://youtube.com/@robotics_expert)
  - 베어링은 688ZZ(8x16x5) 한 종류, 총 8개: 롤러 7 + 편심 크랭크 1
  - 편심: 크랭크(입력축과 동심)에 688을 편심 위치로 압입, 디스크 중심핀(8)을 꽂음
  - 모든 체결은 M4x6 볼트 (PLA 직접 셀프태핑, 기초구멍 3.4)
  - 버전 A: 28BYJ-48 모터 직결(크랭크가 디스크 아래) / 버전 B: 수동 핸들(크랭크가 디스크 위)
  - 모든 부품은 서포트 없이 출력되는 방향으로 STL 내보냄
"""
import math, os
import FreeCAD as App
import Part
from FreeCAD import Vector as V

try:
    # 모델은 이 언어 폴더 옆의 "<저장소>/3D Model" 에 있다
    OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "3D Model")
except NameError:
    OUT_DIR = os.getcwd()          # exec() 로 실행하면 __file__ 이 없다: 현재 폴더에 저장

# ---------------- 파라미터 ----------------
N = 7             # 롤러(688) 개수 -> 디스크 로브 6, 감속비 6:1
R = 50.0          # 롤러 피치원 반지름
E = 3.5           # 편심량
RR = 8.0          # 688 외경/2
CLR = 0.15        # 디스크 프로파일 공차
PIN_D = 7.9       # 롤러 핀 (688 내경 8)
CPIN_D = 7.95     # 디스크 중심핀 (크랭크 688에 꽂힘)
SHOULDER_D = 10.0 # 688 내륜만 받치는 턱
BRG_POCKET_R = 8.05   # 688 외경 압입 포켓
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
FLANGE_RO = WALL_RI + 3.0      # 커버 테두리는 벽 안쪽 3mm만 덮음 (러그 제외)

K_OUT = 6
R_OUT = 26.0
OPIN_D = 10.0
OHOLE_D = OPIN_D + 2 * E + 0.4          # 17.4
OUT_T = 4.0
OUT_PLATE_R = R - SHOULDER_D / 2 - 0.4  # 44.6 : 커버 보스 7개가 출력판 외곽을 안내

COVER_OPEN_R = 41.0   # 커버 혀 끝 반지름 (출력판 44.6 -> 3.6mm 걸림)
LIP_W = 7.0           # 출력판 누름 혀 폭 (7개)
COVER_FILLET = 3.0    # 커버 평면 안쪽 모서리 라운드 (패드-테두리, 패드-혀) 7곳 동일
PAD_R = 7.5           # 커버 핀 패드 반지름 (R50 + 7.5 = 테두리 안쪽 56.5 에 1mm 겹침)

CRANK_R = 14.5

STAND_H = 30.0
STAND_RI, STAND_RO = WALL_RI + 1.0, WALL_RO - 0.5
TAB_R = 55.0


def zstack(motor):
    z = {}
    if motor:
        z["crank0"] = 1.6                   # 모터 보스(1.5) 위
        z["bore_top"] = 10.5                # 28BYJ 축 길이 약 10
        z["pocket0"] = z["bore_top"]        # 688 : 10.5~15.5
        z["crank1"] = z["pocket0"] + 5.0
        z["disc0"] = z["crank1"] + 0.5      # 디스크 16~23 (중심핀 아래 방향)
    else:
        z["disc0"] = BASE_T + 1.0           # 디스크 6~13 (중심핀 위 방향)
    z["disc1"] = z["disc0"] + DISC_T
    z["brg0"] = z["disc0"] + 1.0            # 롤러 688
    z["out0"] = z["disc1"] + 1.0
    z["out1"] = z["out0"] + OUT_T
    z["cov0"] = z["out1"] + 1.0
    z["cov1"] = z["cov0"] + COV_T
    z["wall_top"] = z["cov1"] - FLANGE_T
    if not motor:
        z["pocket0"] = z["disc1"] + 0.5     # 688 : 13.5~18.5 (크랭크 아래면에서)
        z["crank0"] = z["pocket0"]
        z["crank1"] = z["cov1"] + 1.0       # 원통부 끝
        z["hex1"] = z["crank1"] + 10.0     # 육각 10AF x 10 (핸들 / 모터축 공용)
        z["handle0"] = z["crank1"] + 0.5
    return z


# ---------------- 도우미 ----------------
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
    """원형판 트러스: 방사형 + 중간 링 + 바깥 지그재그 (삼각형 창)"""
    m = []
    for k in range(n):
        a = phase + 2 * math.pi * k / n
        m.append(bar(polar(r_in - 2, a), polar(r_mid, a), w, z - 1, h + 2))
        for s in (-1, 1):
            m.append(bar(polar(r_mid, a), polar(r_out + 2, a + s * math.pi / n), w, z - 1, h + 2))
    m.append(ring(r_mid + w / 2, r_mid - w / 2, h + 2, z - 1))
    return m


def concave_fillet(s, r, h):
    """판재의 수직 오목 모서리(평면에서 안쪽 꺾임)만 골라 라운드 r"""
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


BR_POS_R, BR_LUG_R = 70.5, 6.0     # 모터 브리지 전용 러그 (하우징 바깥)
HEX_AF = 10.0                      # 크랭크 육각 (내부에 28BYJ 양면컷 구멍)
MOTOR_DIR = math.pi / 4            # 축 -> 모터몸체 중심 방향 (전선캡이 팔 사이로)


def bridge_xy():
    return [polar(BR_POS_R, 2 * math.pi * k / 4) for k in range(4)]


def tab_angles():
    return [math.pi / 2 + 2 * math.pi * k / 3 for k in range(3)]


def pin_xy(k):
    return polar(R, 2 * math.pi * k / N)


# ---------------- 사이클로이드 디스크 (로컬: z 0~7, 중심핀 +Z) ----------------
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
    # 중심핀: 턱 0.5 + 핀 4.9 (688 폭 5)
    d = d.fuse(cyl(SHOULDER_D / 2, 0.5, z=DISC_T))
    d = d.fuse(cyl(CPIN_D / 2, 4.9, z=DISC_T + 0.5))
    return d.removeSplitter()


def place_disc(disc, Z, motor):
    s = disc.copy()
    if motor:     # 중심핀이 아래(크랭크)로 -> 뒤집기 (프로파일은 x축 대칭)
        s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
        s.translate(V(E, 0, Z["disc1"]))
    else:
        s.translate(V(E, 0, Z["disc0"]))
    return s


# ---------------- 크랭크 (편심 입력) ----------------
def make_crank(Z, motor):
    if motor:
        c = cyl(CRANK_R, Z["crank1"] - Z["crank0"], z=Z["crank0"])
        dd = cyl(2.6, Z["bore_top"] - Z["crank0"], z=Z["crank0"] - 0.01).common(
            Part.makeBox(6, 3.15, 20, V(-3, -1.575, Z["crank0"] - 0.01)))      # 28BYJ 축 5mm 양면컷 3mm
        c = c.cut(dd).cut(cyl(2.6, 4.2 - Z["crank0"], z=Z["crank0"] - 0.01))   # 축 뿌리 원형부
        c = c.cut(cyl(BRG_POCKET_R, 5.01, E, 0, Z["pocket0"]))
    else:
        c = cyl(CRANK_R, Z["crank1"] - Z["crank0"], z=Z["crank0"])
        c = c.fuse(hex_prism(HEX_AF, Z["hex1"] - Z["crank1"], Z["crank1"]))
        c = c.cut(cyl(BRG_POCKET_R, 5.0, E, 0, Z["pocket0"] - 0.01))
        # 포켓 천장 45도 원뿔 (출력 시 큰 브리지 방지, 베어링은 외륜 모서리로 받침)
        c = c.cut(Part.makeCone(BRG_POCKET_R, 4.0, BRG_POCKET_R - 4.0, V(E, 0, Z["pocket0"] + 4.99)))
        # 상단 28BYJ 축 구멍 (양면컷 3.15, 깊이 8.5) + 축 뿌리 원형부 2.2
        #  -> 모터 버전: 모터 축 직결 / 수동 버전: M4x6 볼트가 양면컷 평면에 물려 핸들 고정
        top = Z["hex1"]
        dd = cyl(2.6, 8.5, z=top - 8.5).common(Part.makeBox(6, 3.15, 9, V(-3, -1.575, top - 8.5)))
        dd.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(MOTOR_DIR) - 90)
        c = c.cut(dd).cut(cyl(2.6, 2.2, z=top - 2.2 + 0.01))
    return c.removeSplitter()


# ---------------- 하우징 ----------------
def make_housing(Z, motor):
    h = cyl(WALL_RO, BASE_T).fuse(ring(WALL_RO, WALL_RI, Z["wall_top"] - BASE_T, BASE_T))
    for x, y in screw_xy():
        h = h.fuse(cyl(LUG_R, Z["wall_top"], x, y, 0))
    for x, y in bridge_xy():     # 모터 브리지 러그 (수동에서는 사용 안 함)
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
        for sx in (-17.5, 17.5):                       # 28BYJ 귀 (축에서 8mm 편심)
            h = h.cut(cyl(M4_PILOT / 2, BASE_T + 2, sx, -8, -1))
        for a in tab_angles():
            h = h.cut(cyl(M4_PILOT / 2, BASE_T - 0.5, *polar(TAB_R, a), z=-0.01))
    return h.removeSplitter()


# ---------------- 출력판 ----------------
def make_output(Z, motor):
    z0 = Z["out0"]
    p = cyl(OUT_PLATE_R, OUT_T, z=z0)
    hub_r = 12.0 if motor else 22.0     # 모터 버전은 중앙을 열어 디스크가 보이게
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
        p = p.cut(cyl(CRANK_R + 0.3, OUT_T + 2, z=z0 - 1))   # 크랭크 부싱
        hr = 18.5
    for k in range(4):                                        # 사용자 장착용 M4x6
        p = p.cut(cyl(M4_PILOT / 2, OUT_T + 2, *polar(hr, math.pi / 4 + k * math.pi / 2), z=z0 - 1))
    p = p.cut(Part.makeBox(4, 2, 1, V(hr - 2 if not motor else 3, -1, z0 + OUT_T - 1)))  # 위치 표시 홈
    pins = [cyl(OPIN_D / 2, z0 - (Z["disc0"] + 0.5), *polar(R_OUT, 2 * math.pi * k / K_OUT), z=Z["disc0"] + 0.5)
            for k in range(K_OUT)]
    return p.fuse(pins).removeSplitter()


# ---------------- 커버 ----------------
def make_cover(Z):
    z0 = Z["cov0"]
    # 최소 커버: 바깥 테두리(프레임 고정) + 러그 4 + 롤러 핀 패드 7 (패드 안쪽 혀가 출력판 외곽을 눌러 이탈 방지)
    rim_ri = WALL_RI - 3.0
    # 본판(두께 COV_T): 테두리 + 패드 + 연결 + 혀 -> 평면 안쪽 모서리 전부 R(COVER_FILLET) 라운드
    c = ring(WALL_RI - 0.2, rim_ri, COV_T, z0)
    for k in range(N):
        a = 2 * math.pi * k / N
        p = pin_xy(k)
        c = c.fuse(cyl(PAD_R, COV_T, *p, z=z0))                                 # 핀 패드 (테두리에 1mm 겹침)
        c = c.fuse(bar(p, polar(COVER_OPEN_R + LIP_W / 2, a), LIP_W, z0, COV_T))  # 출력판 누름 혀 (r41 까지)
    c = c.common(cyl(WALL_RI - 0.2, COV_T, z=z0)).removeSplitter()
    c = concave_fillet(c, COVER_FILLET, COV_T)
    c = c.fuse(ring(FLANGE_RO, rim_ri, FLANGE_T, Z["wall_top"]))
    for x, y in screw_xy():   # 러그까지 잇는 목
        c = c.fuse(bar((0.0, 0.0), (x, y), 2 * LUG_R, Z["wall_top"], FLANGE_T).cut(cyl(WALL_RI, 10, z=Z["wall_top"] - 1)))
    for x, y in screw_xy():
        c = c.fuse(cyl(LUG_R, FLANGE_T, x, y, Z["wall_top"]))
    bz = Z["brg0"] + 5 + 0.2
    for k in range(N):
        x, y = pin_xy(k)
        c = c.fuse(cyl(SHOULDER_D / 2, z0 - bz, x, y, bz))      # 롤러 누름 + 출력판 외곽 안내
        c = c.cut(cyl(8.3 / 2, z0 + COV_T - 0.6 - bz, x, y, bz - 0.01))
    for x, y in screw_xy():
        c = c.cut(cyl(M4_CLEAR / 2, COV_T + 2, x, y, z0 - 1))
    return c.removeSplitter()


# ---------------- 모터 스탠드 (뒤집어서 출력) ----------------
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


# ---------------- 핸들 + 노브 + 노브캡 ----------------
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


# ---------------- 참고용 모델 ----------------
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
    """M4x6 (머리 7x4)"""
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
    for ld in (0.02, 0.01, 0.015, 0.03, 0.05):     # 닫힌(watertight) 메시가 나올 때까지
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


# ================= 모터 버전 (수동 버전 부품 공유) =================
# 공용: Housing / CycloidDisc / Crank / OutputPlate / Cover
# 모터는 브리지 위에 거꾸로 달고, 축을 크랭크 육각축 안 양면컷 구멍에 바로 꽂음 (커플러 없음)
# 모터 전용 부품: MotorBridge 하나
FOOT_T = 2.0          # 브리지 다리 바닥 (볼트 6 = 2 + 하우징 러그 4)
LEG_RO, LEG_RI = 7.0, 4.2
WEB_T = 5.0
HUB_R = 26.0
ARM_W = 14.0
PLATE_T = 5.0          # 모터 귀(1) + 판(5) = 볼트 6
ROUND_R = 4.0          # 평면 라운드


def motor_ears():
    bx, by = polar(8.0, MOTOR_DIR)
    ex, ey = polar(17.5, MOTOR_DIR + math.pi / 2)
    return [(bx + ex, by + ey), (bx - ex, by - ey)]


def motor_z(Z):
    face = Z["hex1"] + 2.0          # 모터 보스(1.5) + 0.5 여유, 축 끝은 크랭크 구멍 바닥 0.5 위
    return {"face": face, "plate0": face - PLATE_T}


def make_bridge(Z):
    M = motor_z(Z)
    p0, p1 = M["plate0"], M["face"]
    zf = Z["wall_top"]
    z_low = Z["cov1"] + 0.6
    r_leg_in = BR_POS_R - LEG_RO + 0.3          # 커버 테두리(62.5) 바깥

    # 1) 판: 허브 + 팔 + 다리 원 -> 평면 라운드(R4)
    plan = [cyl(HUB_R, 1)]
    for x, y in bridge_xy():
        plan.append(bar((0, 0), (x, y), ARM_W, 0, 1))
        plan.append(cyl(LEG_RO, 1, x, y))
    sec = fuse_all(plan).slice(V(0, 0, 1), 0.5)
    face = Part.Face(sorted(sec, key=lambda w: -w.BoundBox.DiagonalLength)[0])
    face = face.makeOffset2D(ROUND_R, join=0).makeOffset2D(-ROUND_R, join=0)
    face.translate(V(0, 0, p0 - 0.5))
    b = face.extrude(V(0, 0, PLATE_T))

    # 2) 다리
    for x, y in bridge_xy():
        b = b.fuse(cyl(LEG_RO, p1 - zf, x, y, zf))

    # 3) 아치 리브 (판에 접선으로 붙고 다리에 수직으로 내려오는 R 곡선)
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

    # 4) 링 리브 (허브 테두리 + 축 구멍 둘레)
    b = b.fuse(ring(HUB_R, HUB_R - 3, 4.0, p0 - 4.0))
    b = b.fuse(ring(12.5, 9.5, 4.0, p0 - 4.0))

    # 5) 구멍
    for x, y in bridge_xy():
        b = b.cut(cyl(LEG_RI, p1 - zf - FOOT_T + 1, x, y, zf + FOOT_T))    # 렌치 통로
        b = b.cut(cyl(M4_CLEAR / 2, FOOT_T + 2, x, y, zf - 1))
    b = b.cut(cyl(7.0, PLATE_T + 10, z=p0 - 6))                            # 크랭크 육각 + 모터 보스
    for ex, ey in motor_ears():
        b = b.cut(cyl(M4_PILOT / 2, PLATE_T + 2, ex, ey, p0 - 1))
    for a in (MOTOR_DIR, MOTOR_DIR + math.pi):                             # 허브 경량화 창
        b = b.cut(cyl(3.5, PLATE_T + 2, *polar(17.0, a), z=p0 - 1))
    return b.removeSplitter()


def motor_dummy_top(Z):
    m = make_motor_dummy()
    m.rotate(V(0, 0, 0), V(1, 0, 0), 180)       # 축 아래, 몸체 위, 몸체중심 (0, +8)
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


# ================= STL 내보내기 =================
#  STL_Common : 두 버전 공용   STL_Manual : 수동 전용   STL_Motor : 모터 전용
#  CycloidDisc 는 이미 출력됨 -> 기존 파일을 그대로 복사 (형상 동일 여부 확인)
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
    export_stl(to_bed(bridge, True), os.path.join(d_motor, "MotorBridge.stl"))   # 판이 베드


_, manual_parts = build(False, export=False)
bridge = build_motor_shared()
export_all(manual_parts, bridge)
print("DONE")


