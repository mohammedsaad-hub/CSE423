from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time


WIN_W = 1000
WIN_H = 800
ARENA = 1400
TILE = 200
WALL_H = 60
SKY = 3600
GRAVITY = 600
HIGH_SCORE_FILE = "desk_wars_highscore.txt"
DESK = 1900
QUAD = None

SUN_ANGLE = 315
view_angle = 0
view_dx = 1
view_dy = 0
tile_noise = []
mountains = []
clouds = []

ROADS = [(-1120, 1000, 1120, 1120), (-1120, -1120, 1120, -1000),
         (1000, -1120, 1120, 1120), (-1120, -1120, -1000, 1120),
         (-60, -1000, 60, 1000), (-1000, -60, 1000, 60)]
RIVER_Y1 = 450
RIVER_Y2 = 570
BRIDGES = [-1060, 0, 1060]
WATER = [(-1400, RIVER_Y1, -1120, RIVER_Y2), (-1000, RIVER_Y1, -60, RIVER_Y2),
         (60, RIVER_Y1, 1000, RIVER_Y2), (1120, RIVER_Y1, 1400, RIVER_Y2)]
look_x = 0
look_y = 1

ROUTE = [(0, -1060), (1060, -1060), (1060, 0), (0, 0), (0, 1060),
         (-1060, 1060), (-1060, 0), (0, 0)]
route_i = -1
stuck_t = 0
reverse_t = 0

camera_mode = 0
camera_names = ["Chase Camera", "First Person (Turret)", "Top-Down Map"]
cam_offset = 0
cam_yaw = 270
cam_height = 260
cam_dist = 330
fovY = 90
eye_x = 0
eye_y = 0
eye_z = 0
shake_t = 0

state = "menu"
difficulty = 1
diff_names = ["EASY", "NORMAL", "HARD"]
weather = 0
weather_names = ["Day", "Night (lamp)", "Fan ON"]

player = {}
enemies = []
obstacles = []
bullets = []
powerups = []
explosions = []
particles = []
track_marks = []
bombs = []
rain = []
stars = []
plane = None
stains = []
fan_angle = 0
WIND_X = 64
WIND_Y = 64
decor = [{'x': 1650, 'y': -1650, 'kind': 'lamp'}, {'x': -1650, 'y': 1650, 'kind': 'mug'},
         {'x': 1650, 'y': 1650, 'kind': 'cup'}, {'x': -1650, 'y': -1650, 'kind': 'fan'}]

level = 1
score = 0
high_score = 0
paused = False
cheat_mode = False
cheat_vision = False
level_msg_t = 0
clear_t = 0
hurt_t = 0

gear = 0
gear_names = {-1: "REVERSE", 0: "STOP", 1: "FORWARD", 2: "FAST"}
player_speed = 0
player_vx = 0
player_vy = 0
turn_dir = 0
turn_t = 0
turret_dir = 0
turret_t = 0
recoil_t = 0

weapon = 0
weapon_names = ["CANNON", "MACHINE GUN"]
MAX_AMMO = 15
ammo = MAX_AMMO
ammo_timer = 0
reload_t = 0
RELOAD_TIME = 1.0
MAX_MG = 200
mg_ammo = MAX_MG
mg_cd = 0
mouse_down = False
big_cd = 0
air_cd = 0
AIR_COOLDOWN = 30
speed_t = 0
shield_t = 0
triple_t = 0
powerup_timer = 0

combo = 0
combo_t = 0
combo_msg = ""
combo_msg_t = 0
hit_msg = ""
hit_msg_t = 0
big_msg = ""
big_msg_t = 0
kills = 0
shots_fired = 0
shots_hit = 0
play_time = 0

game_time = 0
last_time = time.time()


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18, color=(1, 1, 1), shadow=True):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    if shadow:
        glColor3f(0, 0, 0)
        glRasterPos2f(x + 1, y - 1)
        for ch in text:
            glutBitmapCharacter(font, ord(ch))
    glColor3f(color[0], color[1], color[2])
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def start_2d():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()


def end_2d():
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def rect_2d(x1, y1, x2, y2, r, g, b):
    glColor3f(r, g, b)
    glBegin(GL_QUADS)
    glVertex3f(x1, y1, 0)
    glVertex3f(x2, y1, 0)
    glVertex3f(x2, y2, 0)
    glVertex3f(x1, y2, 0)
    glEnd()


def sphere(r, slices=10):
    gluSphere(QUAD, r, slices, slices)


def cylinder(r1, r2, h, slices=10):
    gluCylinder(QUAD, r1, r2, h, slices, 2)


def light_level():
    if weather == 1:
        return 0.55
    if weather == 2:
        return 0.92
    return 1.0


def set_view(x, y, angle):
    global view_angle, view_dx, view_dy
    view_angle = angle
    a = math.radians(-angle)
    dx = eye_x - x
    dy = eye_y - y
    view_dx = dx * math.cos(a) - dy * math.sin(a)
    view_dy = dx * math.sin(a) + dy * math.cos(a)


def face_color(col, normal_angle):
    world = view_angle + normal_angle
    b = 0.5 + 0.4 * max(0, math.cos(math.radians(world - SUN_ANGLE)))
    b = b * light_level()
    glColor3f(col[0] * b, col[1] * b, col[2] * b)


def shaded_box(sx, sy, sz, col, draw_top=True):
    hx = sx / 2
    hy = sy / 2
    hz = sz / 2
    glBegin(GL_QUADS)
    if view_dx > 0:
        face_color(col, 0)
        glVertex3f(hx, -hy, -hz)
        glVertex3f(hx, hy, -hz)
        glVertex3f(hx, hy, hz)
        glVertex3f(hx, -hy, hz)
    else:
        face_color(col, 180)
        glVertex3f(-hx, -hy, -hz)
        glVertex3f(-hx, hy, -hz)
        glVertex3f(-hx, hy, hz)
        glVertex3f(-hx, -hy, hz)
    if view_dy > 0:
        face_color(col, 90)
        glVertex3f(-hx, hy, -hz)
        glVertex3f(hx, hy, -hz)
        glVertex3f(hx, hy, hz)
        glVertex3f(-hx, hy, hz)
    else:
        face_color(col, 270)
        glVertex3f(-hx, -hy, -hz)
        glVertex3f(hx, -hy, -hz)
        glVertex3f(hx, -hy, hz)
        glVertex3f(-hx, -hy, hz)
    if draw_top:
        b = 0.97 * light_level()
        glColor3f(col[0] * b, col[1] * b, col[2] * b)
        glVertex3f(-hx, -hy, hz)
        glVertex3f(hx, -hy, hz)
        glVertex3f(hx, hy, hz)
        glVertex3f(-hx, hy, hz)
    glEnd()


def toward_camera(amount):
    d = math.sqrt(view_dx * view_dx + view_dy * view_dy)
    if d < 1:
        d = 1
    glTranslatef(view_dx / d * amount, view_dy / d * amount, 0)


def shiny_sphere(r, col, slices=10):
    L = light_level()
    glColor3f(col[0] * 0.7 * L, col[1] * 0.7 * L, col[2] * 0.7 * L)
    sphere(r, slices)
    glPushMatrix()
    toward_camera(r * 0.3)
    glTranslatef(0, 0, r * 0.3)
    glColor3f(min(1, col[0] * L + 0.12), min(1, col[1] * L + 0.12), min(1, col[2] * L + 0.12))
    sphere(r * 0.6, slices)
    glPopMatrix()


def shiny_cylinder(r1, r2, h, col, slices=10):
    L = light_level()
    glColor3f(col[0] * 0.65 * L, col[1] * 0.65 * L, col[2] * 0.65 * L)
    cylinder(r1, r2, h, slices)
    glPushMatrix()
    toward_camera(r1 * 0.3)
    glColor3f(min(1, col[0] * L + 0.08), min(1, col[1] * L + 0.08), min(1, col[2] * L + 0.08))
    cylinder(r1 * 0.65, r2 * 0.65, h, slices)
    glPopMatrix()


def distance(x1, y1, x2, y2):
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def angle_to(x1, y1, x2, y2):
    return math.degrees(math.atan2(y2 - y1, x2 - x1))


def angle_diff(a, b):
    return (a - b + 180) % 360 - 180


def blocked(x, y, r):
    if abs(x) > ARENA - r or abs(y) > ARENA - r:
        return True
    for w in WATER:
        if in_rect(x, y, r, w):
            return True
    for o in obstacles:
        if o['kind'] == 'tree':
            continue
        if abs(x - o['x']) < o['s'] + r and abs(y - o['y']) < o['s'] + r:
            return True
    return False


def river_side(y):
    if y > (RIVER_Y1 + RIVER_Y2) / 2:
        return 1
    return -1


def in_rect(x, y, r, rect):
    return x + r > rect[0] and x - r < rect[2] and y + r > rect[1] and y - r < rect[3]


def on_road(x, y):
    for rd in ROADS:
        if in_rect(x, y, 0, rd):
            return True
    return False


def in_ink(x, y):
    for s in stains:
        if distance(x, y, s[0], s[1]) < s[2]:
            return True
    return False


def clear_shot(x1, y1, x2, y2):
    steps = int(distance(x1, y1, x2, y2) / 25)
    for i in range(1, steps):
        px = x1 + (x2 - x1) * i / steps
        py = y1 + (y2 - y1) * i / steps
        for o in obstacles:
            if o['kind'] == 'tree':
                continue
            if abs(px - o['x']) < o['s'] and abs(py - o['y']) < o['s']:
                return False
    return True


def knock_trees(x, y, r, direction):
    for o in obstacles:
        if o['kind'] == 'tree' and o['fall'] == 0:
            if distance(x, y, o['x'], o['y']) < r + 15:
                o['fall'] = 1
                o['fall_dir'] = direction


def free_spot(r, min_from_player, max_from_player=99999, avoid_road=True):
    for i in range(400):
        x = random.randint(-ARENA + 80, ARENA - 80)
        y = random.randint(-ARENA + 80, ARENA - 80)
        if blocked(x, y, r + 20):
            continue
        if avoid_road and on_road(x, y):
            continue
        if player and distance(x, y, player['x'], player['y']) > max_from_player:
            continue
        if player and distance(x, y, player['x'], player['y']) < min_from_player:
            continue
        too_close = False
        for e in enemies:
            if distance(x, y, e['x'], e['y']) < 140:
                too_close = True
        for p in powerups:
            if distance(x, y, p['x'], p['y']) < 80:
                too_close = True
        if not too_close:
            return x, y
    return 0, 0


def load_high_score():
    global high_score
    try:
        f = open(HIGH_SCORE_FILE, "r")
        high_score = int(f.read())
        f.close()
    except:
        high_score = 0


def save_high_score():
    try:
        f = open(HIGH_SCORE_FILE, "w")
        f.write(str(high_score))
        f.close()
    except:
        pass


def shake(amount):
    global shake_t
    shake_t = max(shake_t, amount)


def show_big_msg(text, seconds):
    global big_msg, big_msg_t
    big_msg = text
    big_msg_t = seconds


def make_tank(x, y, kind):
    t = {'x': x, 'y': y, 'angle': 270, 'turret': 0, 'kind': kind,
         'scale': 1.0, 'hp': 100, 'speed': 0, 'fire_rate': 2.5, 'dmg': 10,
         'fire_cd': random.uniform(1.5, 3.0), 'dodge': 1, 'hit_t': 0,
         'flash_t': 0, 'drop': 0, 'phase2': False, 'ring_cd': 4, 'smoke_cd': 0,
         'pitch': 0, 'trail': 0, 'barrel': 50, 'retreat': False}
    hp_mult = [0.8, 1.0, 1.3][difficulty]
    rate_mult = [1.3, 1.0, 0.75][difficulty]
    dmg_mult = [0.6, 1.0, 1.4][difficulty]
    if kind == 'normal':
        t['hp'] = 50 * hp_mult
        t['speed'] = 75
        t['fire_rate'] = 2.6 * rate_mult
        t['dmg'] = 10 * dmg_mult
    elif kind == 'scout':
        t['scale'] = 0.8
        t['hp'] = 30 * hp_mult
        t['speed'] = 130
        t['fire_rate'] = 2.0 * rate_mult
        t['dmg'] = 6 * dmg_mult
    elif kind == 'heavy':
        t['scale'] = 1.25
        t['hp'] = 120 * hp_mult
        t['speed'] = 45
        t['fire_rate'] = 3.0 * rate_mult
        t['dmg'] = 20 * dmg_mult
    elif kind == 'artillery':
        t['hp'] = 40 * hp_mult
        t['speed'] = 50
        t['fire_rate'] = 4.5 * rate_mult
        t['dmg'] = 25 * dmg_mult
        t['barrel'] = 80
    elif kind == 'boss':
        t['scale'] = 1.6
        t['hp'] = 450 * hp_mult
        t['speed'] = 50
        t['fire_rate'] = 1.6 * rate_mult
        t['dmg'] = 15 * dmg_mult
    t['max_hp'] = t['hp']
    if kind != 'player':
        t['drop'] = 1.0
    return t


