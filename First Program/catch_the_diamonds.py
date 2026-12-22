from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time


W = 500
H = 500


catcher_x = 200         
catcher_y = 10           
catcher_w = 100
catcher_h = 15
catcher_step = 20       
cheat_speed = 800       
diamond_x = 0           
diamond_y = 0
diamond_hw = 10          
diamond_hh = 15          
diamond_color = (1.0, 1.0, 0.0)
diamond_active = True
start_speed = 150.0      
max_speed = 400.0
acceleration = 5.0       
diamond_speed = start_speed
score = 0
game_over = False
paused = False
cheat_mode = False
last_time = time.time()


# Midpoint line drawing (Zone 0) 

def draw_point(x, y):
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()


def find_zone(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    if abs(dx) >= abs(dy):
        if dx >= 0 and dy >= 0:
            zone = 0
        elif dx < 0 and dy >= 0:
            zone = 3
        elif dx < 0 and dy < 0:
            zone = 4
        else:
            zone = 7
    else:
        if dx >= 0 and dy >= 0:
            zone = 1
        elif dx < 0 and dy >= 0:
            zone = 2
        elif dx < 0 and dy < 0:
            zone = 5
        else:
            zone = 6
    return zone


def to_zone0(x, y, zone):
    if zone == 0:
        return x, y
    if zone == 1:
        return y, x
    if zone == 2:
        return y, -x
    if zone == 3:
        return -x, y
    if zone == 4:
        return -x, -y
    if zone == 5:
        return -y, -x
    if zone == 6:
        return -y, x
    return x, -y  


def from_zone0(x, y, zone):
    if zone == 0:
        return x, y
    if zone == 1:
        return y, x
    if zone == 2:
        return -y, x
    if zone == 3:
        return -x, y
    if zone == 4:
        return -x, -y
    if zone == 5:
        return -y, -x
    if zone == 6:
        return y, -x
    return x, -y  


def draw_line(x1, y1, x2, y2):
    x1 = int(round(x1))
    y1 = int(round(y1))
    x2 = int(round(x2))
    y2 = int(round(y2))

    zone = find_zone(x1, y1, x2, y2)
    x1, y1 = to_zone0(x1, y1, zone)
    x2, y2 = to_zone0(x2, y2, zone)
    dx = x2 - x1
    dy = y2 - y1
    d = 2 * dy - dx
    incE = 2 * dy
    incNE = 2 * (dy - dx)
    y = y1
    x = x1
    while x <= x2:
        px, py = from_zone0(x, y, zone)
        draw_point(px, py)
        if d > 0:
            d = d + incNE
            y = y + 1
        else:
            d = d + incE
        x = x + 1


def draw_diamond():
    cx = diamond_x
    cy = diamond_y
    glColor3f(diamond_color[0], diamond_color[1], diamond_color[2])
    draw_line(cx, cy + diamond_hh, cx + diamond_hw, cy) 
    draw_line(cx + diamond_hw, cy, cx, cy - diamond_hh)   
    draw_line(cx, cy - diamond_hh, cx - diamond_hw, cy)  
    draw_line(cx - diamond_hw, cy, cx, cy + diamond_hh)   


def draw_catcher():
    if game_over:
        glColor3f(1.0, 0.0, 0.0)
    else:
        glColor3f(1.0, 1.0, 1.0)
    x = catcher_x
    y = catcher_y
    draw_line(x, y + catcher_h, x + catcher_w, y + catcher_h)
    draw_line(x + 20, y, x + catcher_w - 20, y)
    draw_line(x, y + catcher_h, x + 20, y)
    draw_line(x + catcher_w, y + catcher_h, x + catcher_w - 20, y)

btn_y = 470
btn_left_x = 40
btn_mid_x = 250
btn_right_x = 460
btn_half = 20


def draw_buttons():
    glColor3f(0.0, 0.9, 0.8)
    cx = btn_left_x
    cy = btn_y
    draw_line(cx - 15, cy, cx + 15, cy)
    draw_line(cx - 15, cy, cx - 3, cy + 12)
    draw_line(cx - 15, cy, cx - 3, cy - 12)
    glColor3f(1.0, 0.75, 0.0)
    cx = btn_mid_x
    if paused:
        draw_line(cx - 8, cy - 12, cx - 8, cy + 12)
        draw_line(cx - 8, cy + 12, cx + 12, cy)
        draw_line(cx + 12, cy, cx - 8, cy - 12)
    else:
        draw_line(cx - 7, cy - 12, cx - 7, cy + 12)
        draw_line(cx + 7, cy - 12, cx + 7, cy + 12)

    glColor3f(1.0, 0.0, 0.0)
    cx = btn_right_x
    draw_line(cx - 12, cy - 12, cx + 12, cy + 12)
    draw_line(cx - 12, cy + 12, cx + 12, cy - 12)


def new_diamond():
    global diamond_x, diamond_y, diamond_color, diamond_active
    diamond_x = random.randint(20, W - 20)
    diamond_y = 420
    diamond_color = (random.uniform(0.5, 1.0),
                     random.uniform(0.5, 1.0),
                     random.uniform(0.5, 1.0))
    diamond_active = True


def has_collided(x1, y1, w1, h1, x2, y2, w2, h2):
    return (x1 < x2 + w2 and
            x1 + w1 > x2 and
            y1 < y2 + h2 and
            y1 + h1 > y2)


def restart_game():
    global score, game_over, paused, diamond_speed, catcher_x
    score = 0
    game_over = False
    paused = False
    diamond_speed = start_speed
    catcher_x = (W - catcher_w) // 2
    new_diamond()
    print("Starting Over")


def update():
    global last_time, diamond_y, diamond_speed, catcher_x
    global score, game_over, diamond_active
    now = time.time()
    dt = now - last_time
    last_time = now
    if dt > 0.05:
        dt = 0.05
    if game_over or paused:
        return
    diamond_speed = diamond_speed + acceleration * dt
    if diamond_speed > max_speed:
        diamond_speed = max_speed
    diamond_y = diamond_y - diamond_speed * dt
    if cheat_mode:
        target = diamond_x - catcher_w / 2
        diff = target - catcher_x
        step = cheat_speed * dt
        if abs(diff) <= step:
            catcher_x = target
        elif diff > 0:
            catcher_x = catcher_x + step
        else:
            catcher_x = catcher_x - step
        if catcher_x < 0:
            catcher_x = 0
        if catcher_x > W - catcher_w:
            catcher_x = W - catcher_w
    if has_collided(diamond_x - diamond_hw, diamond_y - diamond_hh,
                    2 * diamond_hw, 2 * diamond_hh,
                    catcher_x, catcher_y, catcher_w, catcher_h):
        score = score + 1
        print("Score:", score)
        new_diamond()
    elif diamond_y - diamond_hh <= 0:
        game_over = True
        diamond_active = False
        print("Game Over! Score:", score)


def special_keys(key, x, y):
    global catcher_x
    if game_over or paused or cheat_mode:
        return
    if key == GLUT_KEY_LEFT:
        catcher_x = catcher_x - catcher_step
        if catcher_x < 0:
            catcher_x = 0
    if key == GLUT_KEY_RIGHT:
        catcher_x = catcher_x + catcher_step
        if catcher_x > W - catcher_w:
            catcher_x = W - catcher_w


def keyboard(key, x, y):
    global cheat_mode
    if key == b'c':
        if game_over:
            return
        cheat_mode = not cheat_mode
        if cheat_mode:
            print("Cheat Mode ON")
        else:
            print("Cheat Mode OFF")


def mouse(button, state, x, y):
    global paused
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        my = H - y  
        if abs(my - btn_y) <= btn_half:
            if abs(x - btn_left_x) <= btn_half:
                restart_game()
            elif abs(x - btn_mid_x) <= btn_half:
                paused = not paused
            elif abs(x - btn_right_x) <= btn_half:
                print("Goodbye! Score:", score)
                glutLeaveMainLoop()


def setup_projection():
    glViewport(0, 0, W, H)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, W, 0.0, H, 0.0, 1.0)
    glMatrixMode(GL_MODELVIEW)


def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()
    glPointSize(2)

    draw_buttons()
    draw_catcher()
    if diamond_active:
        draw_diamond()

    glutSwapBuffers()


def idle():
    update()
    glutPostRedisplay()


def main():
    global last_time
    glutInit()
    glutInitDisplayMode(GLUT_RGBA)
    glutInitWindowSize(W, H)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Catch the Diamonds!")
    new_diamond()
    last_time = time.time()
    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_keys)
    glutMouseFunc(mouse)
    glutMainLoop()


if __name__ == "__main__":
    main()
