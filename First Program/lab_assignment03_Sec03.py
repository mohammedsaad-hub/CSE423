from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time

camera_pos = (0, 500, 500)
camera_angle = 90         
camera_radius = 500
camera_height = 500
first_person = False

fovY = 120   
GRID_LENGTH = 600   
TILE = 50           
WALL_HEIGHT = 100

 
player_x = 0
player_y = 0
gun_angle = 90            
view_angle = 90          
player_speed = 15
rotate_speed = 5
GUN_Z = 95                
GUN_LENGTH = 80

 
life = 5
score = 0
missed = 0
game_over = False
cheat_mode = False
cheat_vision = False

 
bullets = []
bullet_speed = 600
bullet_size = 10

 
enemies = []
ENEMY_COUNT = 5
enemy_speed = 25
enemy_scale = 1.0
scale_dir = 1

cheat_rotate_speed = 120
cheat_cooldown = 0
last_time = time.time()


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()

 
    gluOrtho2D(0, 1000, 0, 800)  

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

 
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
 
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def new_enemy():
    while True:
        x = random.randint(-GRID_LENGTH + 50, GRID_LENGTH - 50)
        y = random.randint(-GRID_LENGTH + 50, GRID_LENGTH - 50)
        dx = x - player_x
        dy = y - player_y
        if math.sqrt(dx * dx + dy * dy) > 300:
            return [x, y]


def draw_grid():
    glBegin(GL_QUADS)
    i = 0
    x = -GRID_LENGTH
    while x < GRID_LENGTH:
        j = 0
        y = -GRID_LENGTH
        while y < GRID_LENGTH:
            if (i + j) % 2 == 0:
                glColor3f(1, 1, 1)
            else:
                glColor3f(0.7, 0.5, 0.95)
            glVertex3f(x, y, 0)
            glVertex3f(x + TILE, y, 0)
            glVertex3f(x + TILE, y + TILE, 0)
            glVertex3f(x, y + TILE, 0)
            y = y + TILE
            j = j + 1
        x = x + TILE
        i = i + 1
    glEnd()


def draw_walls():
    g = GRID_LENGTH
    h = WALL_HEIGHT
    glBegin(GL_QUADS)
 
    glColor3f(0, 1, 1)
    glVertex3f(-g, -g, 0)
    glVertex3f(g, -g, 0)
    glVertex3f(g, -g, h)
    glVertex3f(-g, -g, h)
 
    glColor3f(0, 0, 1)
    glVertex3f(g, -g, 0)
    glVertex3f(g, g, 0)
    glVertex3f(g, g, h)
    glVertex3f(g, -g, h)
 
    glColor3f(0, 1, 0)
    glVertex3f(-g, -g, 0)
    glVertex3f(-g, g, 0)
    glVertex3f(-g, g, h)
    glVertex3f(-g, -g, h)
 
    glColor3f(1, 1, 1)
    glVertex3f(-g, g, 0)
    glVertex3f(g, g, 0)
    glVertex3f(g, g, h)
    glVertex3f(-g, g, h)
    glEnd()


def draw_player():
    glPushMatrix()
    glTranslatef(player_x, player_y, 0)
    glRotatef(gun_angle, 0, 0, 1)
    if game_over:
        glRotatef(-90, 0, 1, 0)    

 
    glColor3f(0, 0, 1)
    glPushMatrix()
    glTranslatef(0, 12, 0)
    gluCylinder(gluNewQuadric(), 5, 10, 45, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, -12, 0)
    gluCylinder(gluNewQuadric(), 5, 10, 45, 10, 10)
    glPopMatrix()

 
    glColor3f(0.33, 0.42, 0.18)
    glPushMatrix()
    glTranslatef(0, 0, 75)
    glScalef(0.5, 1, 1.5)
    glutSolidCube(40)
    glPopMatrix()

 
    glColor3f(0, 0, 0)
    glPushMatrix()
    glTranslatef(0, 0, 120)
    gluSphere(gluNewQuadric(), 15, 10, 10)
    glPopMatrix()

 
    glColor3f(1, 0.8, 0.6)
    glPushMatrix()
    glTranslatef(0, 25, GUN_Z)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 6, 3, 40, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, -25, GUN_Z)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 6, 3, 40, 10, 10)
    glPopMatrix()

 
    glColor3f(0.75, 0.75, 0.75)
    glPushMatrix()
    glTranslatef(0, 0, GUN_Z)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 7, 2, GUN_LENGTH, 10, 10)
    glPopMatrix()

    glPopMatrix()