def make_obstacles():
    global obstacles, stains
    obstacles = []
    stains = []
    book_cols = [(0.75, 0.15, 0.15), (0.15, 0.35, 0.7), (0.2, 0.55, 0.3), (0.85, 0.65, 0.15),
                 (0.5, 0.25, 0.55), (0.9, 0.45, 0.2), (0.25, 0.25, 0.3)]
    ruins = [(-400, -350), (400, -350), (-300, 230), (300, 230),
             (-650, -750), (650, -750), (-500, 800), (500, 800),
             (-700, 200), (700, 200), (-250, -800), (250, -800)]
    for r in ruins:
        dx = 80
        if r[0] < 0:
            dx = -80
        for b in [(r[0], r[1]), (r[0] + dx, r[1]), (r[0], r[1] + 80)]:
            books = []
            for k in range(3):
                books.append((random.choice(book_cols), random.uniform(-8, 8), random.uniform(-12, 12)))
            obstacles.append({'x': b[0], 'y': b[1], 's': 40, 'kind': 'wall', 'hp': 999, 'books': books})
    barrel_spots = [(-450, -150), (-450, -100), (450, 150), (450, 100),
                    (-300, 700), (-250, 700), (300, -560), (-850, 150), (850, 150), (850, 200),
                    (-200, 380), (200, 380), (-800, -400), (800, -400)]
    for b in barrel_spots:
        obstacles.append({'x': b[0], 'y': b[1], 's': 20, 'kind': 'barrel', 'hp': 1})
    for i in range(14):
        x, y = free_spot(30, 200)
        obstacles.append({'x': x, 'y': y, 's': 25, 'kind': 'crate', 'hp': 2,
                          'angle': random.choice([0, 90])})
    pencil_cols = [(0.95, 0.75, 0.1), (0.2, 0.5, 0.9), (0.9, 0.2, 0.2), (0.2, 0.7, 0.3), (0.6, 0.3, 0.8)]
    for i in range(34):
        x, y = free_spot(20, 150)
        obstacles.append({'x': x, 'y': y, 's': 15, 'kind': 'tree', 'hp': 999,
                          'fall': 0, 'fall_dir': 0, 'size': random.uniform(0.8, 1.3),
                          'col': random.choice(pencil_cols)})


def start_level(n):
    global level, enemies, bullets, powerups, level_msg_t, powerup_timer, gear
    global player_speed, track_marks, bombs, plane
    level = n
    player['x'] = 0
    player['y'] = -900
    player['angle'] = 90
    player['turret'] = 0
    gear = 0
    player_speed = 0
    bullets = []
    powerups = []
    enemies = []
    track_marks = []
    bombs = []
    plane = None
    powerup_timer = 0
    make_obstacles()

    if n == 1:
        kinds = ['normal', 'normal', 'normal', 'scout', 'scout']
    elif n == 2:
        kinds = ['normal', 'normal', 'normal', 'scout', 'scout', 'heavy', 'artillery']
    else:
        kinds = ['normal', 'normal', 'scout', 'scout', 'heavy', 'artillery', 'artillery', 'boss']

    for k in kinds:
        if k == 'boss':
            x, y = free_spot(60, 900, 99999, False)
        else:
            x, y = free_spot(45, 650, 1600, False)
        enemies.append(make_tank(x, y, k))

    level_msg_t = 2.5


def reset_game():
    global player, score, paused, cheat_mode, ammo, ammo_timer, state, reload_t
    global big_cd, air_cd, speed_t, shield_t, triple_t, explosions, particles
    global combo, combo_t, combo_msg_t, kills, shots_fired, shots_hit, play_time
    global hurt_t, clear_t, mg_ammo, weapon, hit_msg_t, big_msg_t, cheat_vision
    player = make_tank(0, -900, 'player')
    player['angle'] = 90
    score = 0
    paused = False
    cheat_mode = False
    cheat_vision = False
    weapon = 0
    ammo = MAX_AMMO
    ammo_timer = 0
    reload_t = 0
    mg_ammo = MAX_MG
    big_cd = 0
    air_cd = 0
    speed_t = 0
    shield_t = 0
    triple_t = 0
    explosions = []
    particles = []
    combo = 0
    combo_t = 0
    combo_msg_t = 0
    hit_msg_t = 0
    big_msg_t = 0
    kills = 0
    shots_fired = 0
    shots_hit = 0
    play_time = 0
    hurt_t = 0
    clear_t = 0
    state = "play"
    start_level(1)


def make_stars():
    for i in range(250):
        side = random.randint(0, 4)
        a = random.uniform(-SKY, SKY)
        h = random.uniform(400, 2000)
        if side == 0:
            stars.append((a, SKY - 5, h))
        elif side == 1:
            stars.append((a, -SKY + 5, h))
        elif side == 2:
            stars.append((SKY - 5, a, h))
        elif side == 3:
            stars.append((-SKY + 5, a, h))
        else:
            stars.append((a, random.uniform(-SKY, SKY), 1995))


def make_rain():
    for i in range(160):
        rain.append([random.uniform(-700, 700), random.uniform(-700, 700), random.uniform(20, 300)])


