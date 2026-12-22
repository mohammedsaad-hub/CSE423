from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

WINDOW_WIDTH, WINDOW_HEIGHT = 500, 500


# ===== Projection Setup (same as demo) =====
def setup_projection():
    # no glViewport here: GLUT automatically uses the full window,
    # so the 0-500 scene stretches to fit when the window is resized/maximized
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, 500, 0.0, 500, 0.0, 1.0)
    glMatrixMode(GL_MODELVIEW)


def draw_point(x, y, size):
    glPointSize(size)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()


def draw_rect(x1, y1, x2, y2):
    # rectangle made of two triangles (only GL_TRIANGLES allowed)
    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y1)
    glVertex2f(x2, y2)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x1, y2)
    glEnd()


# =====================================================
# TASK 1 : Building a House in Rainfall
# =====================================================
NUM_DROPS = 120
drop_x = []
drop_y = []
for i in range(NUM_DROPS):
    drop_x.append(random.uniform(-150, 650))
    drop_y.append(random.uniform(0, 500))

bend = 0.0     # negative = rain goes left, positive = rain goes right
day = 0.0      # 0 = night, 1 = day


def draw_sky():
    # sky colour: dark blue (night) -> light blue (day)
    glColor3f(0.0 + 0.6 * day, 0.0 + 0.85 * day, 0.15 + 0.85 * day)
    draw_rect(0, 0, 500, 500)


def draw_house():
    # ground
    glColor3f(0.1, 0.5, 0.1)
    draw_rect(0, 0, 500, 100)
    # house body
    glColor3f(0.9, 0.7, 0.4)
    draw_rect(150, 100, 350, 250)
    # roof
    glColor3f(0.6, 0.1, 0.1)
    glBegin(GL_TRIANGLES)
    glVertex2f(130, 250)
    glVertex2f(370, 250)
    glVertex2f(250, 350)
    glEnd()
    # door
    glColor3f(0.4, 0.2, 0.1)
    draw_rect(230, 100, 270, 190)
    # windows
    glColor3f(0.9, 0.9, 0.2)
    draw_rect(170, 160, 210, 200)
    draw_rect(290, 160, 330, 200)
    # window cross lines
    glColor3f(0.3, 0.2, 0.1)
    glBegin(GL_LINES)
    glVertex2f(190, 160)
    glVertex2f(190, 200)
    glVertex2f(170, 180)
    glVertex2f(210, 180)
    glVertex2f(310, 160)
    glVertex2f(310, 200)
    glVertex2f(290, 180)
    glVertex2f(330, 180)
    glEnd()
    # door knob
    glColor3f(1.0, 1.0, 0.0)
    draw_point(262, 145, 5)


def draw_rain():
    # light rain on dark sky, dark rain on light sky
    if day < 0.5:
        glColor3f(0.8, 0.9, 1.0)
    else:
        glColor3f(0.0, 0.1, 0.5)
    glBegin(GL_LINES)
    for i in range(NUM_DROPS):
        glVertex2f(drop_x[i], drop_y[i])
        glVertex2f(drop_x[i] - bend * 2.5, drop_y[i] + 15)
    glEnd()


def update_rain():
    for i in range(NUM_DROPS):
        drop_x[i] = drop_x[i] + bend
        drop_y[i] = drop_y[i] - 6
        if drop_y[i] < 0:
            drop_y[i] = 500
            drop_x[i] = random.uniform(-150, 650)


def display1():
    update_rain()
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()
    draw_sky()
    draw_house()
    draw_rain()
    glutSwapBuffers()
    glutPostRedisplay()


def special_key_listener1(key, x, y):
    global bend
    if key == GLUT_KEY_LEFT:
        bend = bend - 0.5
        if bend < -4:
            bend = -4
    elif key == GLUT_KEY_RIGHT:
        bend = bend + 0.5
        if bend > 4:
            bend = 4
    glutPostRedisplay()


def keyboard_listener1(key, x, y):
    global day
    if key == b'd':      # night -> day (gradually)
        day = day + 0.05
        if day > 1:
            day = 1
    elif key == b'n':    # day -> night (gradually)
        day = day - 0.05
        if day < 0:
            day = 0
    glutPostRedisplay()


