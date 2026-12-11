<div align="center">

# 사이클로이드 감속기 6 : 1 — FreeCAD 설계 라이브러리

**숫자 몇 개로 새로 만들 수 있는 3D 프린팅 사이클로이드 감속기**
감속비, 롤러 크기, 편심량을 고르면 언더컷 없는 출력용 모델이 버튼 한 번에 만들어집니다.

[![영상 보기](https://img.shields.io/badge/%E2%96%B6%20%EC%98%81%EC%83%81%20%EB%B3%B4%EA%B8%B0-FF0000?logo=youtube&logoColor=white)](https://youtu.be/q508QXUwUnY)
![FreeCAD](https://img.shields.io/badge/FreeCAD-26.3-orange)
![Python](https://img.shields.io/badge/Python-3-blue)

<a href="https://youtu.be/q508QXUwUnY"><img src="docs/hero.jpg" width="640" alt="영상 보기: 사이클로이드 감속기"></a>

**[▶ 유튜브에서 영상 보기](https://youtu.be/q508QXUwUnY)**

만든 사람 **이수철** · [유튜브 @robotics_expert](https://youtube.com/@robotics_expert)

[English](../English/README.md) · **한국어**

</div>

---

## 이게 뭔가요?

사이클로이드 감속기는 **롤러보다 봉우리가 하나 적은 디스크**로 빠른 모터를 느리고 강한 회전으로 바꿉니다.
이 설계는 **롤러 7개, 봉우리 6개 → 6 : 1**입니다. 디스크가 편심 크랭크 위에서 흔들리며 한 바퀴에 봉우리 한 칸씩 롤러를 밀고,
핀이 달린 출력판이 흔들림은 거르고 느린 회전만 꺼냅니다.

| 경로 | 내용 |
|---|---|
| `cycloid_drive.py` | 설계 매크로. 모든 부품을 만들고 `.FCStd`와 STL을 내보냅니다 |
| `verify_cycloid.py` | FreeCAD 없이 도는 수치 검증 (디스크 외경, 언더컷, 맞물림 오차) |
| `design_helper/` | 슬라이더와 실시간 맞물림 미리보기가 있는 FreeCAD 패널 |
| `Cycloid_Manual.FCStd` | 손잡이 버전 조립 모델 |
| `Cycloid_Motor.FCStd` | 28BYJ-48 모터 버전 조립 모델 |
| `STL_Common/` `STL_Manual/` `STL_Motor/` | 서포트 없이 출력되는 방향으로 내보낸 부품 |

## 빠른 시작

```bash
git clone https://github.com/RoboticsExpert1/cycloid-reducer-freecad.git
cd cycloid-reducer-freecad/한국어
python verify_cycloid.py        # tangent reversals (undercut): 0 이 나와야 합니다
```

검증은 파이썬 3만 있으면 됩니다. 나머지는 [FreeCAD](https://www.freecad.org/downloads.php)가 필요합니다 (**26.3**에서 개발·검증).
출력만 할 거라면 아래 *바로 출력하기*로 건너뛰세요.

## 설계 도우미 패널

<table>
<tr>
<td width="46%"><img src="docs/panel.jpg" alt="슬라이더, 디스크 미리보기, 설계 검사 4가지가 있는 설계 도우미 패널"></td>
<td>

슬라이더로 네 가지를 고릅니다.

- **감속비** (봉우리 수 → 롤러 수)
- **롤러 반지름**
- **편심량** *e*
- **롤러 피치원 반지름** *R*

미리보기에서 디스크가 롤러와 실제로 맞물려 돌고, **검사 4가지**가 초록·빨강으로 바로 표시됩니다
(곡선 꼬임, 최소 곡률 반경, 이웃 롤러 틈, 출력핀 구멍 바깥 살 두께).
설계가 가능하면 **[FreeCAD 설계에 적용]**을 눌러 새 문서 `Cycloid_Param`에 모델을 만듭니다.
기존 `.FCStd`와 STL은 건드리지 않습니다.

</td>
</tr>
</table>

FreeCAD 파이썬 콘솔에서 실행합니다.

```python
p = r"<저장소 경로>\한국어\design_helper\cycloid_panel.py"
exec(open(p, encoding="utf-8").read(), {"__file__": p, "__name__": "__main__"})
```

패널 위쪽의 **영상 보기** 버튼을 누르면 만드는 과정 영상이 열립니다.

<div align="center">
<img src="docs/model.jpg" width="560" alt="FreeCAD에서 버튼 한 번으로 만든 10:1 모델 (롤러 11개)">
<br><sub>같은 라이브러리로 10 : 1 감속기(롤러 11개, 봉우리 10개)를 버튼 한 번에 다시 만든 모습</sub>
</div>

## 기본 설계값

| 항목 | 값 |
|---|---|
| 롤러 | 688ZZ 베어링 (8 × 16 × 5 mm) 7개 |
| 디스크 봉우리 | 6개 → **6 : 1** |
| 롤러 피치원 반지름 *R* | 50 mm |
| 편심량 *e* | 3.5 mm |
| 디스크 윤곽 공차 | 0.15 mm |
| 체결 | M4 × 6 볼트 (PLA에 직접 체결, 기초 구멍 3.4 mm) |

편심량이 너무 크면 디스크 윤곽이 스스로 꼬여(**언더컷**) 쓸 수 없는 부품이 됩니다.
설계 도우미와 `verify_cycloid.py`가 출력 전에 미리 잡아냅니다.

## 바로 출력하기

`STL_Common/`과, 만들 버전에 맞춰 `STL_Manual/`(손잡이) 또는 `STL_Motor/`(28BYJ-48 모터)를 출력합니다.

**준비물:** 688ZZ 베어링 8개 (롤러 7 + 편심 크랭크 1), M4 × 6 볼트, 모터 버전은 28BYJ-48 스텝 모터.

## 숫자를 직접 바꿔 만들기

`cycloid_drive.py` 위쪽의 `N`, `R`, `E`, `RR`을 고친 뒤 FreeCAD에서 매크로로 실행합니다.
스크립트 옆에 새 `.FCStd`와 `STL_*` 폴더가 만들어집니다.
먼저 `python verify_cycloid.py`로 `tangent reversals (undercut): 0`이 나오는지 확인하세요.

## 주의

원리 확인용으로 PLA로 출력한 감속기입니다. 실제 로봇 관절처럼 큰 하중을 거는 용도로는 **검증하지 않았습니다**.

## 라이선스

소스 공개, **개인 사용 전용**입니다. 오픈소스 라이선스가 아닙니다.
재배포, 공개 재업로드, 이 자료로 만든 영상·이미지 게시는 저작권자의 사전 서면 허가가 필요합니다.
전문은 [LICENSE](LICENSE)(한국어, 원본)와 [LICENSE.en.md](LICENSE.en.md)(영어 참고 번역)를 보세요.
FreeCAD, PySide는 각자의 라이선스를 따릅니다.

이용 허가 문의: **Lsc_robots@naver.com**
---

<div align="center">

**FreeCAD와 Claude로 만들었습니다 · [유튜브에서 만드는 과정 보기](https://youtu.be/q508QXUwUnY)**

</div>