def make_scenery():
    for i in range(60):
        tile_noise.append(random.uniform(-0.05, 0.05))
    cols = [(0.75, 0.15, 0.15), (0.15, 0.35, 0.7), (0.2, 0.55, 0.3), (0.85, 0.65, 0.15),
            (0.5, 0.25, 0.55), (0.9, 0.45, 0.2), (0.85, 0.85, 0.8), (0.25, 0.25, 0.3)]
    for i in range(4 * (2 * ARENA) // 100 + 4):
        mountains.append((random.choice(cols), random.uniform(55, 85)))


def add_debris(x, y, count, color):
    for i in range(count):
        a = random.uniform(0, 2 * math.pi)
        sp = random.uniform(60, 220)
        particles.append({'x': x, 'y': y, 'z': 30,
                          'vx': sp * math.cos(a), 'vy': sp * math.sin(a),
                          'vz': random.uniform(150, 350),
                          't': random.uniform(0.8, 1.4), 'size': random.uniform(5, 11),
                          'col': color, 'type': 'debris'})


def add_smoke(x, y, z, color=(0.3, 0.3, 0.3), size=8):
    particles.append({'x': x + random.uniform(-8, 8), 'y': y + random.uniform(-8, 8), 'z': z,
                      'vx': random.uniform(-10, 10), 'vy': random.uniform(-10, 10), 'vz': 40,
                      't': 1.0, 'size': size, 'col': color, 'type': 'smoke'})


def add_flying_turret(t, color):
    particles.append({'x': t['x'], 'y': t['y'], 'z': 45 * t['scale'],
                      'vx': random.uniform(-80, 80), 'vy': random.uniform(-80, 80),
                      'vz': random.uniform(380, 480), 't': 2.0, 'size': 50 * t['scale'],
                      'col': color, 'type': 'turret'})


def add_explosion(x, y, big):
    explosions.append({'x': x, 'y': y, 't': 0, 'big': big})
    if big:
        add_debris(x, y, 14, (0.25, 0.25, 0.25))
        shake(0.35)


def add_track_marks(t):
    rad = math.radians(t['angle'])
    side_x = -math.sin(rad) * 28 * t['scale']
    side_y = math.cos(rad) * 28 * t['scale']
    track_marks.append([t['x'] + side_x, t['y'] + side_y, 10])
    track_marks.append([t['x'] - side_x, t['y'] - side_y, 10])


def add_bullet(x, y, angle, speed, dmg, owner, size):
    bullets.append({'x': x, 'y': y, 'z': 44, 'angle': angle, 'speed': speed,
                    'dmg': dmg, 'owner': owner, 'size': size, 'life': 3, 'arc': False})


def tank_fire(t, owner, angle_offsets, speed, dmg, size):
    world = t['angle'] + t['turret']
    tip = (t['barrel'] + 10) * t['scale']
    x = t['x'] + tip * math.cos(math.radians(world))
    y = t['y'] + tip * math.sin(math.radians(world))
    for off in angle_offsets:
        add_bullet(x, y, world + off, speed, dmg, owner, size)
    t['flash_t'] = 0.08
    if size >= 8:
        for i in range(3):
            add_smoke(x, y, 44 * t['scale'], (0.6, 0.6, 0.6), 6)


def fire_arc_shell(t, tx, ty):
    d = distance(t['x'], t['y'], tx, ty)
    flight = 1.6 + d / 800
    a = angle_to(t['x'], t['y'], tx, ty)
    bullets.append({'x': t['x'], 'y': t['y'], 'z': 60, 'angle': a, 'speed': d / flight,
                    'dmg': t['dmg'], 'owner': 'enemy', 'size': 14, 'life': flight + 1,
                    'arc': True, 'vz': GRAVITY * flight / 2, 'tx': tx, 'ty': ty})
    t['flash_t'] = 0.1
    for i in range(4):
        add_smoke(t['x'], t['y'], 60, (0.6, 0.6, 0.6), 8)


def player_fire_cannon():
    global ammo, reload_t, recoil_t, shots_fired
    if state != "play" or paused:
        return
    if ammo <= 0 or reload_t > 0:
        return
    ammo = ammo - 1
    reload_t = RELOAD_TIME
    recoil_t = 0.2
    shake(0.08)
    if triple_t > 0:
        tank_fire(player, 'player', [-10, 0, 10], 650, 25, 9)
        shots_fired = shots_fired + 3
    else:
        tank_fire(player, 'player', [0], 650, 25, 9)
        shots_fired = shots_fired + 1


def player_fire_mg():
    global mg_ammo, mg_cd, shots_fired
    if mg_ammo <= 0 or mg_cd > 0:
        return
    mg_ammo = mg_ammo - 1
    mg_cd = 0.08
    shots_fired = shots_fired + 1
    world = player['angle'] + player['turret']
    rad = math.radians(world)
    x = player['x'] + 40 * math.cos(rad)
    y = player['y'] + 40 * math.sin(rad)
    add_bullet(x, y, world + random.uniform(-2, 2), 900, 3, 'player', 4)
    player['flash_t'] = 0.04


def player_big_shot():
    global big_cd, recoil_t, shots_fired
    if state != "play" or paused:
        return
    if big_cd > 0:
        return
    big_cd = 5
    recoil_t = 0.35
    shots_fired = shots_fired + 1
    tank_fire(player, 'player', [0], 550, 70, 22)
    shake(0.25)


def call_airstrike():
    global air_cd, plane
    if state != "play" or paused or air_cd > 0 or plane is not None:
        return
    air_cd = AIR_COOLDOWN
    a = player['angle'] + player['turret']
    rad = math.radians(a)
    plane = {'x': player['x'] - 1000 * math.cos(rad), 'y': player['y'] - 1000 * math.sin(rad),
             'angle': a, 'dist': 0, 'drop_cd': 0}
    show_big_msg("PAPER AIRPLANE INCOMING!", 2)


def armor_mult(target, bullet_angle):
    diff = abs(angle_diff(bullet_angle, target['angle']))
    if diff < 45:
        return 2.0, "REAR HIT x2!"
    if diff < 135:
        return 1.5, "SIDE HIT x1.5"
    return 1.0, ""


def damage_player(amount):
    global state, high_score, hurt_t
    if cheat_mode or shield_t > 0 or state != "play":
        return
    player['hp'] = player['hp'] - amount
    hurt_t = 0.25
    shake(0.2)
    if player['hp'] <= 0:
        player['hp'] = 0
        state = "over"
        add_explosion(player['x'], player['y'], True)
        add_flying_turret(player, (0.3, 0.5, 1.0))
        if score > high_score:
            high_score = score
        save_high_score()


def kill_enemy(e):
    global score, kills, combo, combo_t, combo_msg, combo_msg_t
    kills = kills + 1
    if e['kind'] == 'boss':
        score = score + 1000
    elif e['kind'] == 'heavy' or e['kind'] == 'artillery':
        score = score + 200 * level
    else:
        score = score + 100 * level

    if combo_t > 0:
        combo = combo + 1
    else:
        combo = 1
    combo_t = 3
    if combo >= 2:
        score = score + 50 * combo
        names = {2: "DOUBLE KILL!", 3: "TRIPLE KILL!"}
        combo_msg = names.get(combo, "RAMPAGE x" + str(combo) + "!")
        combo_msg_t = 1.5

    add_explosion(e['x'], e['y'], True)
    add_debris(e['x'], e['y'], 10, (0.5, 0.4, 0.2))
    add_flying_turret(e, enemy_colors(e)[1])

    if distance(e['x'], e['y'], player['x'], player['y']) > 80 * e['scale'] and not on_road(e['x'], e['y']):
        obstacles.append({'x': e['x'], 'y': e['y'], 's': 30 * e['scale'], 'kind': 'wreck',
                          'hp': 999, 'angle': e['angle'], 'scale': e['scale'], 'burn': 12})

    if random.random() < 0.35:
        powerups.append({'x': e['x'], 'y': e['y'] - 60, 'kind': random.randint(0, 3)})


def explode_barrel(o):
    global score
    score = score + 30
    add_explosion(o['x'], o['y'], True)
    add_debris(o['x'], o['y'], 10, (0.1, 0.15, 0.5))
    stains.append([o['x'], o['y'], random.uniform(90, 130)])
    for e in enemies:
        if distance(o['x'], o['y'], e['x'], e['y']) < 150:
            e['hp'] = e['hp'] - 40
            e['hit_t'] = 0.1
    if distance(o['x'], o['y'], player['x'], player['y']) < 150:
        damage_player(25)
    for other in obstacles:
        if other['kind'] == 'barrel' and other['hp'] > 0:
            if distance(o['x'], o['y'], other['x'], other['y']) < 120:
                other['hp'] = 0


def remove_broken_obstacles():
    global obstacles, score
    changed = True
    while changed:
        changed = False
        keep = []
        for o in obstacles:
            if o['hp'] <= 0:
                changed = True
                if o['kind'] == 'barrel':
                    explode_barrel(o)
                else:
                    score = score + 20
                    add_explosion(o['x'], o['y'], False)
                    add_debris(o['x'], o['y'], 8, (0.6, 0.4, 0.2))
            else:
                keep.append(o)
        obstacles = keep


def bomb_explode(x, y):
    add_explosion(x, y, True)
    for e in enemies:
        if e['drop'] == 0 and distance(x, y, e['x'], e['y']) < 110:
            e['hp'] = e['hp'] - 45
            e['hit_t'] = 0.1
    for o in obstacles:
        if (o['kind'] == 'crate' or o['kind'] == 'barrel') and distance(x, y, o['x'], o['y']) < 70:
            o['hp'] = 0
        if o['kind'] == 'tree' and o['fall'] == 0 and distance(x, y, o['x'], o['y']) < 90:
            o['fall'] = 1
            o['fall_dir'] = angle_to(x, y, o['x'], o['y'])
    remove_broken_obstacles()


def autopilot(dt):
    global gear, turn_dir, turn_t, route_i, stuck_t, reverse_t
    if route_i < 0:
        route_i = 0
        for i in range(len(ROUTE)):
            if distance(player['x'], player['y'], ROUTE[i][0], ROUTE[i][1]) < distance(player['x'], player['y'], ROUTE[route_i][0], ROUTE[route_i][1]):
                route_i = i

    if reverse_t > 0:
        reverse_t = reverse_t - dt
        gear = -1
        return
    real_speed = math.sqrt(player_vx * player_vx + player_vy * player_vy)
    if real_speed < 30 and gear > 0:
        stuck_t = stuck_t + dt
        if stuck_t > 1.0:
            stuck_t = 0
            reverse_t = 0.8
            route_i = -1
            return
    else:
        stuck_t = 0

    wx = ROUTE[route_i][0]
    wy = ROUTE[route_i][1]
    d = distance(player['x'], player['y'], wx, wy)
    if d < 110:
        route_i = (route_i + 1) % len(ROUTE)
        wx = ROUTE[route_i][0]
        wy = ROUTE[route_i][1]
        d = distance(player['x'], player['y'], wx, wy)

    diff = angle_diff(angle_to(player['x'], player['y'], wx, wy), player['angle'])
    if abs(diff) > 3:
        if diff > 0:
            turn_dir = 1
        else:
            turn_dir = -1
        turn_t = 0.05
    if abs(diff) > 30 or d < 250:
        gear = 1
    else:
        gear = 2


def update_player(dt):
    global ammo, ammo_timer, reload_t, big_cd, air_cd, speed_t, shield_t, triple_t
    global turn_t, turret_t, recoil_t, hurt_t, player_speed, player_vx, player_vy
    global mg_ammo, mg_cd
    reload_t = max(0, reload_t - dt)
    big_cd = max(0, big_cd - dt)
    air_cd = max(0, air_cd - dt)
    speed_t = max(0, speed_t - dt)
    shield_t = max(0, shield_t - dt)
    triple_t = max(0, triple_t - dt)
    turn_t = max(0, turn_t - dt)
    turret_t = max(0, turret_t - dt)
    recoil_t = max(0, recoil_t - dt)
    hurt_t = max(0, hurt_t - dt)
    mg_cd = max(0, mg_cd - dt)
    player['flash_t'] = max(0, player['flash_t'] - dt)

    if cheat_mode:
        autopilot(dt)

    target = {-1: -90, 0: 0, 1: 140, 2: 240}[gear]
    if speed_t > 0:
        target = target * 1.5
    if on_road(player['x'], player['y']):
        target = target * 1.25
    if in_ink(player['x'], player['y']):
        target = target * 0.5
    old_speed = player_speed
    if target == 0 or abs(target) < abs(player_speed) or target * player_speed < 0:
        rate = 260
    else:
        rate = 150
    if abs(target - player_speed) < rate * dt:
        player_speed = target
    elif target > player_speed:
        player_speed = player_speed + rate * dt
    else:
        player_speed = player_speed - rate * dt

    accel = (player_speed - old_speed) / max(dt, 0.001)
    target_pitch = max(-5, min(5, -accel * 0.025))
    player['pitch'] = player['pitch'] + (target_pitch - player['pitch']) * min(1, 8 * dt)

    rad = math.radians(player['angle'])
    nx = player['x'] + player_speed * dt * math.cos(rad)
    ny = player['y'] + player_speed * dt * math.sin(rad)
    old_x = player['x']
    old_y = player['y']
    if player_speed != 0:
        knock_trees(nx, ny, 35, player['angle'])
        if not blocked(nx, ny, 35):
            player['x'] = nx
            player['y'] = ny
        elif not blocked(nx, player['y'], 35):
            player['x'] = nx
            player_speed = player_speed * 0.9
        elif not blocked(player['x'], ny, 35):
            player['y'] = ny
            player_speed = player_speed * 0.9
        else:
            player_speed = player_speed * 0.3
            shake(0.05)
    if weather == 2 and not cheat_mode:
        wx = player['x'] + WIND_X * 0.4 * dt
        wy = player['y'] + WIND_Y * 0.4 * dt
        if not blocked(wx, wy, 35):
            player['x'] = wx
            player['y'] = wy
    player_vx = (player['x'] - old_x) / max(dt, 0.001)
    player_vy = (player['y'] - old_y) / max(dt, 0.001)

    moved = distance(old_x, old_y, player['x'], player['y'])
    player['trail'] = player['trail'] + moved
    if player['trail'] > 14:
        player['trail'] = 0
        add_track_marks(player)
    if abs(player_speed) > 120 and random.random() < 0.4:
        dust_col = (0.55, 0.5, 0.35)
        if weather == 2:
            dust_col = (0.4, 0.45, 0.5)
        add_smoke(player['x'] - 45 * math.cos(rad), player['y'] - 45 * math.sin(rad), 10, dust_col, 7)

    if turn_t > 0:
        turn_speed = 100 - 35 * min(1, abs(player_speed) / 240)
        player['angle'] = (player['angle'] + turn_dir * turn_speed * dt) % 360

    if turret_t > 0 and not cheat_mode:
        player['turret'] = (player['turret'] + turret_dir * 90 * dt) % 360

    if ammo < MAX_AMMO:
        ammo_timer = ammo_timer + dt
        if ammo_timer >= 0.8:
            ammo_timer = 0
            ammo = ammo + 1
    if mouse_down and weapon == 1:
        player_fire_mg()
    elif mg_ammo < MAX_MG:
        mg_ammo = min(MAX_MG, mg_ammo + 25 * dt)

    if cheat_mode and len(enemies) > 0:
        near = None
        near_dist = 99999
        for e in enemies:
            d = distance(player['x'], player['y'], e['x'], e['y'])
            if e['drop'] == 0 and d < near_dist and clear_shot(player['x'], player['y'], e['x'], e['y']):
                near = e
                near_dist = d
        if near is None:
            near = enemies[0]
            for e in enemies:
                if distance(player['x'], player['y'], e['x'], e['y']) < distance(player['x'], player['y'], near['x'], near['y']):
                    near = e
            near_dist = 99999
        target_a = angle_to(player['x'], player['y'], near['x'], near['y'])
        player['turret'] = angle_diff(target_a, player['angle'])

        if near_dist < 750:
            player_fire_cannon()


def update_enemies(dt):
    global enemies
    alive = []
    for e in enemies:
        if e['hp'] <= 0:
            kill_enemy(e)
            continue
        alive.append(e)
    enemies = alive

    lead = [0, 0.5, 1.0][difficulty]

    for e in enemies:
        e['hit_t'] = max(0, e['hit_t'] - dt)
        e['flash_t'] = max(0, e['flash_t'] - dt)

        if e['drop'] > 0:
            e['drop'] = e['drop'] - dt
            if e['drop'] <= 0:
                e['drop'] = 0
                add_explosion(e['x'], e['y'], False)
                shake(0.1)
            continue

        if e['hp'] < e['max_hp'] * 0.4:
            e['smoke_cd'] = e['smoke_cd'] - dt
            if e['smoke_cd'] <= 0:
                e['smoke_cd'] = 0.15
                add_smoke(e['x'], e['y'], 50 * e['scale'])

        dist = distance(e['x'], e['y'], player['x'], player['y'])
        target = angle_to(e['x'], e['y'], player['x'], player['y'])

        if river_side(e['y']) != river_side(player['y']):
            bx = BRIDGES[0]
            for b in BRIDGES:
                if abs(e['x'] - b) < abs(e['x'] - bx):
                    bx = b
            mid = (RIVER_Y1 + RIVER_Y2) / 2
            if abs(e['x'] - bx) > 35:
                gy = mid + river_side(e['y']) * 150
            else:
                gy = mid - river_side(e['y']) * 150
            target = angle_to(e['x'], e['y'], bx, gy)
            dist = 9999

        turn = 70 * dt
        diff = angle_diff(target, e['angle'])
        if abs(diff) < turn:
            e['angle'] = target
        elif diff > 0:
            e['angle'] = e['angle'] + turn
        else:
            e['angle'] = e['angle'] - turn

        flight = distance(e['x'], e['y'], player['x'], player['y']) / 400
        aim_x = player['x'] + player_vx * flight * lead
        aim_y = player['y'] + player_vy * flight * lead
        e['turret'] = angle_diff(angle_to(e['x'], e['y'], aim_x, aim_y), e['angle'])

        e['retreat'] = e['kind'] != 'boss' and e['hp'] < e['max_hp'] * 0.3

        keep_away = 250
        if e['kind'] == 'scout':
            keep_away = 180
        if e['kind'] == 'artillery':
            keep_away = 550

        move = 0
        move_angle = e['angle']
        if state == "play":
            if e['retreat'] and dist < 600:
                move = -0.7
            elif dist > keep_away:
                move = 1
                if e['kind'] == 'scout' and dist < 400:
                    move_angle = e['angle'] + 60 * e['dodge']
        if move != 0:
            rad = math.radians(move_angle)
            slow = 1
            if in_ink(e['x'], e['y']):
                slow = 0.5
            nx = e['x'] + move * slow * e['speed'] * dt * math.cos(rad)
            ny = e['y'] + move * slow * e['speed'] * dt * math.sin(rad)
            r = 35 * e['scale']
            hit_other = False
            for o in enemies:
                if o is not e and distance(nx, ny, o['x'], o['y']) < 80:
                    hit_other = True
            knock_trees(nx, ny, r, move_angle)
            if not blocked(nx, ny, r) and not hit_other:
                e['trail'] = e['trail'] + distance(e['x'], e['y'], nx, ny)
                e['x'] = nx
                e['y'] = ny
                if e['trail'] > 16:
                    e['trail'] = 0
                    add_track_marks(e)
            else:
                e['angle'] = e['angle'] + 120 * dt * e['dodge']
                if random.random() < 0.02:
                    e['dodge'] = -e['dodge']

        if state != "play":
            continue

        e['fire_cd'] = e['fire_cd'] - dt
        real_dist = distance(e['x'], e['y'], player['x'], player['y'])
        if e['fire_cd'] <= 0 and real_dist < 750:
            e['fire_cd'] = e['fire_rate'] + random.uniform(0, 0.8)
            miss = random.uniform(-8, 8)
            if e['kind'] == 'artillery':
                fire_arc_shell(e, aim_x + random.uniform(-40, 40), aim_y + random.uniform(-40, 40))
            elif e['kind'] == 'boss':
                tank_fire(e, 'enemy', [-15 + miss, miss, 15 + miss], 380, e['dmg'], 16)
            elif e['kind'] == 'heavy':
                tank_fire(e, 'enemy', [miss], 330, e['dmg'], 18)
            else:
                tank_fire(e, 'enemy', [miss], 400, e['dmg'], 10)

        if e['kind'] == 'boss' and e['hp'] < e['max_hp'] / 2:
            if not e['phase2']:
                e['phase2'] = True
                e['speed'] = 70
                shake(0.4)
                show_big_msg("THE SHARPENER IS ANGRY!", 2)
            e['ring_cd'] = e['ring_cd'] - dt
            if e['ring_cd'] <= 0:
                e['ring_cd'] = 4
                for a in range(0, 360, 24):
                    add_bullet(e['x'], e['y'], a, 260, e['dmg'] * 0.7, 'enemy', 12)


def update_bullets(dt):
    global bullets, shots_hit, hit_msg, hit_msg_t
    keep = []
    for b in bullets:
        rad = math.radians(b['angle'])
        b['x'] = b['x'] + b['speed'] * dt * math.cos(rad)
        b['y'] = b['y'] + b['speed'] * dt * math.sin(rad)
        b['life'] = b['life'] - dt
        if weather == 2 and not b['arc']:
            b['x'] = b['x'] + WIND_X * dt
            b['y'] = b['y'] + WIND_Y * dt

        if b['arc']:
            b['z'] = b['z'] + b['vz'] * dt
            b['vz'] = b['vz'] - GRAVITY * dt
            if b['z'] <= 0:
                add_explosion(b['x'], b['y'], True)
                if distance(b['x'], b['y'], player['x'], player['y']) < 100:
                    damage_player(b['dmg'])
                continue
            keep.append(b)
            continue

        if abs(b['x']) > ARENA or abs(b['y']) > ARENA or b['life'] <= 0:
            continue

        hit = False
        for o in obstacles:
            if o['kind'] == 'tree':
                continue
            if abs(b['x'] - o['x']) < o['s'] and abs(b['y'] - o['y']) < o['s']:
                hit = True
                if o['kind'] == 'crate' or o['kind'] == 'barrel':
                    if b['size'] > 5:
                        o['hp'] = o['hp'] - 1
                    if b['size'] > 15 and b['owner'] == 'player':
                        o['hp'] = 0
                break
        if hit:
            if b['size'] > 5:
                add_explosion(b['x'], b['y'], False)
            remove_broken_obstacles()
            continue

        if b['owner'] == 'player':
            for e in enemies:
                if e['drop'] > 0:
                    continue
                if distance(b['x'], b['y'], e['x'], e['y']) < 40 * e['scale']:
                    mult, text = armor_mult(e, b['angle'])
                    e['hp'] = e['hp'] - b['dmg'] * mult
                    e['hit_t'] = 0.1
                    shots_hit = shots_hit + 1
                    if text != "" and b['size'] > 5:
                        hit_msg = text
                        hit_msg_t = 1.0
                    hit = True
                    break
        else:
            if distance(b['x'], b['y'], player['x'], player['y']) < 40:
                mult, text = armor_mult(player, b['angle'])
                mult = 1 + (mult - 1) * 0.5
                damage_player(b['dmg'] * mult)
                hit = True
        if hit:
            if b['size'] > 5:
                add_explosion(b['x'], b['y'], False)
            continue

        keep.append(b)
    bullets = keep


def update_airstrike(dt):
    global plane, bombs
    if plane is not None:
        rad = math.radians(plane['angle'])
        step = 650 * dt
        plane['x'] = plane['x'] + step * math.cos(rad)
        plane['y'] = plane['y'] + step * math.sin(rad)
        plane['dist'] = plane['dist'] + step
        plane['drop_cd'] = plane['drop_cd'] - dt
        if 1100 < plane['dist'] < 1800 and plane['drop_cd'] <= 0:
            plane['drop_cd'] = 0.09
            bombs.append({'x': plane['x'], 'y': plane['y'], 'z': 280,
                          'vx': 650 * math.cos(rad) * 0.5, 'vy': 650 * math.sin(rad) * 0.5, 'vz': 0})
        if plane['dist'] > 3000:
            plane = None

    keep = []
    for b in bombs:
        b['x'] = b['x'] + b['vx'] * dt
        b['y'] = b['y'] + b['vy'] * dt
        b['vz'] = b['vz'] - GRAVITY * dt
        b['z'] = b['z'] + b['vz'] * dt
        if b['z'] <= 0:
            bomb_explode(b['x'], b['y'])
            continue
        keep.append(b)
    bombs = keep


def update_powerups(dt):
    global powerups, powerup_timer, speed_t, shield_t, triple_t
    powerup_timer = powerup_timer + dt
    if powerup_timer > 8 and len(powerups) < 3:
        powerup_timer = 0
        x, y = free_spot(30, 150)
        powerups.append({'x': x, 'y': y, 'kind': random.randint(0, 3)})

    keep = []
    for p in powerups:
        if distance(p['x'], p['y'], player['x'], player['y']) < 50:
            if p['kind'] == 0:
                player['hp'] = min(player['max_hp'], player['hp'] + 30)
                show_big_msg("TEA: +30 HEALTH", 1)
            elif p['kind'] == 1:
                speed_t = 8
                show_big_msg("ENERGY DRINK: SPEED", 1)
            elif p['kind'] == 2:
                shield_t = 8
                show_big_msg("STICKY NOTE: SHIELD", 1)
            else:
                triple_t = 8
                show_big_msg("HIGHLIGHTERS: TRIPLE SHOT", 1)
            add_debris(p['x'], p['y'], 6, (1, 1, 1))
            continue
        keep.append(p)
    powerups = keep


def update_effects(dt):
    global explosions, particles, shake_t, combo_t, combo_msg_t, hit_msg_t, big_msg_t, track_marks
    shake_t = max(0, shake_t - dt)
    combo_t = max(0, combo_t - dt)
    combo_msg_t = max(0, combo_msg_t - dt)
    hit_msg_t = max(0, hit_msg_t - dt)
    big_msg_t = max(0, big_msg_t - dt)

    keep = []
    for ex in explosions:
        ex['t'] = ex['t'] + dt
        if ex['t'] < 0.5:
            keep.append(ex)
    explosions = keep

    keep = []
    for p in particles:
        p['t'] = p['t'] - dt
        if p['t'] <= 0:
            continue
        p['x'] = p['x'] + p['vx'] * dt
        p['y'] = p['y'] + p['vy'] * dt
        p['z'] = p['z'] + p['vz'] * dt
        if p['type'] == 'smoke':
            p['size'] = p['size'] + 12 * dt
        else:
            p['vz'] = p['vz'] - GRAVITY * dt
            if p['z'] < 3:
                p['z'] = 3
                p['vx'] = p['vx'] * 0.5
                p['vy'] = p['vy'] * 0.5
                p['vz'] = 0
        keep.append(p)
    particles = keep[-300:]

    keep = []
    for m in track_marks:
        m[2] = m[2] - dt
        if m[2] > 0:
            keep.append(m)
    track_marks = keep[-600:]

    for o in obstacles:
        if o['kind'] == 'tree' and 0 < o['fall'] < 85:
            o['fall'] = min(85, o['fall'] + 160 * dt)
        if o['kind'] == 'wreck' and o['burn'] > 0:
            o['burn'] = o['burn'] - dt
            if random.random() < 0.25:
                add_smoke(o['x'], o['y'], 40 * o['scale'], (0.2, 0.2, 0.2), 10)

    global fan_angle
    if weather == 2:
        fan_angle = (fan_angle + 900 * dt) % 360
        for d in rain:
            d[0] = d[0] + 350 * dt
            d[1] = d[1] + 350 * dt
            d[2] = d[2] - 30 * dt + 40 * math.sin(game_time * 3 + d[0]) * dt
            if d[2] < 5 or distance(d[0], d[1], player['x'], player['y']) > 800:
                d[0] = player['x'] + random.uniform(-700, 300)
                d[1] = player['y'] + random.uniform(-700, 300)
                d[2] = random.uniform(40, 300)
        for p in particles:
            if p['type'] == 'smoke':
                p['x'] = p['x'] + WIND_X * 2 * dt
                p['y'] = p['y'] + WIND_Y * 2 * dt


def update_camera(dt):
    global cam_yaw
    target = player['angle'] + 180 + cam_offset
    cam_yaw = cam_yaw + angle_diff(target, cam_yaw) * min(1, 4 * dt)


def update_game():
    global last_time, game_time, level_msg_t, state, high_score, clear_t, play_time
    now = time.time()
    dt = now - last_time
    last_time = now
    if dt > 0.05:
        dt = 0.05
    if paused:
        return

    game_time = game_time + dt
    level_msg_t = max(0, level_msg_t - dt)
    update_effects(dt)

    if state == "menu":
        return
    update_camera(dt)
    if state == "over" or state == "win":
        update_enemies(dt)
        return

    play_time = play_time + dt
    update_player(dt)
    update_enemies(dt)
    update_bullets(dt)
    update_airstrike(dt)
    update_powerups(dt)

    if score > high_score:
        high_score = score

    if state == "play" and len(enemies) == 0:
        state = "clear"
        clear_t = 2.5
        bullets.clear()
    if state == "clear":
        clear_t = clear_t - dt
        if clear_t <= 0:
            if level < 3:
                player['hp'] = min(player['max_hp'], player['hp'] + 30)
                state = "play"
                start_level(level + 1)
            else:
                state = "win"
                save_high_score()


def sky_colors():
    if weather == 1:
        return (0.12, 0.12, 0.25), (0.01, 0.01, 0.06)
    if weather == 2:
        return (0.58, 0.6, 0.65), (0.3, 0.32, 0.38)
    return (0.8, 0.9, 1.0), (0.25, 0.5, 0.92)


def sky_wall(x1, y1, x2, y2, low, high, h):
    glColor3f(low[0], low[1], low[2])
    glVertex3f(x1, y1, -10)
    glVertex3f(x2, y2, -10)
    glColor3f(high[0], high[1], high[2])
    glVertex3f(x2, y2, h)
    glVertex3f(x1, y1, h)


def room_colors():
    if weather == 1:
        return (0.16, 0.13, 0.18), (0.07, 0.06, 0.1)
    return (0.82, 0.78, 0.68), (0.93, 0.91, 0.84)


def room_wall(x1, y1, x2, y2, low, high):
    glColor3f(low[0], low[1], low[2])
    glVertex3f(x1, y1, -1500)
    glVertex3f(x2, y2, -1500)
    glColor3f(high[0], high[1], high[2])
    glVertex3f(x2, y2, 2500)
    glVertex3f(x1, y1, 2500)


def draw_sky():
    low, high = room_colors()
    s = SKY
    glBegin(GL_QUADS)
    room_wall(-s, s, s, s, low, high)
    room_wall(-s, -s, s, -s, low, high)
    room_wall(s, -s, s, s, low, high)
    room_wall(-s, -s, -s, s, low, high)
    glColor3f(high[0], high[1], high[2])
    flat_rect(-s, -s, s, s, 2500)
    L = light_level()
    glColor3f(0.35 * L, 0.25 * L, 0.18 * L)
    flat_rect(-s, -s, s, s, -1500)

    if weather == 1:
        glColor3f(0.03, 0.05, 0.15)
        glVertex3f(-900, s - 5, 200)
        glVertex3f(900, s - 5, 200)
        glColor3f(0.01, 0.02, 0.08)
    else:
        glColor3f(0.75, 0.88, 1.0)
        glVertex3f(-900, s - 5, 200)
        glVertex3f(900, s - 5, 200)
        glColor3f(0.35, 0.6, 0.95)
    glVertex3f(900, s - 5, 1500)
    glVertex3f(-900, s - 5, 1500)

    glColor3f(0.6 * L, 0.2 * L, 0.25 * L)
    for cx in [-1150, 1150]:
        glVertex3f(cx - 230, s - 8, -100)
        glVertex3f(cx + 230, s - 8, -100)
        glVertex3f(cx + 230, s - 8, 1650)
        glVertex3f(cx - 230, s - 8, 1650)

    poster_cols = [(0.95, 0.75, 0.2), (0.3, 0.6, 0.85), (0.85, 0.35, 0.35)]
    for i in range(3):
        c = poster_cols[i]
        y1 = -1800 + i * 1300
        glColor3f(c[0] * L, c[1] * L, c[2] * L)
        glVertex3f(-s + 5, y1, 500)
        glVertex3f(-s + 5, y1 + 900, 500)
        glVertex3f(-s + 5, y1 + 900, 1600)
        glVertex3f(-s + 5, y1, 1600)
        glColor3f(0.95 * L, 0.95 * L, 0.9 * L)
        glVertex3f(-s + 6, y1 + 150, 800)
        glVertex3f(-s + 6, y1 + 750, 800)
        glVertex3f(-s + 6, y1 + 750, 1300)
        glVertex3f(-s + 6, y1 + 150, 1300)
    glEnd()

    set_view(0, s, 0)
    for f in [(0, 200, 1860, 40), (0, 1500, 1860, 40), (0, 850, 1800, 30)]:
        glPushMatrix()
        glTranslatef(f[0], s - 15, f[1])
        shaded_box(f[2], 20, f[3], (0.95, 0.95, 0.92))
        glPopMatrix()
    for fx in [-920, 0, 920]:
        glPushMatrix()
        glTranslatef(fx, s - 15, 850)
        shaded_box(40, 20, 1340, (0.95, 0.95, 0.92))
        glPopMatrix()
    if weather == 1:
        glPushMatrix()
        glTranslatef(450, s - 30, 1150)
        glColor3f(0.9, 0.9, 0.8)
        sphere(90, 14)
        glPopMatrix()


def draw_floor():
    L = light_level()
    d = DESK
    glBegin(GL_QUADS)
    i = 0
    x = -d
    while x < d:
        n = tile_noise[i % len(tile_noise)]
        if i % 2 == 0:
            c = (0.62 + n, 0.42 + n, 0.24 + n * 0.5)
        else:
            c = (0.56 + n, 0.37 + n, 0.2 + n * 0.5)
        glColor3f(c[0] * L, c[1] * L, c[2] * L)
        glVertex3f(x, -d, 0)
        glVertex3f(x + 160, -d, 0)
        glColor3f((c[0] + 0.05) * L, (c[1] + 0.04) * L, (c[2] + 0.02) * L)
        glVertex3f(x + 160, d, 0)
        glVertex3f(x, d, 0)
        x = x + 160
        i = i + 1
    glColor3f(0.3 * L, 0.2 * L, 0.12 * L)
    x = -d
    while x <= d:
        glVertex3f(x - 2, -d, 0.1)
        glVertex3f(x + 2, -d, 0.1)
        glVertex3f(x + 2, d, 0.1)
        glVertex3f(x - 2, d, 0.1)
        x = x + 160
    glColor3f(0.4 * L, 0.26 * L, 0.15 * L)
    glVertex3f(-d, -d, 0)
    glVertex3f(d, -d, 0)
    glVertex3f(d, -d, -80)
    glVertex3f(-d, -d, -80)
    glVertex3f(d, -d, 0)
    glVertex3f(d, d, 0)
    glVertex3f(d, d, -80)
    glVertex3f(d, -d, -80)
    glVertex3f(-d, -d, 0)
    glVertex3f(-d, d, 0)
    glVertex3f(-d, d, -80)
    glVertex3f(-d, -d, -80)
    glVertex3f(-d, d, 0)
    glVertex3f(d, d, 0)
    glVertex3f(d, d, -80)
    glVertex3f(-d, d, -80)
    glEnd()


def flat_rect(x1, y1, x2, y2, z):
    glVertex3f(x1, y1, z)
    glVertex3f(x2, y1, z)
    glVertex3f(x2, y2, z)
    glVertex3f(x1, y2, z)


def draw_roads_and_river():
    L = light_level()
    glBegin(GL_QUADS)
    glColor3f(0.96 * L, 0.96 * L, 0.92 * L)
    for rd in ROADS:
        flat_rect(rd[0], rd[1], rd[2], rd[3], 0.3)
    glColor3f(0.5 * L, 0.65 * L, 0.9 * L)
    for rd in ROADS:
        if rd[2] - rd[0] > rd[3] - rd[1]:
            y = rd[1] + 20
            while y < rd[3]:
                flat_rect(rd[0], y - 1.5, rd[2], y + 1.5, 0.35)
                y = y + 25
        else:
            x = rd[0] + 20
            while x < rd[2]:
                flat_rect(x - 1.5, rd[1], x + 1.5, rd[3], 0.35)
                x = x + 25
    glEnd()

    glBegin(GL_QUADS)
    glColor3f(0.3 * L, 0.17 * L, 0.08 * L)
    flat_rect(-ARENA, RIVER_Y1 - 14, ARENA, RIVER_Y2 + 14, 0.4)
    x = -ARENA
    while x < ARENA:
        w1 = 0.05 * math.sin(game_time * 1.5 + x * 0.01)
        w2 = 0.05 * math.sin(game_time * 1.5 + (x + 100) * 0.01)
        glColor3f((0.38 + w1) * L, (0.22 + w1) * L, (0.1 + w1) * L)
        glVertex3f(x, RIVER_Y1, 0.6)
        glColor3f((0.38 + w2) * L, (0.22 + w2) * L, (0.1 + w2) * L)
        glVertex3f(x + 100, RIVER_Y1, 0.6)
        glColor3f((0.5 + w2) * L, (0.32 + w2) * L, (0.16 + w2) * L)
        glVertex3f(x + 100, RIVER_Y2, 0.6)
        glColor3f((0.5 + w1) * L, (0.32 + w1) * L, (0.16 + w1) * L)
        glVertex3f(x, RIVER_Y2, 0.6)
        x = x + 100
    glEnd()

    glBegin(GL_QUADS)
    glColor3f(0.08 * L, 0.1 * L, 0.35 * L)
    for s in stains:
        for a in range(0, 360, 30):
            r1 = math.radians(a)
            r2 = math.radians(a + 30)
            glVertex3f(s[0], s[1], 0.7)
            glVertex3f(s[0] + s[2] * math.cos(r1), s[1] + s[2] * math.sin(r1), 0.7)
            glVertex3f(s[0] + s[2] * math.cos(r2), s[1] + s[2] * math.sin(r2), 0.7)
            glVertex3f(s[0], s[1], 0.7)
    glEnd()

    for bx in BRIDGES:
        set_view(bx, (RIVER_Y1 + RIVER_Y2) / 2, 0)
        glPushMatrix()
        glTranslatef(bx, (RIVER_Y1 + RIVER_Y2) / 2, 3)
        shaded_box(130, 210, 6, (0.95, 0.85, 0.35))
        glPopMatrix()
        glBegin(GL_QUADS)
        glColor3f(0.1, 0.1, 0.1)
        y = RIVER_Y1 - 100
        k = 0
        while y < RIVER_Y2 + 100:
            mark = 12
            if k % 5 == 0:
                mark = 30
            glVertex3f(bx - 65, y, 6.2)
            glVertex3f(bx - 65 + mark, y, 6.2)
            glVertex3f(bx - 65 + mark, y + 2, 6.2)
            glVertex3f(bx - 65, y + 2, 6.2)
            y = y + 20
            k = k + 1
        glEnd()


def wall_shade(normal_angle):
    b = 0.5 + 0.4 * max(0, math.cos(math.radians(normal_angle - SUN_ANGLE)))
    b = b * light_level()
    glColor3f(0.7 * b, 0.68 * b, 0.64 * b)


def draw_boundary():
    L = light_level()
    a = ARENA
    t = 22
    glBegin(GL_QUADS)
    k = 0
    s = -a
    while s < a:
        for side in range(4):
            c, h = mountains[k % len(mountains)]
            k = k + 1
            if side == 0:
                x1, y1, x2, y2 = s, a, s + 100, a + t
            elif side == 1:
                x1, y1, x2, y2 = s, -a - t, s + 100, -a
            elif side == 2:
                x1, y1, x2, y2 = a, s, a + t, s + 100
            else:
                x1, y1, x2, y2 = -a - t, s, -a, s + 100
            b = 0.75 * L
            glColor3f(c[0] * b, c[1] * b, c[2] * b)
            if side == 0:
                glVertex3f(x1, y1, 0)
                glVertex3f(x2, y1, 0)
                glVertex3f(x2, y1, h)
                glVertex3f(x1, y1, h)
            elif side == 1:
                glVertex3f(x1, y2, 0)
                glVertex3f(x2, y2, 0)
                glVertex3f(x2, y2, h)
                glVertex3f(x1, y2, h)
            elif side == 2:
                glVertex3f(x1, y1, 0)
                glVertex3f(x1, y2, 0)
                glVertex3f(x1, y2, h)
                glVertex3f(x1, y1, h)
            else:
                glVertex3f(x2, y1, 0)
                glVertex3f(x2, y2, 0)
                glVertex3f(x2, y2, h)
                glVertex3f(x2, y1, h)
            glColor3f(0.92 * L, 0.9 * L, 0.82 * L)
            flat_rect(x1 + 2, y1 + 2, x2 - 2, y2 - 2, h)
        s = s + 100
    glEnd()


def ground_quad(x, y, size, z):
    glVertex3f(x - size, y - size, z)
    glVertex3f(x + size, y - size, z)
    glVertex3f(x + size, y + size, z)
    glVertex3f(x - size, y + size, z)


def draw_ground_marks():
    L = light_level()
    glColor3f(0.36 * L, 0.24 * L, 0.13 * L)
    glBegin(GL_QUADS)
    for m in track_marks:
        ground_quad(m[0], m[1], 5, 0.5)
    glEnd()

    glColor3f(0.4 * L, 0.27 * L, 0.15 * L)
    glBegin(GL_QUADS)
    if state != "menu":
        ground_quad(player['x'], player['y'], 42, 1)
    for e in enemies:
        ground_quad(e['x'], e['y'], 42 * e['scale'] * (1 - e['drop'] * 0.6), 1)
    for b in bullets:
        ground_quad(b['x'], b['y'], b['size'] * 0.6, 1)
    for b in bombs:
        ground_quad(b['x'], b['y'], 8, 1)
    for o in obstacles:
        if o['kind'] == 'tree' and o['fall'] == 0:
            ground_quad(o['x'] + 8, o['y'] - 8, 26 * o['size'], 1)
    if plane is not None:
        ground_quad(plane['x'], plane['y'], 40, 1)
    glEnd()

    glPointSize(5)
    glBegin(GL_POINTS)
    for b in bullets:
        if b['arc']:
            if int(game_time * 8) % 2 == 0:
                glColor3f(1, 0, 0)
            else:
                glColor3f(1, 0.6, 0)
            for a in range(0, 360, 15):
                r = math.radians(a)
                glVertex3f(b['tx'] + 100 * math.cos(r), b['ty'] + 100 * math.sin(r), 2)
    glEnd()


def enemy_colors(e):
    if e['kind'] == 'boss':
        if e['phase2'] and int(game_time * 6) % 2 == 0:
            return (0.85, 0.2, 0.2), (0.5, 0.1, 0.1)
        return (0.72, 0.72, 0.78), (0.55, 0.55, 0.6)
    if e['kind'] == 'scout':
        return (0.95, 0.8, 0.2), (0.8, 0.65, 0.1)
    if e['kind'] == 'heavy':
        return (0.35, 0.35, 0.38), (0.25, 0.25, 0.28)
    if e['kind'] == 'artillery':
        return (0.65, 0.5, 0.75), (0.5, 0.38, 0.6)
    return (0.85, 0.35, 0.25), (0.7, 0.25, 0.18)


def draw_tracks_and_wheels():
    glPushMatrix()
    glTranslatef(0, 28, 10)
    shaded_box(85, 15, 20, (0.2, 0.2, 0.2))
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, -28, 10)
    shaded_box(85, 15, 20, (0.2, 0.2, 0.2))
    glPopMatrix()

    glColor3f(0.4 * light_level(), 0.4 * light_level(), 0.4 * light_level())
    for wx in [-28, 0, 28]:
        glPushMatrix()
        glTranslatef(wx, 30, 10)
        glRotatef(-90, 1, 0, 0)
        cylinder(10, 10, 8)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(wx, -38, 10)
        glRotatef(-90, 1, 0, 0)
        cylinder(10, 10, 8)
        glPopMatrix()