# =====================================================
# TASK 2 : Building the Amazing Box
# =====================================================
BOX_L = 50
BOX_R = 450
BOX_B = 50
BOX_T = 450

points = []        # each point: [x, y, dx, dy, r, g, b]
speed = 1.0
blinking = False
frozen = False
bright = 1.0       # 1 = real colour, 0 = background (black)
blink_start = 0.0


def draw_box():
    glColor3f(1.0, 1.0, 1.0)
    glBegin(GL_LINES)
    glVertex2f(BOX_L, BOX_B)
    glVertex2f(BOX_R, BOX_B)
    glVertex2f(BOX_R, BOX_B)
    glVertex2f(BOX_R, BOX_T)
    glVertex2f(BOX_R, BOX_T)
    glVertex2f(BOX_L, BOX_T)
    glVertex2f(BOX_L, BOX_T)
    glVertex2f(BOX_L, BOX_B)
    glEnd()


def update_points():
    global bright
    if frozen:
        return
    for p in points:
        p[0] = p[0] + p[2] * speed
        p[1] = p[1] + p[3] * speed
        # bounce from the walls by changing the sign
        if p[0] <= BOX_L:
            p[0] = BOX_L
            p[2] = -p[2]
        if p[0] >= BOX_R:
            p[0] = BOX_R
            p[2] = -p[2]
        if p[1] <= BOX_B:
            p[1] = BOX_B
            p[3] = -p[3]
        if p[1] >= BOX_T:
            p[1] = BOX_T
            p[3] = -p[3]
    if blinking:
        # one full cycle (colour -> black -> colour) every 1 second
        t = (time.time() - blink_start) % 1.0
        if t < 0.5:
            bright = 1.0 - 2 * t
        else:
            bright = 2 * t - 1.0


def display2():
    update_points()
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()
    draw_box()
    for p in points:
        glColor3f(p[4] * bright, p[5] * bright, p[6] * bright)
        draw_point(p[0], p[1], 8)
    glutSwapBuffers()
    glutPostRedisplay()


def mouse_listener2(button, state, x, y):
    global blinking, bright, blink_start
    if frozen:
        return
    if state != GLUT_DOWN:
        return
    if button == GLUT_RIGHT_BUTTON:
        px = x
        py = WINDOW_HEIGHT - y
        if px > BOX_L and px < BOX_R and py > BOX_B and py < BOX_T:
            dx = random.choice([-1, 1])
            dy = random.choice([-1, 1])
            r = random.random()
            g = random.random()
            b = random.random()
            if r + g + b < 0.5:
                r = 1.0
            points.append([px, py, dx, dy, r, g, b])
    elif button == GLUT_LEFT_BUTTON:
        if blinking:
            blinking = False
            bright = 1.0
        else:
            blinking = True
            blink_start = time.time()
    glutPostRedisplay()


def special_key_listener2(key, x, y):
    global speed
    if frozen:
        return
    if key == GLUT_KEY_UP:
        speed = speed + 0.3
    elif key == GLUT_KEY_DOWN:
        speed = speed - 0.3
        if speed < 0.2:
            speed = 0.2
    glutPostRedisplay()


def keyboard_listener2(key, x, y):
    global frozen
    if key == b' ':
        frozen = not frozen
    glutPostRedisplay()


# =====================================================
# MAIN
# =====================================================
def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA)

    # ---- Task 1 window ----
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Task 1 - House in Rainfall")
    glutDisplayFunc(display1)
    glutKeyboardFunc(keyboard_listener1)
    glutSpecialFunc(special_key_listener1)

    # ---- Task 2 window ----
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(560, 0)
    glutCreateWindow(b"Task 2 - Amazing Box")
    glutDisplayFunc(display2)
    glutKeyboardFunc(keyboard_listener2)
    glutSpecialFunc(special_key_listener2)
    glutMouseFunc(mouse_listener2)

    glutMainLoop()


if __name__ == "__main__":
    main()
