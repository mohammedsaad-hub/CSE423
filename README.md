# CSE423 — Computer Graphics Projects

Course projects and labs for CSE423 (Computer Graphics) using Python + PyOpenGL/GLUT.

## Contents

### Projects (`First Program/`)
- `tank_battle_arena_group2.py` — **Tank Battle Arena (Group 2)**: 3D OpenGL tank game with player tank, weapons, cameras, enemies, levels, and HUD.
- `desk_wars_group2.py` — **Desk Wars (Group 2)**: 3D OpenGL group project.
- `catch_the_diamonds.py` — Catch the Diamonds game.
- `lab1.py`, `lab_al.py`, `lab_assignment01_Sec03.py`, `lab_assignment02_Sec03.py`, `lab_assignment03_Sec03.py` — lab exercises and assignments.
- `Hello_openGL.py`, `Lets_draw_sth.py` — introductory OpenGL examples.
- `OpenGL.zip` — optional bundled PyOpenGL support files.

## Running the projects

Requirements:
- Python 3
- PyOpenGL (`pip install PyOpenGL PyOpenGL_accelerate`)
- A GLUT implementation (freeglut / GLUT) available to your Python environment

```bash
pip install PyOpenGL PyOpenGL_accelerate
cd "First Program"
python tank_battle_arena_group2.py
```

If you prefer not to install PyOpenGL, extract `First Program/OpenGL.zip` inside `First Program/` so that the `OpenGL/` folder sits next to the scripts.

### Tank Battle Arena controls
- **W / S** — gear up / down (REVERSE, STOP, FORWARD, FAST)
- **A / D** — rotate tank body
- **Q / E** — rotate turret
- **Left click** — fire cannon / machine gun (hold for MG)
- **X** — switch cannon &harr; machine gun
- **SPACE** — special 70-damage shot (5 s cooldown)
- **F** — airstrike (30 s cooldown)
- **Right click** — switch camera mode (chase / first-person / top-down)
- **Arrow keys** — move chase camera height / orbit
- **P** — pause, **R** — restart, **N** — weather, **M** — menu

## Notes
- The bundled `OpenGL/` folder, `__pycache__`, and `.commandcode/` are excluded from Git; use `OpenGL.zip` or pip if you need the library.
