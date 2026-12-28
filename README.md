# Cycloidal Reducer 6 : 1 — FreeCAD Design Library

[English](README.md) | [한국어](README.ko.md)

[![Watch the build video](https://img.youtube.com/vi/q508QXUwUnY/maxresdefault.jpg)](https://youtu.be/q508QXUwUnY)

[![The printed cycloidal reducer](docs/hero.jpg)](https://youtu.be/q508QXUwUnY)

**A 3D-printable cycloidal speed reducer you can regenerate with a few numbers.**
Pick the ratio, roller size and eccentricity — get a printable, undercut-free model in one click. Built with FreeCAD and Claude.

| | |
|---|---|
| Video | https://youtu.be/q508QXUwUnY |

> **Subtitles in 21 languages.** Turn on CC in the video and pick your language: Korean, Dutch, German, Russian, Vietnamese, Bengali, Spanish, Arabic, English, Ukrainian, Italian, Indonesian, Japanese, Chinese (Traditional), Thai, Turkish, Portuguese, Polish, French, Filipino, Hindi.

## What's in this repo

| Path | Contents |
|---|---|
| [3D Model/Cycloid_Manual.FCStd](3D%20Model/Cycloid_Manual.FCStd) | Hand-crank assembly |
| [3D Model/Cycloid_Motor.FCStd](3D%20Model/Cycloid_Motor.FCStd) | 28BYJ-48 stepper-motor assembly |
| [3D Model/STL_Common/](3D%20Model/STL_Common) · [STL_Manual/](3D%20Model/STL_Manual) · [STL_Motor/](3D%20Model/STL_Motor) | Print-ready parts, oriented to print without supports |
| [English/](English) | **English version** of the code: comments and panel text in English (everything below is inside it) |
| [한국어/](한국어) | Korean version of the same code |
| [English/cycloid_drive.py](English/cycloid_drive.py) | The design macro. Builds every part and exports `.FCStd` + STL into `3D Model/` |
| [English/verify_cycloid.py](English/verify_cycloid.py) | Pure-Python check (no FreeCAD): disc diameter, undercut, meshing error |
| [English/design_helper/](English/design_helper) | A FreeCAD panel with sliders and a live meshing preview |
| [docs/](docs) | Images used in this README |

The two code versions behave the same. Only comments, panel labels, and messages differ.

## How it works

A cycloidal reducer turns a fast motor into slow, strong rotation with **one lobe fewer than rollers**.
Here: **7 rollers, 6 lobes → 6 : 1**. The disc wobbles on an eccentric crank, pushes the rollers one lobe per turn,
and an output plate with pins picks the slow rotation out of the wobble.

## Printed parts

Print `3D Model/STL_Common/` plus either `3D Model/STL_Manual/` (hand crank) or `3D Model/STL_Motor/` (28BYJ-48 motor).

## Purchased parts

8 × 688ZZ bearings (7 rollers + 1 in the eccentric crank), M4 × 6 bolts, and for the motor version a 28BYJ-48 stepper.

## Quick start

```bash
git clone https://github.com/RoboticsExpert1/cycloid-reducer-freecad.git
cd cycloid-reducer-freecad/English
python verify_cycloid.py        # expect: tangent reversals (undercut): 0
```

Only Python 3 is needed for the check. Everything else needs [FreeCAD](https://www.freecad.org/downloads.php) (developed and tested on **26.3**).
If you just want to print, *Printed parts* above is all you need.

## Design helper panel

<table>
<tr>
<td width="46%"><img src="docs/panel.jpg" alt="Design helper panel with sliders, live disc preview and design checks"></td>
<td>

Choose four numbers with sliders:

- **Ratio** (lobe count → roller count)
- **Roller radius**
- **Eccentricity** *e*
- **Roller pitch radius** *R*

The preview shows the disc actually meshing with the rollers, and **four checks** turn green or red
(curve looping, minimum radius of curvature, gap between rollers, wall around the output pin holes).
When the design is valid, **Apply to FreeCAD** builds the model in a new document `Cycloid_Param`.
Your existing `.FCStd` and STL files are never touched.

</td>
</tr>
</table>

Run it from the FreeCAD Python console:

```python
p = r"<path to repo>\English\design_helper\cycloid_panel.py"
exec(open(p, encoding="utf-8").read(), {"__file__": p, "__name__": "__main__"})
```

The panel header has a **Watch the video** button that opens the build video on YouTube.

<div align="center">
<img src="docs/model.jpg" width="560" alt="Generated 10:1 model in FreeCAD with eleven rollers">
<br><sub>The same library regenerating a 10 : 1 reducer (11 rollers, 10 lobes) with one click.</sub>
</div>

## Default design

| Item | Value |
|---|---|
| Rollers | 7 × 688ZZ bearings (8 × 16 × 5 mm) |
| Disc lobes | 6 → **6 : 1** |
| Roller pitch radius *R* | 50 mm |
| Eccentricity *e* | 3.5 mm |
| Disc profile clearance | 0.15 mm |
| Fasteners | M4 × 6 bolts, threaded directly into PLA (3.4 mm pilot hole) |

Too much eccentricity makes the disc profile fold over itself (**undercut**) and the part is useless.
The helper and `verify_cycloid.py` both catch this before you print.

## Change the numbers yourself

Edit `N`, `R`, `E`, `RR` at the top of `English/cycloid_drive.py` and run it as a FreeCAD macro.
The `.FCStd` files and `STL_*` folders in `3D Model/` are rewritten with the new design.
Run `python verify_cycloid.py` first — it must report `tangent reversals (undercut): 0`.

## Limits

A PLA demo built to show how a cycloidal reducer works. It has **not** been validated for the heavy loads of a real robot joint.

## License

[LSC Personal Use License v1.2](LICENSE.en.md) (Korean original: [LICENSE](LICENSE)). Free for personal, non-commercial use. You may freely publish videos, photos and posts of what you built if you link to the original YouTube video or channel and, if you changed anything, say what differs from the original (section 3-1). Commercial use, company or institutional use, and redistributing the files need prior written permission.

This is source-available, not an open-source license. FreeCAD and PySide keep their own licenses.
Contact / permission requests: **Lsc_robots@naver.com**

## Author

LEE SUCHEOL (이수철) · YouTube [Roboticist Lee Sucheol (@robotics_expert)](https://www.youtube.com/@robotics_expert) · GitHub [RoboticsExpert1](https://github.com/RoboticsExpert1)