def draw_tank(t, body_col, turret_col):
    L = light_level()
    set_view(t['x'], t['y'], t['angle'])
    glPushMatrix()
    glTranslatef(t['x'], t['y'], t['drop'] * 500)
    glScalef(t['scale'], t['scale'], t['scale'])
    glRotatef(t['angle'], 0, 0, 1)
    glRotatef(t['pitch'], 0, 1, 0)

    if t['hit_t'] > 0:
        body_col = (1, 1, 1)
        turret_col = (1, 1, 1)

    draw_tracks_and_wheels()

    glPushMatrix()
    glTranslatef(0, 0, 26)
    shaded_box(70, 50, 20, body_col)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(36, 0, 24)
    glRotatef(-30, 0, 1, 0)
    shaded_box(12, 48, 15, body_col)
    glPopMatrix()

    glColor3f(0.2 * L, 0.2 * L, 0.2 * L)
    for side in [-12, 12]:
        glPushMatrix()
        glTranslatef(-36, side, 30)
        glRotatef(-90, 0, 1, 0)
        cylinder(3, 3, 8, 6)
        glPopMatrix()

    glRotatef(t['turret'], 0, 0, 1)
    set_view(t['x'], t['y'], t['angle'] + t['turret'])
    glPushMatrix()
    glTranslatef(0, 0, 44)
    shaded_box(36, 30, 17, turret_col)
    glPopMatrix()

    if t['kind'] == 'boss':
        glPushMatrix()
        glTranslatef(0, 0, 56)
        shaded_box(40, 6, 12, (0.85, 0.85, 0.9))
        glPopMatrix()

    glPushMatrix()
    glTranslatef(-5, 8, 52)
    shiny_cylinder(7, 7, 6, (turret_col[0] * 0.85, turret_col[1] * 0.85, turret_col[2] * 0.85), 10)
    glPopMatrix()

    glColor3f(0.2 * L, 0.2 * L, 0.2 * L)
    glPushMatrix()
    glTranslatef(10, -12, 56)
    glRotatef(90, 0, 1, 0)
    cylinder(1.5, 1.5, 18, 6)
    glPopMatrix()

    kick = 0
    if t['kind'] == 'player':
        kick = recoil_t * 40
    glColor3f(0.28 * L, 0.28 * L, 0.28 * L)
    glPushMatrix()
    glTranslatef(10 - kick, 0, 44)
    if t['kind'] == 'artillery':
        glRotatef(60, 0, 1, 0)
    else:
        glRotatef(90, 0, 1, 0)
    cylinder(5, 4, t['barrel'])
    glPopMatrix()

    if t['flash_t'] > 0:
        glColor3f(1, 0.9, 0.2)
        glPushMatrix()
        if t['kind'] == 'artillery':
            glTranslatef(50, 0, 80)
        else:
            glTranslatef(t['barrel'] + 14, 0, 44)
        sphere(10, 8)
        glPopMatrix()

    glPopMatrix()