def draw_enemy(e):
    glPushMatrix()
    glTranslatef(e[0], e[1], 35)
    glScalef(enemy_scale, enemy_scale, enemy_scale)
    glColor3f(1, 0, 0)
    gluSphere(gluNewQuadric(), 35, 10, 10)
    glTranslatef(0, 0, 45)
    glColor3f(0, 0, 0)
    gluSphere(gluNewQuadric(), 15, 10, 10)
    glPopMatrix()


def draw_bullet(b):
    glPushMatrix()
    glTranslatef(b[0], b[1], GUN_Z)
    glColor3f(1, 0, 0)
    glutSolidCube(bullet_size)
    glPopMatrix()


def draw_shapes():
    for e in enemies:
        draw_enemy(e)
    for b in bullets:
        draw_bullet(b)
    draw_player()


def fire_bullet():
    rad = math.radians(gun_angle)
    x = player_x + GUN_LENGTH * math.cos(rad)
    y = player_y + GUN_LENGTH * math.sin(rad)
    bullets.append([x, y, gun_angle])
    print("Player Bullet Fired!")


def reset_game():
    global player_x, player_y, gun_angle, view_angle, life, score, missed
    global game_over, cheat_mode, cheat_vision, bullets, enemies, enemy_scale
    player_x = 0
    player_y = 0
    gun_angle = 90
    view_angle = 90
    life = 5
    score = 0
    missed = 0
    game_over = False
    cheat_mode = False
    cheat_vision = False
    enemy_scale = 1.0
    bullets = []
    enemies = []
    for i in range(ENEMY_COUNT):
        enemies.append(new_enemy())


def keyboardListener(key, x, y):
    """
    Handles keyboard inputs for player movement, gun rotation, camera updates, and cheat mode toggles.
    """
    global player_x, player_y, gun_angle, cheat_mode, cheat_vision
    if key == b'r':
        reset_game()
        return

    if game_over:
        return

    rad = math.radians(gun_angle)
    limit = GRID_LENGTH - 30
 
    if key == b'w':
        player_x = player_x + player_speed * math.cos(rad)
        player_y = player_y + player_speed * math.sin(rad)
 
    if key == b's':
        player_x = player_x - player_speed * math.cos(rad)
        player_y = player_y - player_speed * math.sin(rad)
 
    if player_x > limit:
        player_x = limit
    if player_x < -limit:
        player_x = -limit
    if player_y > limit:
        player_y = limit
    if player_y < -limit:
        player_y = -limit

 
    if key == b'a' and not cheat_mode:
        gun_angle = (gun_angle + rotate_speed) % 360
 
    if key == b'd' and not cheat_mode:
        gun_angle = (gun_angle - rotate_speed) % 360
 
    if key == b'c':
        cheat_mode = not cheat_mode
 
    if key == b'v':
        cheat_vision = not cheat_vision


def specialKeyListener(key, x, y):
    """
    Handles special key inputs (arrow keys) for adjusting the camera angle and height.
    """
    global camera_angle, camera_height

 
    if key == GLUT_KEY_UP:
        camera_height = camera_height + 10

 
    if key == GLUT_KEY_DOWN:
        camera_height = camera_height - 10
        if camera_height < 20:
            camera_height = 20
 
    if key == GLUT_KEY_LEFT:
        camera_angle = (camera_angle + 2) % 360

 
    if key == GLUT_KEY_RIGHT:
        camera_angle = (camera_angle - 2) % 360


def mouseListener(button, state, x, y):
    """
    Handles mouse inputs for firing bullets (left click) and toggling camera mode (right click).
    """
    global first_person
 
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if not game_over:
            fire_bullet()

 
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        first_person = not first_person


