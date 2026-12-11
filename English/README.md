<div align="center">

# Cycloidal Reducer 6 : 1 — FreeCAD Design Library

**A 3D-printable cycloidal speed reducer you can regenerate with a few numbers.**
Pick the ratio, roller size and eccentricity — get a printable, undercut-free model in one click.

[![Watch on YouTube](https://img.shields.io/badge/%E2%96%B6%20Watch%20the%20video-FF0000?logo=youtube&logoColor=white)](https://youtu.be/q508QXUwUnY)
![FreeCAD](https://img.shields.io/badge/FreeCAD-26.3-orange)
![Python](https://img.shields.io/badge/Python-3-blue)

<a href="https://youtu.be/q508QXUwUnY"><img src="docs/hero.jpg" width="640" alt="Watch the video: cycloidal reducer"></a>

**[▶ Watch the video on YouTube](https://youtu.be/q508QXUwUnY)**

Made by **Sucheol Lee** · [YouTube @robotics_expert](https://youtube.com/@robotics_expert)

**English** · [한국어](../한국어/README.md)

</div>

---

## What is this?

A cycloidal reducer turns a fast motor into slow, strong rotation with **one lobe fewer than rollers**.
Here: **7 rollers, 6 lobes → 6 : 1**. The disc wobbles on an eccentric crank, pushes the rollers one lobe per turn,
and an output plate with pins picks the slow rotation out of the wobble.

This repository holds everything to build it:

| Path | What it is |
|---|---|
| `cycloid_drive.py` | The design macro. Builds every part and exports `.FCStd` + STL |
| `verify_cycloid.py` | Pure-Python check (no FreeCAD): disc diameter, undercut, meshing error |
| `design_helper/` | A FreeCAD panel with sliders and a live meshing preview |
| `Cycloid_Manual.FCStd` | Hand-crank assembly |
| `Cycloid_Motor.FCStd` | 28BYJ-48 stepper-motor assembly |
| `STL_Common/` `STL_Manual/` `STL_Motor/` | Print-ready parts, oriented to print without supports |

## Quick start

```bash
git clone https://github.com/RoboticsExpert1/cycloid-reducer-freecad.git
cd cycloid-reducer-freecad/English
python verify_cycloid.py        # expect: tangent reversals (undercut): 0
```

Only Python 3 is needed for the check. Everything else needs [FreeCAD](https://www.freecad.org/downloads.php) (developed and tested on **26.3**).
If you just want to print, skip to *Just print it* below.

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

## Just print it

Print `STL_Common/` plus either `STL_Manual/` (hand crank) or `STL_Motor/` (28BYJ-48 motor).

**You also need:** 8 × 688ZZ bearings (7 rollers + 1 in the eccentric crank), M4 × 6 bolts, and for the motor version a 28BYJ-48 stepper.

## Change the numbers yourself

Edit `N`, `R`, `E`, `RR` at the top of `cycloid_drive.py` and run it as a FreeCAD macro.
New `.FCStd` and `STL_*` folders are written next to the script.
Run `python verify_cycloid.py` first — it must report `tangent reversals (undercut): 0`.

## Note

A PLA demo built to show how a cycloidal reducer works. It has **not** been validated for the heavy loads of a real robot joint.

## License

Source-available, **personal use only** — this is not an open-source license.
Redistribution, public re-uploads, and publishing videos or images made with this material require prior written permission from the author.
See [LICENSE](LICENSE) (Korean, authoritative) and [LICENSE.en.md](LICENSE.en.md) (English courtesy translation).
FreeCAD and PySide keep their own licenses.

Contact / permission requests: **Lsc_robots@naver.com**
---

<div align="center">

**Built with FreeCAD and Claude · [Watch the build on YouTube](https://youtu.be/q508QXUwUnY)**

</div>