def draw_health_bar(t):
    w = 30 * t['scale']
    z = 75 * t['scale'] + t['drop'] * 500
    part = max(0, t['hp'] / t['max_hp'])
    glBegin(GL_QUADS)
    glColor3f(0.8, 0, 0)
    glVertex3f(t['x'] - w, t['y'], z)
    glVertex3f(t['x'] + w, t['y'], z)
    glVertex3f(t['x'] + w, t['y'], z + 6)
    glVertex3f(t['x'] - w, t['y'], z + 6)
    glColor3f(0, 0.9, 0)
    glVertex3f(t['x'] - w, t['y'] - 1, z)
    glVertex3f(t['x'] - w + 2 * w * part, t['y'] - 1, z)
    glVertex3f(t['x'] - w + 2 * w * part, t['y'] - 1, z + 6)
    glVertex3f(t['x'] - w, t['y'] - 1, z + 6)
    glEnd()


def draw_shield():
    glColor3f(0, 1, 1)
    glPointSize(6)
    glBegin(GL_POINTS)
    for i in range(0, 360, 15):
        a = math.radians(i + game_time * 90)
        glVertex3f(player['x'] + 55 * math.cos(a), player['y'] + 55 * math.sin(a), 30)
        glVertex3f(player['x'] + 45 * math.cos(-a), player['y'] + 45 * math.sin(-a), 55)
    glEnd()