def setupCamera():
    """
    Configures the camera's projection and view settings.
    Uses a perspective projection and positions the camera to look at the target.
    """
    global camera_pos, view_angle
    glMatrixMode(GL_PROJECTION)  
    glLoadIdentity()   
 
    gluPerspective(fovY, 1.25, 0.1, 1500)   
    glMatrixMode(GL_MODELVIEW)   
    glLoadIdentity()  

    if first_person:
        if not cheat_mode or cheat_vision:
            view_angle = gun_angle
        rad = math.radians(view_angle)
        eye_x = player_x - 40 * math.cos(rad)
        eye_y = player_y - 40 * math.sin(rad)
        look_x = player_x + 200 * math.cos(rad)
        look_y = player_y + 200 * math.sin(rad)
        gluLookAt(eye_x, eye_y, 150,
                  look_x, look_y, 90,
                  0, 0, 1)
    else:
        rad = math.radians(camera_angle)
        camera_pos = (camera_radius * math.cos(rad), camera_radius * math.sin(rad), camera_height)
        x, y, z = camera_pos
        gluLookAt(x, y, z,   
                  0, 0, 0,   
                  0, 0, 1)   

def update_game():
    global last_time, enemy_scale, scale_dir, life, score, missed, game_over
    global gun_angle, cheat_cooldown, bullets
    now = time.time()
    dt = now - last_time
    last_time = now
    if dt > 0.05:
        dt = 0.05
    if game_over:
        return
  
    enemy_scale = enemy_scale + scale_dir * 0.6 * dt
    if enemy_scale > 1.2:
        enemy_scale = 1.2
        scale_dir = -1
    if enemy_scale < 0.8:
        enemy_scale = 0.8
        scale_dir = 1
 
    for i in range(len(enemies)):
        e = enemies[i]
        dx = player_x - e[0]
        dy = player_y - e[1]
        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 1:
            e[0] = e[0] + enemy_speed * dt * dx / dist
            e[1] = e[1] + enemy_speed * dt * dy / dist
        if dist < 50:
            life = life - 1
            print("Remaining Player Life:", life)
            enemies[i] = new_enemy()


    new_bullets = []
    for b in bullets:
        rad = math.radians(b[2])
        b[0] = b[0] + bullet_speed * dt * math.cos(rad)
        b[1] = b[1] + bullet_speed * dt * math.sin(rad)
        hit = False
        for i in range(len(enemies)):
            dx = b[0] - enemies[i][0]
            dy = b[1] - enemies[i][1]
            if math.sqrt(dx * dx + dy * dy) < 45:
                hit = True
                score = score + 1
                enemies[i] = new_enemy()
                break
        if hit:
            continue
        if abs(b[0]) > GRID_LENGTH or abs(b[1]) > GRID_LENGTH:
            missed = missed + 1
            print("Bullet missed:", missed)
            continue
        new_bullets.append(b)
    bullets = new_bullets


    if cheat_mode:
        gun_angle = (gun_angle + cheat_rotate_speed * dt) % 360
        cheat_cooldown = cheat_cooldown - dt
        if cheat_cooldown <= 0:
            for e in enemies:
                target = math.degrees(math.atan2(e[1] - player_y, e[0] - player_x))
                diff = (target - gun_angle + 180) % 360 - 180
                if abs(diff) < 3:
                    fire_bullet()
                    cheat_cooldown = 0.3
                    break

    if life <= 0 or missed >= 10:
        game_over = True
        bullets = []
        print("Game Over! Score:", score)


def idle():
    """
    Idle function that runs continuously:
    - Triggers screen redraw for real-time updates.
    """
    update_game()
    glutPostRedisplay()


def showScreen():
    """
    Display function to render the game scene:
    - Clears the screen and sets up the camera.
    - Draws everything of the screen
    """
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()   
    glViewport(0, 0, 1000, 800)   

    setupCamera()   

    draw_grid()
    draw_walls()
    draw_shapes()
 
    if game_over:
        draw_text(10, 770, f"Game is Over. Your Score is {score}.")
        draw_text(10, 740, f'Press "R" to RESTART the Game.')
    else:
        draw_text(10, 770, f"Player Life Remaining: {life}")
        draw_text(10, 740, f"Game Score: {score}")
        draw_text(10, 710, f"Player Bullet Missed: {missed}")
 
    glutSwapBuffers()
 
def main():
    global last_time
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  
    glutInitWindowSize(1000, 800)   
    glutInitWindowPosition(0, 0)   
    wind = glutCreateWindow(b"Bullet Frenzy")   

    reset_game()
    last_time = time.time()

    glutDisplayFunc(showScreen)   
    glutKeyboardFunc(keyboardListener)   
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)  

    glutMainLoop()  


if __name__ == "__main__":
    main()
