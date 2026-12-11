# 3D 프린팅 사이클로이드 감속기 (6 : 1) — FreeCAD 소스

3D 프린터로 출력해서 조립하는 6 : 1 사이클로이드 감속기의 FreeCAD 설계 코드입니다.
숫자 몇 개만 바꾸면 감속비, 크기, 편심량이 다른 감속기를 새로 만들 수 있습니다.

만든 사람: **이수철** · 유튜브 [@robotics_expert](https://youtube.com/@robotics_expert)

*English summary at the bottom.*

## 들어 있는 것

| 경로 | 내용 |
|---|---|
| `cycloid_drive.py` | 설계 매크로. 모든 부품을 만들고 `.FCStd`와 STL을 내보냅니다 |
| `verify_cycloid.py` | FreeCAD 없이 도는 수치 검증 (디스크 외경, 언더컷, 맞물림 오차) |
| `design_helper/` | FreeCAD 안에 띄우는 설계 도우미 패널. 슬라이더로 값을 바꾸며 미리 보고, 버튼 한 번으로 모델 생성 |
| `Cycloid_Manual.FCStd` | 손잡이 버전 조립 모델 |
| `Cycloid_Motor.FCStd` | 28BYJ-48 모터 버전 조립 모델 |
| `STL_Common/` | 두 버전 공용 부품: 하우징, 디스크, 크랭크, 출력판, 커버 |
| `STL_Manual/` | 손잡이 버전 전용: 핸들, 노브, 노브 캡 |
| `STL_Motor/` | 모터 버전 전용: 모터 브릿지 |

## 기본 설계값

| 항목 | 값 |
|---|---|
| 롤러 | 688ZZ 베어링 (8 × 16 × 5) 7개 |
| 디스크 봉우리 | 6개 → 감속비 6 : 1 |
| 롤러 피치원 반지름 R | 50 mm |
| 편심량 e | 3.5 mm |
| 디스크 윤곽 공차 | 0.15 mm |
| 체결 | M4 × 6 볼트 (PLA에 직접 체결, 기초 구멍 3.4 mm) |

## 준비물

- 688ZZ 베어링 8개 (롤러 7 + 편심 크랭크 1)
- M4 × 6 볼트
- 모터 버전: 28BYJ-48 스텝 모터
- 모든 부품은 서포트 없이 출력되는 방향으로 내보내 두었습니다

## 시작하기

```
git clone <이 저장소 주소>
cd cycloid-reducer-freecad
python verify_cycloid.py
```

- 설계 도우미와 매크로를 쓰려면 [FreeCAD](https://www.freecad.org/downloads.php)가 필요합니다. 개발과 검증은 FreeCAD 26.3에서 했습니다.
- `verify_cycloid.py`는 파이썬 3만 있으면 되고, 따로 설치할 패키지가 없습니다.
- FreeCAD 없이 STL만 출력해도 됩니다. 아래 1번을 보세요.

## 사용법

### 1. STL만 필요할 때

`STL_Common/`과, 만들 버전에 맞춰 `STL_Manual/` 또는 `STL_Motor/`를 출력하면 됩니다.

### 2. 값을 바꿔 새로 만들 때

`cycloid_drive.py` 위쪽의 파라미터(`N`, `R`, `E`, `RR` 등)를 고친 뒤 FreeCAD에서 매크로로 실행합니다.
스크립트가 있는 폴더에 `.FCStd`와 `STL_*` 폴더가 다시 만들어집니다.

먼저 `python verify_cycloid.py`로 언더컷이 없는지 확인하세요.
`tangent reversals (undercut): 0`이 나와야 합니다.
편심량이 너무 크면 디스크 윤곽이 스스로 꼬여(언더컷) 쓸 수 없는 디스크가 됩니다.

### 3. 설계 도우미 패널

FreeCAD 파이썬 콘솔에서 실행합니다.

```python
p = r"<저장소 경로>\design_helper\cycloid_panel.py"
exec(open(p, encoding="utf-8").read(), {"__file__": p, "__name__": "__main__"})
```

슬라이더로 감속비, 롤러 반지름, 편심량, 피치원 반지름을 고르면 디스크가 맞물려 도는 모습과 설계 가능 여부가 바로 보입니다.
**[FreeCAD 설계에 적용]**을 누르면 `cycloid_drive.py`에 값만 넣어 새 문서 `Cycloid_Param`에 모델을 만듭니다.
이때 기존 `.FCStd`와 STL은 건드리지 않습니다.

## 주의

PLA로 출력한 원리 확인용 감속기입니다. 실제 로봇 관절처럼 큰 하중을 거는 용도로 검증하지 않았습니다.

---

## English summary

Made by **Suchul Lee** · YouTube [@robotics_expert](https://youtube.com/@robotics_expert)

FreeCAD source for a 3D-printable **6 : 1 cycloidal reducer**.

- **Parts:** 7 × 688ZZ bearings as rollers, plus 1 more in the eccentric crank, and M4 × 6 bolts. The motor version uses a 28BYJ-48.
- **Default design:** pitch radius 50 mm, eccentricity 3.5 mm, profile clearance 0.15 mm.
- `cycloid_drive.py` builds every part and exports `.FCStd` and STL. Edit `N`, `R`, `E` and `RR` at the top to make a different reducer.
- `verify_cycloid.py` checks the profile without FreeCAD: outer diameter, undercut (tangent reversals must be 0) and meshing error.
- `design_helper/cycloid_panel.py` is an in-FreeCAD panel with sliders and a live preview. Run it with the `exec` line above.
- The STL files are oriented to print without supports.
- It is a PLA demo for understanding the principle. It has not been tested for heavy loads.