def draw_player():
    if state == "over":
        draw_wreck({'x': player['x'], 'y': player['y'], 'angle': player['angle'], 'scale': 1, 'burn': 5})
        return
    draw_tank(player, (0.2, 0.35, 0.8), (0.3, 0.5, 1.0))
    if shield_t > 0 or cheat_mode:
        draw_shield()


def draw_enemy(e):
    colors = enemy_colors(e)
    draw_tank(e, colors[0], colors[1])
    draw_health_bar(e)


def draw_wreck(o):
    set_view(o['x'], o['y'], o['angle'])
    glPushMatrix()
    glTranslatef(o['x'], o['y'], 0)
    glScalef(o['scale'], o['scale'], o['scale'])
    glRotatef(o['angle'], 0, 0, 1)
    glRotatef(6, 1, 0, 0)
    draw_tracks_and_wheels()
    glPushMatrix()
    glTranslatef(0, 0, 24)
    shaded_box(70, 50, 17, (0.18, 0.15, 0.12))
    glPopMatrix()
    if o['burn'] > 0:
        flick = 0.7 + 0.3 * math.sin(game_time * 25 + o['x'])
        glPushMatrix()
        glTranslatef(0, 0, 38)
        glColor3f(0.9, 0.25 * flick, 0)
        sphere(15 * flick, 8)
        glColor3f(1, 0.6, 0.05)
        glTranslatef(4, 2, 5)
        sphere(10 * flick, 8)
        glColor3f(1, 0.95, 0.5)
        glTranslatef(2, 1, 4)
        sphere(5 * flick, 8)
        glPopMatrix()
    glPopMatrix()


def draw_tree(o):
    set_view(o['x'], o['y'], 0)
    glPushMatrix()
    glTranslatef(o['x'], o['y'], 0)
    glScalef(o['size'], o['size'], o['size'])
    if o['fall'] > 0:
        glRotatef(o['fall_dir'], 0, 0, 1)
        glRotatef(o['fall'], 0, 1, 0)
    glTranslatef(0, 0, 18)
    shiny_cylinder(9, 9, 100, o['col'], 6)
    glPushMatrix()
    glTranslatef(0, 0, -18)
    glColor3f(0.9 * light_level(), 0.75 * light_level(), 0.5 * light_level())
    cylinder(1, 9, 18, 6)
    glColor3f(0.15, 0.15, 0.15)
    cylinder(0.5, 3, 5, 6)
    glPopMatrix()
    glTranslatef(0, 0, 100)
    glColor3f(0.75 * light_level(), 0.75 * light_level(), 0.78 * light_level())
    cylinder(9.5, 9.5, 8, 8)
    glTranslatef(0, 0, 8)
    shiny_cylinder(9, 9, 12, (1, 0.6, 0.65), 8)
    glPopMatrix()


def draw_obstacle(o):
    if o['kind'] == 'wreck':
        draw_wreck(o)
        return
    if o['kind'] == 'tree':
        draw_tree(o)
        return
    set_view(o['x'], o['y'], 0)
    glPushMatrix()
    glTranslatef(o['x'], o['y'], 0)
    if o['kind'] == 'wall':
        z = 0
        for bk in o['books']:
            glPushMatrix()
            glTranslatef(bk[1], 0, z + 13)
            glRotatef(bk[2], 0, 0, 1)
            set_view(o['x'], o['y'], bk[2])
            shaded_box(82, 76, 24, bk[0], False)
            glPopMatrix()
            z = z + 26
        if eye_z > z:
            glBegin(GL_QUADS)
            glColor3f(0.95 * light_level(), 0.93 * light_level(), 0.85 * light_level())
            flat_rect(-38, -36, 38, 36, z)
            glEnd()
    elif o['kind'] == 'crate':
        set_view(o['x'], o['y'], o['angle'])
        glRotatef(o['angle'], 0, 0, 1)
        if o['hp'] == 2:
            col = (1, 0.65, 0.7)
        else:
            col = (0.85, 0.5, 0.55)
        glTranslatef(0, 0, 18)
        shaded_box(64, 38, 36, col, eye_z > 36)
        glTranslatef(-8, 0, 0)
        shaded_box(36, 40, 38, (0.2, 0.4, 0.85), eye_z > 37)
    else:
        shiny_cylinder(20, 20, 38, (0.12, 0.15, 0.45), 14)
        glTranslatef(0, 0, 38)
        glColor3f(0.1 * light_level(), 0.12 * light_level(), 0.35 * light_level())
        cylinder(20, 9, 8, 14)
        glTranslatef(0, 0, 8)
        shiny_cylinder(10, 10, 12, (0.15, 0.15, 0.15), 10)
    glPopMatrix()


def draw_powerup(p):
    bob = 30 + 8 * math.sin(game_time * 3)
    glPushMatrix()
    glTranslatef(p['x'], p['y'], bob)
    glRotatef(game_time * 120, 0, 0, 1)
    set_view(p['x'], p['y'], game_time * 120)
    if p['kind'] == 0:
        shiny_cylinder(14, 17, 26, (1, 1, 1), 12)
        glColor3f(0.6, 0.3, 0.1)
        glTranslatef(0, 0, 24)
        glScalef(1, 1, 0.1)
        sphere(15, 10)
        glScalef(1, 1, 10)
        glTranslatef(18, 0, -12)
        shaded_box(6, 4, 14, (1, 1, 1))
    elif p['kind'] == 1:
        shiny_cylinder(11, 11, 34, (0.9, 0.15, 0.15), 12)
        glTranslatef(0, 0, 12)
        shiny_cylinder(11.5, 11.5, 10, (0.95, 0.85, 0.2), 12)
    elif p['kind'] == 2:
        shaded_box(34, 34, 4, (1, 0.95, 0.3))
        glTranslatef(0, 0, 3)
        shaded_box(24, 3, 2, (0.3, 0.3, 0.6))
    else:
        hl = [(1, 1, 0.2), (0.4, 1, 0.4), (1, 0.4, 0.8)]
        for i in range(3):
            glPushMatrix()
            glTranslatef(-14 + i * 14, 0, -4)
            shiny_cylinder(6, 6, 34, hl[i], 8)
            glPopMatrix()
    glPopMatrix()


def draw_bullet(b):
    glPushMatrix()
    glTranslatef(b['x'], b['y'], b['z'])
    if b['arc']:
        set_view(b['x'], b['y'], 0)
        shiny_sphere(b['size'] * 0.8, (0.95, 0.95, 0.9), 7)
        glPopMatrix()
        return
    if b['owner'] == 'player':
        glColor3f(1, 1, 0)
    else:
        glColor3f(1, 0.2, 0.2)
    glRotatef(b['angle'], 0, 0, 1)
    glScalef(1.6, 0.7, 0.7)
    glutSolidCube(b['size'])
    glPopMatrix()


def draw_bomb(b):
    glPushMatrix()
    glTranslatef(b['x'], b['y'], b['z'])
    set_view(b['x'], b['y'], 0)
    glColor3f(0.75, 0.75, 0.75)
    glTranslatef(0, 0, -16)
    cylinder(0.5, 1.5, 16, 6)
    glTranslatef(0, 0, 16)
    shiny_cylinder(5, 9, 10, (0.9, 0.1, 0.1), 10)
    glTranslatef(0, 0, 10)
    shiny_sphere(9, (0.9, 0.1, 0.1), 10)
    glPopMatrix()


def draw_plane():
    set_view(plane['x'], plane['y'], plane['angle'])
    glPushMatrix()
    glTranslatef(plane['x'], plane['y'], 300)
    glRotatef(plane['angle'], 0, 0, 1)
    glPushMatrix()
    glTranslatef(0, 0, -8)
    shaded_box(160, 8, 18, (0.92, 0.92, 0.9))
    glPopMatrix()
    for side in [-1, 1]:
        glPushMatrix()
        glTranslatef(-15, side * 45, 0)
        glRotatef(side * -12, 0, 0, 1)
        glRotatef(side * 10, 1, 0, 0)
        shaded_box(130, 85, 2, (1, 1, 0.97))
        glPopMatrix()
    glPopMatrix()


def draw_explosion(ex):
    part = ex['t'] / 0.5
    if ex['big']:
        r = 20 + 90 * part
    else:
        r = 8 + 25 * part
    set_view(ex['x'], ex['y'], 0)
    glPushMatrix()
    glTranslatef(ex['x'], ex['y'], 30)
    glColor3f(0.85 - 0.4 * part, 0.2 - 0.1 * part, 0.02)
    sphere(r, 14)
    toward_camera(r * 0.2)
    glColor3f(1, 0.55 - 0.3 * part, 0.05)
    sphere(r * 0.72, 12)
    toward_camera(r * 0.15)
    glColor3f(1, 0.95, 0.6 - 0.4 * part)
    sphere(r * 0.4 * (1 - part * 0.5), 10)
    glPopMatrix()


def draw_particle(p):
    glPushMatrix()
    glTranslatef(p['x'], p['y'], p['z'])
    L = light_level()
    glColor3f(p['col'][0] * L, p['col'][1] * L, p['col'][2] * L)
    if p['type'] == 'smoke':
        sphere(p['size'], 6)
    elif p['type'] == 'turret':
        glRotatef(p['t'] * 300, 1, 0.5, 0)
        glScalef(0.7, 0.6, 0.35)
        glutSolidCube(p['size'])
    else:
        glRotatef(p['t'] * 500, 1, 1, 0)
        glutSolidCube(p['size'])
    glPopMatrix()


def draw_rain():
    if weather != 2:
        return
    glColor3f(0.97, 0.97, 0.95)
    glPointSize(3)
    glBegin(GL_POINTS)
    for d in rain:
        glVertex3f(d[0], d[1], d[2])
    glEnd()


def draw_decor(d):
    L = light_level()
    set_view(d['x'], d['y'], 0)
    glPushMatrix()
    glTranslatef(d['x'], d['y'], 0)
    if d['kind'] == 'lamp':
        shiny_cylinder(150, 160, 40, (0.2, 0.2, 0.22), 20)
        glTranslatef(0, 0, 40)
        shiny_cylinder(18, 18, 900, (0.25, 0.25, 0.28), 10)
        glTranslatef(0, 0, 900)
        shiny_sphere(30, (0.3, 0.3, 0.32), 10)
        glRotatef(angle_to(d['x'], d['y'], 0, 0), 0, 0, 1)
        glRotatef(120, 0, 1, 0)
        glColor3f(0.15 * L + 0.1, 0.45 * L + 0.1, 0.35 * L + 0.1)
        cylinder(60, 220, 220, 20)
        glTranslatef(0, 0, 70)
        if weather == 1:
            glColor3f(1, 0.95, 0.6)
        else:
            glColor3f(0.95, 0.92, 0.8)
        sphere(70, 14)
    elif d['kind'] == 'mug':
        shiny_cylinder(200, 200, 420, (0.85, 0.25, 0.2), 24)
        glPushMatrix()
        glTranslatef(0, 0, 400)
        glColor3f(0.3 * L, 0.17 * L, 0.08 * L)
        glScalef(1, 1, 0.05)
        sphere(190, 20)
        glPopMatrix()
        a = angle_to(d['x'], d['y'], 0, 0)
        glRotatef(a, 0, 0, 1)
        set_view(d['x'], d['y'], a)
        for part in [(230, 0, 300, 70, 40, 40), (230, 0, 120, 70, 40, 40), (265, 0, 210, 40, 40, 220)]:
            glPushMatrix()
            glTranslatef(part[0], part[1], part[2])
            shaded_box(part[3], part[4], part[5], (0.85, 0.25, 0.2))
            glPopMatrix()
    elif d['kind'] == 'cup':
        shiny_cylinder(170, 170, 380, (0.3, 0.5, 0.75), 20)
        pens = [(0.95, 0.75, 0.1), (0.9, 0.2, 0.2), (0.2, 0.7, 0.3), (0.1, 0.1, 0.1), (0.6, 0.3, 0.8)]
        for i in range(5):
            glPushMatrix()
            a = math.radians(i * 72)
            glTranslatef(80 * math.cos(a), 80 * math.sin(a), 100)
            glRotatef(i * 72, 0, 0, 1)
            glRotatef(14, 0, 1, 0)
            shiny_cylinder(18, 18, 520, pens[i], 6)
            glPopMatrix()
    else:
        shiny_cylinder(140, 150, 40, (0.85, 0.85, 0.88), 20)
        glTranslatef(0, 0, 40)
        shiny_cylinder(20, 20, 420, (0.8, 0.8, 0.83), 10)
        glTranslatef(0, 0, 450)
        a = angle_to(d['x'], d['y'], 0, 0)
        glRotatef(a, 0, 0, 1)
        shiny_sphere(70, (0.85, 0.85, 0.88), 14)
        glTranslatef(80, 0, 0)
        glRotatef(fan_angle, 1, 0, 0)
        for i in range(3):
            glPushMatrix()
            glRotatef(i * 120, 1, 0, 0)
            glTranslatef(0, 0, 130)
            set_view(d['x'], d['y'], a)
            shaded_box(8, 90, 220, (0.3, 0.6, 0.9))
            glPopMatrix()
    glPopMatrix()


def draw_world():
    items = []
    for o in obstacles:
        items.append((distance(o['x'], o['y'], eye_x, eye_y), 'obstacle', o))
    for e in enemies:
        items.append((distance(e['x'], e['y'], eye_x, eye_y), 'enemy', e))
    for p in powerups:
        items.append((distance(p['x'], p['y'], eye_x, eye_y), 'powerup', p))
    for b in bullets:
        items.append((distance(b['x'], b['y'], eye_x, eye_y), 'bullet', b))
    for b in bombs:
        items.append((distance(b['x'], b['y'], eye_x, eye_y), 'bomb', b))
    for d in decor:
        items.append((distance(d['x'], d['y'], eye_x, eye_y) + 150, 'decor', d))
    if state != "menu":
        items.append((distance(player['x'], player['y'], eye_x, eye_y), 'player', player))
    for ex in explosions:
        items.append((distance(ex['x'], ex['y'], eye_x, eye_y) - 1, 'explosion', ex))
    for p in particles:
        items.append((distance(p['x'], p['y'], eye_x, eye_y) - 2, 'particle', p))

    if state != "menu" and camera_mode != 2:
        fx = look_x - eye_x
        fy = look_y - eye_y
        f = math.sqrt(fx * fx + fy * fy)
        if f > 1:
            fx = fx / f
            fy = fy / f
            seen = []
            for item in items:
                o = item[2]
                if (o['x'] - eye_x) * fx + (o['y'] - eye_y) * fy > -150:
                    seen.append(item)
            items = seen

    items.sort(key=lambda item: item[0], reverse=True)

    for item in items:
        kind = item[1]
        obj = item[2]
        if kind == 'obstacle':
            draw_obstacle(obj)
        elif kind == 'enemy':
            draw_enemy(obj)
        elif kind == 'powerup':
            draw_powerup(obj)
        elif kind == 'bullet':
            draw_bullet(obj)
        elif kind == 'bomb':
            draw_bomb(obj)
        elif kind == 'decor':
            draw_decor(obj)
        elif kind == 'player':
            draw_player()
        elif kind == 'explosion':
            draw_explosion(obj)
        else:
            draw_particle(obj)

    if plane is not None:
        draw_plane()


def draw_minimap():
    x0 = 800
    y0 = 50
    size = 180
    k = size / (2 * ARENA)

    start_2d()
    rect_2d(x0 - 3, y0 - 3, x0 + size + 3, y0 + size + 3, 1, 1, 1)
    rect_2d(x0, y0, x0 + size, y0 + size, 0.45, 0.3, 0.17)
    for rd in ROADS:
        rect_2d(x0 + (rd[0] + ARENA) * k, y0 + (rd[1] + ARENA) * k,
                x0 + (rd[2] + ARENA) * k, y0 + (rd[3] + ARENA) * k, 0.9, 0.9, 0.85)
    rect_2d(x0, y0 + (RIVER_Y1 + ARENA) * k, x0 + size, y0 + (RIVER_Y2 + ARENA) * k, 0.3, 0.17, 0.08)
    for bx in BRIDGES:
        rect_2d(x0 + (bx - 60 + ARENA) * k, y0 + (RIVER_Y1 + ARENA) * k,
                x0 + (bx + 60 + ARENA) * k, y0 + (RIVER_Y2 + ARENA) * k, 0.95, 0.85, 0.35)

    glPointSize(4)
    glBegin(GL_POINTS)
    for o in obstacles:
        if o['kind'] == 'wall':
            glColor3f(0.7, 0.4, 0.3)
        elif o['kind'] == 'crate':
            glColor3f(0.8, 0.6, 0.3)
        elif o['kind'] == 'tree':
            glColor3f(0.1, 0.6, 0.1)
        elif o['kind'] == 'wreck':
            glColor3f(0.3, 0.3, 0.3)
        else:
            glColor3f(1, 0.2, 0.2)
        glVertex3f(x0 + (o['x'] + ARENA) * k, y0 + (o['y'] + ARENA) * k, 0)
    for p in powerups:
        glColor3f(1, 1, 1)
        glVertex3f(x0 + (p['x'] + ARENA) * k, y0 + (p['y'] + ARENA) * k, 0)
    glEnd()

    glPointSize(7)
    glBegin(GL_POINTS)
    for e in enemies:
        if e['kind'] == 'boss':
            glColor3f(1, 0, 1)
        elif e['kind'] == 'artillery':
            glColor3f(1, 0.6, 0)
        else:
            glColor3f(1, 0, 0)
        glVertex3f(x0 + (e['x'] + ARENA) * k, y0 + (e['y'] + ARENA) * k, 0)
    glColor3f(0.3, 0.6, 1)
    px = x0 + (player['x'] + ARENA) * k
    py = y0 + (player['y'] + ARENA) * k
    glVertex3f(px, py, 0)
    glEnd()

    glPointSize(3)
    glBegin(GL_POINTS)
    rad = math.radians(player['angle'] + player['turret'])
    for d in range(6, 18, 3):
        glVertex3f(px + d * math.cos(rad), py + d * math.sin(rad), 0)
    glEnd()
    end_2d()


def draw_bars():
    start_2d()
    part = max(0, player['hp'] / player['max_hp'])
    rect_2d(10, 735, 260, 755, 0.3, 0, 0)
    if part > 0.5:
        rect_2d(10, 735, 10 + 250 * part, 755, 0, 0.8, 0)
    elif part > 0.25:
        rect_2d(10, 735, 10 + 250 * part, 755, 0.9, 0.7, 0)
    else:
        rect_2d(10, 735, 10 + 250 * part, 755, 0.9, 0, 0)

    load = 1 - reload_t / RELOAD_TIME
    rect_2d(10, 575, 160, 585, 0.2, 0.2, 0.2)
    rect_2d(10, 575, 10 + 150 * load, 585, 0.2, 0.8, 1)
    charge = 1 - big_cd / 5
    rect_2d(10, 550, 160, 560, 0.2, 0.2, 0.2)
    rect_2d(10, 550, 10 + 150 * charge, 560, 1, 0.6, 0)
    air = 1 - air_cd / AIR_COOLDOWN
    rect_2d(10, 525, 160, 535, 0.2, 0.2, 0.2)
    rect_2d(10, 525, 10 + 150 * air, 535, 0.9, 0.2, 0.9)

    sp = min(1, abs(player_speed) / 360)
    rect_2d(800, 20, 980, 32, 0.2, 0.2, 0.2)
    rect_2d(800, 20, 800 + 180 * sp, 32, 0.9, 0.9, 0.9)

    if hurt_t > 0:
        rect_2d(0, 0, 1000, 12, 1, 0, 0)
        rect_2d(0, 788, 1000, 800, 1, 0, 0)
        rect_2d(0, 0, 12, 800, 1, 0, 0)
        rect_2d(988, 0, 1000, 800, 1, 0, 0)

    if camera_mode == 1:
        rect_2d(495, 420, 505, 423, 1, 1, 1)
        rect_2d(475, 430, 490, 433, 1, 1, 1)
        rect_2d(510, 430, 525, 433, 1, 1, 1)
        rect_2d(498, 440, 501, 455, 1, 1, 1)
    end_2d()


def draw_menu():
    start_2d()
    rect_2d(250, 230, 750, 610, 0.08, 0.06, 0.12)
    rect_2d(250, 605, 750, 610, 1, 0.6, 0)
    rect_2d(250, 230, 750, 235, 1, 0.6, 0)
    end_2d()
    draw_text(440, 575, "DESK WARS", GLUT_BITMAP_HELVETICA_18, (1, 0.75, 0.1))
    draw_text(330, 548, "Tiny tanks battle on a messy study desk")
    draw_text(310, 505, "Choose difficulty to start:")
    draw_text(310, 478, "1 = EASY      2 = NORMAL      3 = HARD", GLUT_BITMAP_HELVETICA_18, (0.4, 1, 0.4))
    draw_text(310, 435, "Destroy all enemy tanks in 3 levels.")
    draw_text(310, 410, "Hit tanks from BEHIND for double damage!")
    draw_text(310, 385, "Paper is fast, ink is slow, cross the coffee on rulers.")
    draw_text(310, 345, "W/S gear   A/D turn   Q/E turret")
    draw_text(310, 320, "Click fire   X switch gun   SPACE big shot")
    draw_text(310, 295, "F paper airplane   N day/night/fan   Right click camera")
    draw_text(310, 255, f"High Score: {high_score}")


def draw_hud():
    if state == "menu":
        draw_menu()
        return

    draw_bars()
    if cheat_mode:
        draw_text(270, 738, "INFINITE (cheat)", GLUT_BITMAP_HELVETICA_18, (1, 0.85, 0.1))
    else:
        draw_text(270, 738, f"{int(player['hp'])} HP")
    draw_text(10, 770, f"Level {level}/3   Enemies: {len(enemies)}   {diff_names[difficulty]}")
    draw_text(10, 710, f"Score: {score}     High Score: {high_score}")
    draw_text(10, 685, f"Weapon: {weapon_names[weapon]}  (X to switch)")
    draw_text(10, 660, f"Shells: {ammo}/{MAX_AMMO}    MG: {int(mg_ammo)}/{MAX_MG}")

    power_text = "Power-ups:"
    if speed_t > 0:
        power_text = power_text + f"  Speed {speed_t:.0f}s"
    if shield_t > 0:
        power_text = power_text + f"  Shield {shield_t:.0f}s"
    if triple_t > 0:
        power_text = power_text + f"  Triple {triple_t:.0f}s"
    if speed_t <= 0 and shield_t <= 0 and triple_t <= 0:
        power_text = power_text + "  none"
    draw_text(10, 635, power_text)
    cheat_text = "OFF"
    if cheat_mode:
        cheat_text = "ON (autopilot + auto aim + fire)"
        if camera_mode == 1:
            cheat_text = cheat_text + "  V view: " + ("ON" if cheat_vision else "OFF")
    draw_text(10, 600, f"{camera_names[camera_mode]}   {weather_names[weather]}   Cheat: {cheat_text}")

    if reload_t > 0:
        draw_text(170, 573, "Reloading...")
    else:
        draw_text(170, 573, "Cannon READY", GLUT_BITMAP_HELVETICA_18, (0.4, 1, 0.4))
    if big_cd > 0:
        draw_text(170, 548, f"Big Shot {big_cd:.1f}s")
    else:
        draw_text(170, 548, "Big Shot READY (SPACE)", GLUT_BITMAP_HELVETICA_18, (0.4, 1, 0.4))
    if air_cd > 0:
        draw_text(170, 523, f"Paper plane {air_cd:.0f}s")
    else:
        draw_text(170, 523, "Paper plane READY (F)", GLUT_BITMAP_HELVETICA_18, (0.4, 1, 0.4))

    road_text = ""
    if on_road(player['x'], player['y']):
        road_text = "  PAPER +25%"
    if in_ink(player['x'], player['y']):
        road_text = "  INK -50%"
    draw_text(800, 38, f"{int(abs(player_speed) * 0.25)} km/h  {gear_names[gear]}{road_text}")
    draw_text(10, 30, "W/S gear  A/D turn  Q/E turret  Click fire  X gun  SPACE big  F paper plane", GLUT_BITMAP_HELVETICA_18, (1, 1, 1), False)
    draw_text(10, 8, "Right click camera  Arrows  P pause  R restart  C cheat  V cheat view  N day/night/fan  M menu", GLUT_BITMAP_HELVETICA_18, (1, 1, 1), False)

    draw_minimap()

    if combo_msg_t > 0:
        draw_text(430, 610, combo_msg, GLUT_BITMAP_HELVETICA_18, (1, 0.85, 0.1))
    if hit_msg_t > 0:
        draw_text(445, 500, hit_msg, GLUT_BITMAP_HELVETICA_18, (1, 0.5, 0.1))
    if big_msg_t > 0:
        draw_text(410, 640, big_msg, GLUT_BITMAP_HELVETICA_18, (0.4, 1, 1))

    accuracy = 0
    if shots_fired > 0:
        accuracy = int(100 * shots_hit / shots_fired)
    if state == "over":
        draw_text(420, 470, "GAME OVER", GLUT_BITMAP_HELVETICA_18, (1, 0.25, 0.2))
        draw_text(340, 440, f"Score: {score}    High Score: {high_score}")
        draw_text(340, 410, f"Kills: {kills}   Accuracy: {accuracy}%   Time: {int(play_time)}s")
        draw_text(370, 380, 'Press "R" to try again')
    elif state == "win":
        draw_text(330, 470, "YOU WIN! ALL ENEMIES DESTROYED", GLUT_BITMAP_HELVETICA_18, (0.3, 1, 0.3))
        draw_text(340, 440, f"Score: {score}    High Score: {high_score}")
        draw_text(340, 410, f"Kills: {kills}   Accuracy: {accuracy}%   Time: {int(play_time)}s")
        draw_text(370, 380, 'Press "R" to play again')
    elif state == "clear":
        draw_text(410, 470, f"LEVEL {level} CLEAR!", GLUT_BITMAP_HELVETICA_18, (0.3, 1, 0.3))
        draw_text(390, 440, "Get ready for the next level")
    elif paused:
        draw_text(450, 470, "PAUSED")
        draw_text(400, 440, 'Press "P" to continue')
    elif level_msg_t > 0:
        draw_text(450, 470, f"LEVEL {level}", GLUT_BITMAP_HELVETICA_18, (1, 0.85, 0.1))
        if level == 2:
            draw_text(300, 440, "Paper ball artillery! Move away from the red circles!")
        if level == 3:
            draw_text(370, 440, "Watch out for THE SHARPENER!")


def keyboardListener(key, x, y):
    global cheat_mode, weather, paused, gear, turn_dir, turn_t, difficulty, state
    global turret_dir, turret_t, weapon, cheat_vision, route_i
    if key == b'n':
        weather = (weather + 1) % 3
        return

    if state == "menu":
        if key in (b'1', b'2', b'3'):
            difficulty = int(key) - 1
            reset_game()
        return

    if key == b'm':
        state = "menu"
        paused = False
        return
    if key == b'r':
        reset_game()
        return
    if key == b'p' and state == "play":
        paused = not paused
        return
    if paused or state == "over" or state == "win":
        return

    if key == b'c':
        cheat_mode = not cheat_mode
        if cheat_mode:
            route_i = -1
            show_big_msg("CHEAT ON: autopilot + auto aim + auto fire", 1.5)
        else:
            player['turret'] = 0
            gear = 0
            show_big_msg("CHEAT OFF", 1)
    if key == b'v':
        cheat_vision = not cheat_vision
        if cheat_vision:
            show_big_msg("CHEAT VISION ON", 1)
        else:
            show_big_msg("CHEAT VISION OFF", 1)
    if key == b'x':
        weapon = 1 - weapon

    if cheat_mode and key in (b'w', b's', b'a', b'd'):
        return

    if key == b'w':
        gear = min(2, gear + 1)
    if key == b's':
        gear = max(-1, gear - 1)

    if key == b'a':
        turn_dir = 1
        turn_t = 0.12
    if key == b'd':
        turn_dir = -1
        turn_t = 0.12
    if key == b'q':
        turret_dir = 1
        turret_t = 0.12
    if key == b'e':
        turret_dir = -1
        turret_t = 0.12

    if key == b' ':
        player_big_shot()
    if key == b'f':
        call_airstrike()


def specialKeyListener(key, x, y):
    global cam_offset, cam_height
    if key == GLUT_KEY_UP:
        cam_height = min(1200, cam_height + 20)
    if key == GLUT_KEY_DOWN:
        cam_height = max(60, cam_height - 20)
    if key == GLUT_KEY_LEFT:
        cam_offset = (cam_offset + 5) % 360
    if key == GLUT_KEY_RIGHT:
        cam_offset = (cam_offset - 5) % 360


def mouseListener(button, state_btn, x, y):
    global camera_mode, mouse_down
    if button == GLUT_LEFT_BUTTON:
        if state_btn == GLUT_DOWN:
            mouse_down = True
            if weapon == 0:
                player_fire_cannon()
        else:
            mouse_down = False
    if button == GLUT_RIGHT_BUTTON and state_btn == GLUT_DOWN:
        camera_mode = (camera_mode + 1) % 3


def setupCamera():
    global eye_x, eye_y, eye_z, look_x, look_y
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 1, 9000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    sx = 0
    sy = 0
    sz = 0
    if shake_t > 0:
        sx = random.uniform(-1, 1) * 40 * shake_t
        sy = random.uniform(-1, 1) * 40 * shake_t
        sz = random.uniform(-1, 1) * 40 * shake_t

    if state == "menu":
        a = math.radians(game_time * 8)
        eye_x = 1900 * math.cos(a)
        eye_y = 1900 * math.sin(a)
        eye_z = 900
        look_x = 0
        look_y = 0
        gluLookAt(eye_x, eye_y, eye_z, 0, 0, 0, 0, 0, 1)
        return

    px = player['x']
    py = player['y']
    if camera_mode == 0:
        rad = math.radians(cam_yaw)
        eye_x = px + cam_dist * math.cos(rad) + sx
        eye_y = py + cam_dist * math.sin(rad) + sy
        eye_z = cam_height + sz
        look_x = px
        look_y = py
        gluLookAt(eye_x, eye_y, eye_z, px + sx, py + sy, 40, 0, 0, 1)
    elif camera_mode == 1:
        if cheat_mode and not cheat_vision:
            rad = math.radians(player['angle'])
        else:
            rad = math.radians(player['angle'] + player['turret'])
        eye_x = px - 30 * math.cos(rad) + sx
        eye_y = py - 30 * math.sin(rad) + sy
        eye_z = 75 + sz
        look_x = px + 300 * math.cos(rad)
        look_y = py + 300 * math.sin(rad)
        gluLookAt(eye_x, eye_y, eye_z,
                  px + 300 * math.cos(rad), py + 300 * math.sin(rad), 40,
                  0, 0, 1)
    else:
        eye_x = sx
        eye_y = -1 + sy
        eye_z = 1750
        gluLookAt(eye_x, eye_y, eye_z, sx, sy, 0, 0, 1, 0)


def idle():
    update_game()
    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, WIN_W, WIN_H)
    setupCamera()

    draw_sky()
    draw_floor()
    draw_roads_and_river()
    draw_ground_marks()
    draw_boundary()
    draw_world()
    draw_rain()
    draw_hud()

    glutSwapBuffers()


def main():
    global last_time, player, state, QUAD
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"Desk Wars - Group 2")

    QUAD = gluNewQuadric()
    load_high_score()
    make_stars()
    make_rain()
    make_scenery()
    reset_game()
    state = "menu"
    for e in enemies:
        e['drop'] = 0
    last_time = time.time()

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()


if __name__ == "__main__":
    main()
