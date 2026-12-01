import os
import pygame
import numpy as np
import random
import math
import time
from OpenGL.GL import *
from OpenGL.GLU import *

# =========================================================
# INITIALIZATION & GPU SETUP
# =========================================================
pygame.init()
WIDTH, HEIGHT = 1250, 900
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.OPENGL | pygame.DOUBLEBUF)
pygame.display.set_caption("Space Maze - 3D Stickman Edition")
clock = pygame.time.Clock()
FPS = 60

# Audio Setup for Dance Tracks
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DANCE_SONGS = {
    "disco": os.path.join(SCRIPT_DIR, "Danika House.mp3"),
    "hakken": os.path.join(SCRIPT_DIR, "TNT - 2003 (Official Hardstyle Video).mp3"),
}
mixer_ready = False
is_muted = False

try:
    pygame.mixer.init()
    mixer_ready = True
    for mode, path in DANCE_SONGS.items():
        if not os.path.exists(path):
            print(f"Warning: Could not find '{path}'. Place it in the same folder as this script.")
except pygame.error as err:
    print(f"Audio initialization warning: {err}")

# OpenGL 3D Viewport Setup
glEnable(GL_DEPTH_TEST)
glMatrixMode(GL_PROJECTION)
gluPerspective(45, (WIDTH / HEIGHT), 0.1, 3000.0)
glMatrixMode(GL_MODELVIEW)

# Colors (Space & Neon Theme)
SPACE_FLOOR = (0.06, 0.07, 0.14)
WALL_COLOR = (0.32, 0.36, 0.46)
WALL_DARK = (0.14, 0.16, 0.22)
GOLD = (1.0, 0.78, 0.15)
START_GREEN = (0.16, 0.88, 0.32)
FINISH_WHITE = (0.95, 0.95, 0.95)
WATER_BLUE = (0.05, 0.45, 0.85)
WATER_RIM = (0.25, 0.75, 1.0)

# Stickman Colors
STICKMAN_HEAD = (0.96, 0.96, 0.98)
STICKMAN_TORSO = (0.15, 0.65, 1.0)
STICKMAN_LIMB = (0.92, 0.92, 0.95)
STICKMAN_LEG = (0.85, 0.25, 0.30)

FIREWORK_COLORS = [(0.15, 0.55, 1.0), (1.0, 0.31, 0.58), (0.66, 0.27, 1.0)]
HAKKEN_COLORS = [(1.0, 0.25, 0.10), (1.0, 0.85, 0.15), (0.15, 0.90, 1.0), (1.0, 1.0, 1.0)]

# Generate 350 Space Stars
stars = []
for _ in range(350):
    stars.append((
        random.uniform(-1600, 1600),
        random.uniform(-200, 700),
        random.uniform(-1600, 1600),
        random.uniform(0.45, 1.0)
    ))

# Game Settings
PLAYER_RADIUS = 12
PLAYER_SPEED = 200
JUMP_DURATION = 0.55
JUMP_COOLDOWN = 0.65
JUMP_HEIGHT = 42
jump_timer = 0.0
jump_cooldown = 0.0

WATER_HOLE_COUNT = 9
WATER_HOLE_RADIUS = 15
water_holes = []
water_hole_cells = set()

ENEMY_RADIUS = 12
ENEMY_SPEED = 65

COLS = 21
ROWS = 15
CELL = 70
WALL_THICKNESS = 12
WALL_HEIGHT = 42

MAZE_WIDTH = COLS * CELL
MAZE_HEIGHT = ROWS * CELL

START_CELL = (0, ROWS // 2)
FINISH_CELL = (COLS - 1, ROWS // 2)

START_POSITION = np.array([
    START_CELL[0] * CELL + CELL / 2 - MAZE_WIDTH / 2,
    0.0,
    START_CELL[1] * CELL + CELL / 2 - MAZE_HEIGHT / 2
], dtype=float)
position = START_POSITION.copy()
facing_angle = 90.0
walk_timer = 0.0
dance_mode = None  # None, "disco", or "hakken"
dance_timer = 0.0
top_down_view = False

SILVER_VALUE = 50
GOLD_VALUE = 100
TOTAL_MEDALS = 4

MAX_PARTICLES = 300
spark_timer = 0.0
particles = []

score = 0
collected_medals = 0
level = 1
start_time = time.time()

font = pygame.font.SysFont("Arial", 21)
small_font = pygame.font.SysFont("Arial", 17)
prompt_font = pygame.font.SysFont("Arial", 16, bold=True)
top_hud_tex = None
bottom_hud_tex = None

# HUD Button Rectangles
DANCE_BTN_RECT = pygame.Rect(WIDTH - 690, 10, 168, 38)
HAKKEN_BTN_RECT = pygame.Rect(WIDTH - 512, 10, 174, 38)
MUTE_BTN_RECT = pygame.Rect(WIDTH - 328, 10, 154, 38)
MAP_BTN_RECT = pygame.Rect(WIDTH - 164, 10, 152, 38)

# =========================================================
# DANCE & AUDIO CONTROL
# =========================================================
def apply_music_volume():
    if mixer_ready:
        pygame.mixer.music.set_volume(0.0 if is_muted else 0.85)

def toggle_mute():
    global is_muted
    is_muted = not is_muted
    apply_music_volume()

def stop_dance():
    global dance_mode
    if dance_mode is not None:
        dance_mode = None
        if mixer_ready:
            pygame.mixer.music.stop()

def toggle_dance(mode):
    global dance_mode, dance_timer
    if dance_mode == mode:
        stop_dance()
        return

    dance_mode = mode
    dance_timer = 0.0
    if mixer_ready:
        song_path = DANCE_SONGS.get(mode)
        if song_path and os.path.exists(song_path):
            try:
                pygame.mixer.music.stop()
                pygame.mixer.music.load(song_path)
                apply_music_volume()
                pygame.mixer.music.play(-1)
            except pygame.error as err:
                print(f"Could not play '{song_path}': {err}")
        else:
            pygame.mixer.music.stop()

# =========================================================
# MAZE GENERATION (DFS)
# =========================================================
DIRECTIONS = {
    "N": (0, -1, "S"),
    "E": (1, 0, "W"),
    "S": (0, 1, "N"),
    "W": (-1, 0, "E")
}
maze = []

def generate_maze():
    global maze
    maze = [
        [
            {"walls": {"N": True, "E": True, "S": True, "W": True}, "visited": False}
            for _ in range(COLS)
        ]
        for _ in range(ROWS)
    ]
    stack = [START_CELL]
    sx, sy = START_CELL
    maze[sy][sx]["visited"] = True
    while stack:
        x, y = stack[-1]
        neighbors = []
        for direction, (dx, dy, opposite) in DIRECTIONS.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < COLS and 0 <= ny < ROWS and not maze[ny][nx]["visited"]:
                neighbors.append((nx, ny, direction, opposite))
        if neighbors:
            nx, ny, direction, opposite = random.choice(neighbors)
            maze[y][x]["walls"][direction] = False
            maze[ny][nx]["walls"][opposite] = False
            maze[ny][nx]["visited"] = True
            stack.append((nx, ny))
        else:
            stack.pop()
    maze[START_CELL[1]][START_CELL[0]]["walls"]["W"] = False
    maze[FINISH_CELL[1]][FINISH_CELL[0]]["walls"]["E"] = False

def cell_center_3d(cell):
    x, y = cell
    return np.array([
        x * CELL + CELL / 2 - MAZE_WIDTH / 2,
        0.0,
        y * CELL + CELL / 2 - MAZE_HEIGHT / 2
    ], dtype=float)

# =========================================================
# PARTICLE SYSTEM
# =========================================================
def add_particle(p):
    particles.append(p)
    if len(particles) > MAX_PARTICLES:
        particles.pop(0)

def create_spark(pos, color=(0.25, 0.85, 1.0)):
    angle = random.uniform(0, 2 * math.pi)
    speed = random.uniform(20, 75)
    add_particle({
        "pos": np.array([pos[0], 3.0, pos[2]], dtype=float),
        "vel": np.array([math.cos(angle) * speed, random.uniform(15, 45), math.sin(angle) * speed], dtype=float),
        "life": random.uniform(0.35, 0.7),
        "color": color
    })

def create_firework(pos_2d):
    world_pos = np.array([position[0], 35.0, position[2]], dtype=float)
    for _ in range(90):
        angle = random.uniform(0, 2 * math.pi)
        elev = random.uniform(-0.2, 1.5)
        speed = random.uniform(50, 200)
        add_particle({
            "pos": world_pos.copy(),
            "vel": np.array([math.cos(angle) * speed, math.sin(elev) * speed, math.sin(angle) * speed], dtype=float),
            "life": random.uniform(0.8, 1.5),
            "color": random.choice(FIREWORK_COLORS)
        })

def update_particles(dt):
    global particles
    alive = []
    for p in particles:
        p["pos"] += p["vel"] * dt
        p["vel"][1] -= 98.0 * dt
        p["life"] -= dt
        if p["life"] > 0:
            alive.append(p)
    particles = alive

# =========================================================
# COLLISION & WALLS
# =========================================================
def get_wall_segments():
    segments = []
    half_t = WALL_THICKNESS / 2
    for y in range(ROWS):
        for x in range(COLS):
            px = x * CELL - MAZE_WIDTH / 2
            pz = y * CELL - MAZE_HEIGHT / 2
            cell = maze[y][x]["walls"]
            if cell["N"]:
                segments.append(((px - half_t, pz - half_t), (px + CELL + half_t, pz - half_t)))
            if cell["W"]:
                segments.append(((px - half_t, pz - half_t), (px - half_t, pz + CELL + half_t)))
            if cell["E"] and x == COLS - 1:
                segments.append(((px + CELL - half_t, pz - half_t), (px + CELL - half_t, pz + CELL + half_t)))
            if cell["S"] and y == ROWS - 1:
                segments.append(((px - half_t, pz + CELL - half_t), (px + CELL + half_t, pz + CELL - half_t)))
    return segments

wall_segments = []

def circle_hits_wall(pos, radius):
    for (x1, z1), (x2, z2) in wall_segments:
        px, pz = pos[0], pos[2]
        dx, dz = x2 - x1, z2 - z1
        if dx == 0 and dz == 0:
            continue
        t = max(0.0, min(1.0, ((px - x1) * dx + (pz - z1) * dz) / (dx * dx + dz * dz)))
        cx, cz = x1 + t * dx, z1 + t * dz
        if (px - cx) ** 2 + (pz - cz) ** 2 < radius ** 2:
            return True
    return False

def move_player(direction, dt):
    global position
    movement = direction * PLAYER_SPEED * dt
    steps = max(1, int(math.ceil(abs(movement[0]) + abs(movement[2])) / 4))
    step_vec = movement / steps
    for _ in range(steps):
        new_pos = position.copy()
        new_pos[0] += step_vec[0]
        if not circle_hits_wall(new_pos, PLAYER_RADIUS):
            position[0] = new_pos[0]
        new_pos = position.copy()
        new_pos[2] += step_vec[2]
        if not circle_hits_wall(new_pos, PLAYER_RADIUS):
            position[2] = new_pos[2]

# =========================================================
# GAME ENTITIES
# =========================================================
def generate_water_holes():
    global water_holes, water_hole_cells
    water_holes = []
    water_hole_cells = set()
    available = [(x, y) for y in range(ROWS) for x in range(COLS) if (x, y) not in [START_CELL, FINISH_CELL]]
    random.shuffle(available)
    for cell in available[:WATER_HOLE_COUNT]:
        water_hole_cells.add(cell)
        water_holes.append(cell_center_3d(cell))

def check_water_collision():
    if jump_timer > 0:
        return False
    for pos in water_holes:
        if np.linalg.norm(position[[0, 2]] - pos[[0, 2]]) < PLAYER_RADIUS + WATER_HOLE_RADIUS:
            reset_player()
            return True
    return False

enemies = []
def generate_enemies():
    global enemies
    enemies = []
    count = min(2 + level, 8)
    available = [
        (x, y) for y in range(ROWS) for x in range(COLS)
        if (x, y) not in [START_CELL, FINISH_CELL] and (x, y) not in water_hole_cells
    ]
    random.shuffle(available)
    for cell in available[:count]:
        enemies.append({
            "cell": cell,
            "target": cell,
            "pos": cell_center_3d(cell),
            "speed": ENEMY_SPEED + random.uniform(-10, 15)
        })

def update_enemies(dt):
    for e in enemies:
        target_pos = cell_center_3d(e["target"])
        direction = target_pos - e["pos"]
        direction[1] = 0.0
        dist = np.linalg.norm(direction)
        if dist < 3.0:
            x, y = e["cell"]
            neighbors = []
            for d, (dx, dy, _) in DIRECTIONS.items():
                if not maze[y][x]["walls"][d]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < COLS and 0 <= ny < ROWS:
                        neighbors.append((nx, ny))
            if neighbors:
                e["cell"] = e["target"]
                e["target"] = random.choice(neighbors)
        else:
            direction /= dist
            e["pos"][0] += direction[0] * e["speed"] * dt
            e["pos"][2] += direction[2] * e["speed"] * dt
            e["pos"][1] = 22.0 + math.sin(time.time() * 6 + e["pos"][0]) * 5.0

def check_enemy_collision():
    for e in enemies:
        if np.linalg.norm(position[[0, 2]] - e["pos"][[0, 2]]) < PLAYER_RADIUS + ENEMY_RADIUS:
            if jump_timer <= 0:
                reset_player()
                return True
    return False

medals = []
def generate_medals():
    global medals
    medals = []
    available = [
        (x, y) for y in range(ROWS) for x in range(COLS)
        if (x, y) not in [START_CELL, FINISH_CELL] and (x, y) not in water_hole_cells
    ]
    random.shuffle(available)
    rewards = [("silver", SILVER_VALUE), ("silver", SILVER_VALUE), ("silver", SILVER_VALUE), ("gold", GOLD_VALUE)]
    for cell, (m_type, val) in zip(available[:4], rewards):
        medals.append({
            "pos": cell_center_3d(cell),
            "type": m_type,
            "value": val,
            "collected": False
        })

def update_medals():
    global score, collected_medals
    for m in medals:
        if not m["collected"] and np.linalg.norm(position[[0, 2]] - m["pos"][[0, 2]]) < PLAYER_RADIUS + 16:
            m["collected"] = True
            score += m["value"]
            collected_medals += 1

def reset_player():
    global spark_timer, jump_timer, jump_cooldown, facing_angle, dance_timer
    position[:] = START_POSITION
    facing_angle = 90.0
    spark_timer = 0.0
    jump_timer = 0.0
    jump_cooldown = 0.0
    dance_timer = 0.0
    stop_dance()

def complete_level():
    global level
    level += 1
    generate_level()

def generate_level():
    global collected_medals, wall_segments, start_time
    reset_player()
    collected_medals = 0
    particles.clear()
    generate_maze()
    wall_segments = get_wall_segments()
    generate_water_holes()
    generate_medals()
    generate_enemies()
    start_time = time.time()

def check_finish():
    if np.linalg.norm(position[[0, 2]] - cell_center_3d(FINISH_CELL)[[0, 2]]) < 22:
        if collected_medals == TOTAL_MEDALS:
            complete_level()
        else:
            reset_player()

# =========================================================
# OPENGL DRAWING FUNCTIONS (WITH DIRECTIONAL SHADING)
# =========================================================
def draw_shaded_cube(x, y, z, sx, sy, sz, color):
    dx, dy, dz = sx / 2, sy / 2, sz / 2
    r, g, b = color

    top_col = (min(1.0, r * 1.25), min(1.0, g * 1.25), min(1.0, b * 1.25))
    front_col = (r, g, b)
    side_col = (r * 0.75, g * 0.75, b * 0.75)
    back_col = (r * 0.60, g * 0.60, b * 0.60)

    glBegin(GL_QUADS)
    # Top (+Y)
    glColor3fv(top_col)
    glVertex3f(x - dx, y + dy, z - dz); glVertex3f(x - dx, y + dy, z + dz)
    glVertex3f(x + dx, y + dy, z + dz); glVertex3f(x + dx, y + dy, z - dz)

    # Bottom (-Y)
    glColor3fv(back_col)
    glVertex3f(x - dx, y - dy, z - dz); glVertex3f(x + dx, y - dy, z - dz)
    glVertex3f(x + dx, y - dy, z + dz); glVertex3f(x - dx, y - dy, z + dz)

    # Front (+Z)
    glColor3fv(front_col)
    glVertex3f(x - dx, y - dy, z + dz); glVertex3f(x + dx, y - dy, z + dz)
    glVertex3f(x + dx, y + dy, z + dz); glVertex3f(x - dx, y + dy, z + dz)

    # Back (-Z)
    glColor3fv(back_col)
    glVertex3f(x - dx, y - dy, z - dz); glVertex3f(x - dx, y + dy, z - dz)
    glVertex3f(x + dx, y + dy, z - dz); glVertex3f(x + dx, y - dy, z - dz)

    # Right (+X)
    glColor3fv(side_col)
    glVertex3f(x + dx, y - dy, z - dz); glVertex3f(x + dx, y + dy, z - dz)
    glVertex3f(x + dx, y + dy, z + dz); glVertex3f(x + dx, y - dy, z + dz)

    # Left (-X)
    glColor3fv(side_col)
    glVertex3f(x - dx, y - dy, z - dz); glVertex3f(x - dx, y - dy, z + dz)
    glVertex3f(x - dx, y + dy, z + dz); glVertex3f(x - dx, y + dy, z - dz)
    glEnd()

def draw_stickman(x, y, z, moving, jump_offset, angle_deg, current_dance):
    glPushMatrix()

    if current_dance == "disco":
        # Rhythmic bounce, body tilt, and disco groove
        bounce = abs(math.sin(dance_timer * 10.0)) * 4.5
        body_tilt = math.sin(dance_timer * 5.0) * 14.0
        dance_yaw = math.sin(dance_timer * 2.5) * 55.0

        glTranslatef(x, y + jump_offset + bounce, z)
        glRotatef(dance_yaw, 0, 1, 0)
        glRotatef(body_tilt, 0, 0, 1)

        # Head with rhythmic nod
        glPushMatrix()
        glTranslatef(0, 31, 0)
        glRotatef(-body_tilt * 1.4, 0, 0, 1)
        draw_shaded_cube(0, 0, 0, 7, 7, 7, STICKMAN_HEAD)
        draw_shaded_cube(-1.8, 0.5, 3.6, 1.4, 1.4, 0.5, (0.05, 0.05, 0.1))
        draw_shaded_cube(1.8, 0.5, 3.6, 1.4, 1.4, 0.5, (0.05, 0.05, 0.1))
        glPopMatrix()

        # Torso
        draw_shaded_cube(0, 19.5, 0, 5, 14, 3.5, STICKMAN_TORSO)

        # Left Arm (Alternating disco wave)
        left_arm_z = -110.0 + math.sin(dance_timer * 8.0) * 45.0
        left_arm_x = math.cos(dance_timer * 8.0) * 25.0
        glPushMatrix()
        glTranslatef(-4.2, 25, 0)
        glRotatef(left_arm_z, 0, 0, 1)
        glRotatef(left_arm_x, 1, 0, 0)
        draw_shaded_cube(0, -6, 0, 2.2, 12, 2.2, STICKMAN_LIMB)
        glPopMatrix()

        # Right Arm (Alternating disco wave)
        right_arm_z = 110.0 + math.sin(dance_timer * 8.0) * 45.0
        right_arm_x = -math.cos(dance_timer * 8.0) * 25.0
        glPushMatrix()
        glTranslatef(4.2, 25, 0)
        glRotatef(right_arm_z, 0, 0, 1)
        glRotatef(right_arm_x, 1, 0, 0)
        draw_shaded_cube(0, -6, 0, 2.2, 12, 2.2, STICKMAN_LIMB)
        glPopMatrix()

        # Left Leg (Side step & kick)
        left_leg_z = -abs(math.sin(dance_timer * 5.0)) * 28.0
        left_leg_x = math.sin(dance_timer * 5.0) * 26.0
        glPushMatrix()
        glTranslatef(-2.0, 12.5, 0)
        glRotatef(left_leg_z, 0, 0, 1)
        glRotatef(left_leg_x, 1, 0, 0)
        draw_shaded_cube(0, -6.5, 0, 2.4, 13, 2.4, STICKMAN_LEG)
        glPopMatrix()

        # Right Leg (Side step & kick)
        right_leg_z = abs(math.cos(dance_timer * 5.0)) * 28.0
        right_leg_x = -math.sin(dance_timer * 5.0) * 26.0
        glPushMatrix()
        glTranslatef(2.0, 12.5, 0)
        glRotatef(right_leg_z, 0, 0, 1)
        glRotatef(right_leg_x, 1, 0, 0)
        draw_shaded_cube(0, -6.5, 0, 2.4, 13, 2.4, STICKMAN_LEG)
        glPopMatrix()

    elif current_dance == "hakken":
        # Fast hardstyle Hakken shuffle: rapid heel-kicks, forward lean, chest-pumping arms
        beat = dance_timer * 16.0
        step_phase = math.sin(beat)
        bounce = abs(step_phase) * 3.8
        shuffle_twist = math.sin(beat) * 18.0
        side_shift = math.cos(beat) * 2.5

        glTranslatef(x + side_shift, y + jump_offset + bounce, z)
        glRotatef(shuffle_twist, 0, 1, 0)
        glRotatef(14.0, 1, 0, 0)

        # Head with fast kick nod
        glPushMatrix()
        glTranslatef(0, 31, 0)
        glRotatef(abs(step_phase) * 18.0, 1, 0, 0)
        draw_shaded_cube(0, 0, 0, 7, 7, 7, STICKMAN_HEAD)
        draw_shaded_cube(-1.8, 0.5, 3.6, 1.4, 1.4, 0.5, (0.05, 0.05, 0.1))
        draw_shaded_cube(1.8, 0.5, 3.6, 1.4, 1.4, 0.5, (0.05, 0.05, 0.1))
        glPopMatrix()

        # Torso
        draw_shaded_cube(0, 19.5, 0, 5, 14, 3.5, STICKMAN_TORSO)

        # Left Arm (Rapid chest-level hardstyle pump)
        left_pump = -68.0 - max(0.0, -step_phase) * 32.0
        glPushMatrix()
        glTranslatef(-4.2, 25, 0)
        glRotatef(left_pump, 1, 0, 0)
        glRotatef(22.0, 0, 0, 1)
        draw_shaded_cube(0, -6, 0, 2.2, 12, 2.2, STICKMAN_LIMB)
        glPopMatrix()

        # Right Arm (Alternating chest-level hardstyle pump)
        right_pump = -68.0 - max(0.0, step_phase) * 32.0
        glPushMatrix()
        glTranslatef(4.2, 25, 0)
        glRotatef(right_pump, 1, 0, 0)
        glRotatef(-22.0, 0, 0, 1)
        draw_shaded_cube(0, -6, 0, 2.2, 12, 2.2, STICKMAN_LIMB)
        glPopMatrix()

        # Left Leg (Rapid forward heel-kick & back-shuffle)
        left_leg_pitch = -max(0.0, step_phase) * 62.0 + max(0.0, -step_phase) * 20.0
        glPushMatrix()
        glTranslatef(-2.0, 12.5, 0)
        glRotatef(left_leg_pitch, 1, 0, 0)
        glRotatef(-6.0, 0, 0, 1)
        draw_shaded_cube(0, -6.5, 0, 2.4, 13, 2.4, STICKMAN_LEG)
        glPopMatrix()

        # Right Leg (Alternating rapid forward heel-kick & back-shuffle)
        right_leg_pitch = -max(0.0, -step_phase) * 62.0 + max(0.0, step_phase) * 20.0
        glPushMatrix()
        glTranslatef(2.0, 12.5, 0)
        glRotatef(right_leg_pitch, 1, 0, 0)
        glRotatef(6.0, 0, 0, 1)
        draw_shaded_cube(0, -6.5, 0, 2.4, 13, 2.4, STICKMAN_LEG)
        glPopMatrix()

    else:
        run_bob = abs(math.sin(walk_timer * 20)) * 2.5 if moving else 0.0
        glTranslatef(x, y + jump_offset + run_bob, z)
        glRotatef(angle_deg, 0, 1, 0)

        swing = math.sin(walk_timer * 20) * 42.0 if moving else 0.0

        # Head
        draw_shaded_cube(0, 31, 0, 7, 7, 7, STICKMAN_HEAD)
        # Eyes
        draw_shaded_cube(-1.8, 31.5, 3.6, 1.4, 1.4, 0.5, (0.05, 0.05, 0.1))
        draw_shaded_cube(1.8, 31.5, 3.6, 1.4, 1.4, 0.5, (0.05, 0.05, 0.1))

        # Torso
        draw_shaded_cube(0, 19.5, 0, 5, 14, 3.5, STICKMAN_TORSO)

        # Left Arm
        glPushMatrix()
        glTranslatef(-4.2, 25, 0)
        glRotatef(-swing, 1, 0, 0)
        draw_shaded_cube(0, -6, 0, 2.2, 12, 2.2, STICKMAN_LIMB)
        glPopMatrix()

        # Right Arm
        glPushMatrix()
        glTranslatef(4.2, 25, 0)
        glRotatef(swing, 1, 0, 0)
        draw_shaded_cube(0, -6, 0, 2.2, 12, 2.2, STICKMAN_LIMB)
        glPopMatrix()

        # Left Leg
        glPushMatrix()
        glTranslatef(-2.0, 12.5, 0)
        glRotatef(swing, 1, 0, 0)
        draw_shaded_cube(0, -6.5, 0, 2.4, 13, 2.4, STICKMAN_LEG)
        glPopMatrix()

        # Right Leg
        glPushMatrix()
        glTranslatef(2.0, 12.5, 0)
        glRotatef(-swing, 1, 0, 0)
        draw_shaded_cube(0, -6.5, 0, 2.4, 13, 2.4, STICKMAN_LEG)
        glPopMatrix()

    glPopMatrix()

def draw_top_down_player_beacon(x, z):
    """Draws a pulsing high-visibility beacon ring around the player in Top-Down Map View."""
    pulse = 20.0 + math.sin(time.time() * 8.0) * 5.0
    glLineWidth(3.0)
    glColor3f(0.15, 0.95, 1.0)
    glBegin(GL_LINE_LOOP)
    for i in range(24):
        theta = (2.0 * math.pi * i) / 24.0
        glVertex3f(x + math.cos(theta) * pulse, 2.0, z + math.sin(theta) * pulse)
    glEnd()
    glLineWidth(1.0)

def render_scene():
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    if top_down_view:
        # Full Top-Down Map Camera (Up vector = -Z so North is Up on screen)
        gluLookAt(
            0.0, 1520.0, 0.0,
            0.0, 0.0, 0.0,
            0.0, 0.0, -1.0
        )
    else:
        # 3D Third-Person Follow Camera
        gluLookAt(
            position[0], position[1] + 155, position[2] + 195,
            position[0], position[1] + 10, position[2] - 25,
            0, 1, 0
        )

    # 1. Space Starfield
    glPointSize(2.5)
    glBegin(GL_POINTS)
    for sx, sy, sz, sb in stars:
        glColor3f(sb, sb, min(1.0, sb * 1.1))
        glVertex3f(sx, sy, sz)
    glEnd()

    # 2. Space Platform Floor
    draw_shaded_cube(0, -1.0, 0, MAZE_WIDTH + 12, 2.0, MAZE_HEIGHT + 12, SPACE_FLOOR)

    # Subtle Grid Lines on Floor
    glColor3f(0.12, 0.15, 0.28)
    glBegin(GL_LINES)
    for gx in range(COLS + 1):
        wx = gx * CELL - MAZE_WIDTH / 2
        glVertex3f(wx, 0.1, -MAZE_HEIGHT / 2)
        glVertex3f(wx, 0.1, MAZE_HEIGHT / 2)
    for gz in range(ROWS + 1):
        wz = gz * CELL - MAZE_HEIGHT / 2
        glVertex3f(-MAZE_WIDTH / 2, 0.1, wz)
        glVertex3f(MAZE_WIDTH / 2, 0.1, wz)
    glEnd()

    # 3. Water Hazards
    for pos in water_holes:
        draw_shaded_cube(pos[0], 0.4, pos[2], WATER_HOLE_RADIUS * 2.0, 0.8, WATER_HOLE_RADIUS * 2.0, WATER_RIM)
        draw_shaded_cube(pos[0], 0.6, pos[2], WATER_HOLE_RADIUS * 1.6, 0.8, WATER_HOLE_RADIUS * 1.6, WATER_BLUE)

    # 4. 3D Maze Walls
    half_t = WALL_THICKNESS / 2
    wall_y = WALL_HEIGHT / 2
    for y in range(ROWS):
        for x in range(COLS):
            px = x * CELL - MAZE_WIDTH / 2
            pz = y * CELL - MAZE_HEIGHT / 2
            cell = maze[y][x]["walls"]
            if cell["N"]:
                draw_shaded_cube(px + CELL / 2, wall_y, pz - half_t, CELL + WALL_THICKNESS, WALL_HEIGHT, WALL_THICKNESS, WALL_COLOR)
            if cell["W"]:
                draw_shaded_cube(px - half_t, wall_y, pz + CELL / 2, WALL_THICKNESS, WALL_HEIGHT, CELL + WALL_THICKNESS, WALL_COLOR)
            if cell["E"] and x == COLS - 1:
                draw_shaded_cube(px + CELL + half_t, wall_y, pz + CELL / 2, WALL_THICKNESS, WALL_HEIGHT, CELL + WALL_THICKNESS, WALL_COLOR)
            if cell["S"] and y == ROWS - 1:
                draw_shaded_cube(px + CELL / 2, wall_y, pz + CELL + half_t, CELL + WALL_THICKNESS, WALL_HEIGHT, WALL_THICKNESS, WALL_COLOR)

    # 5. Collectible Apples (Bobbing & Spinning)
    bob = math.sin(time.time() * 4) * 3.0
    spin = (time.time() * 90) % 360
    apple_size = 20 if top_down_view else 13
    for m in medals:
        if not m["collected"]:
            col = (0.92, 0.18, 0.22) if m["type"] == "silver" else (1.0, 0.82, 0.12)
            glPushMatrix()
            glTranslatef(m["pos"][0], 11.0 + bob, m["pos"][2])
            glRotatef(spin, 0, 1, 0)
            draw_shaded_cube(0, 0, 0, apple_size, apple_size, apple_size, col)
            draw_shaded_cube(0, apple_size * 0.6, 0, 3, 5, 3, (0.35, 0.22, 0.10))
            glPopMatrix()

    # 6. Flying Drone / Bird Enemies
    wing_flap = math.sin(time.time() * 14) * 25.0
    for e in enemies:
        glPushMatrix()
        glTranslatef(e["pos"][0], e["pos"][1], e["pos"][2])
        draw_shaded_cube(0, 0, 0, 14, 8, 16, (0.85, 0.20, 0.25))
        # Left Wing
        glPushMatrix()
        glTranslatef(-8, 1, 0)
        glRotatef(wing_flap, 0, 0, 1)
        draw_shaded_cube(-6, 0, 0, 12, 2, 10, (0.95, 0.45, 0.20))
        glPopMatrix()
        # Right Wing
        glPushMatrix()
        glTranslatef(8, 1, 0)
        glRotatef(-wing_flap, 0, 0, 1)
        draw_shaded_cube(6, 0, 0, 12, 2, 10, (0.95, 0.45, 0.20))
        glPopMatrix()
        glPopMatrix()

    # 7. Start & Finish Flags
    sp = cell_center_3d(START_CELL)
    fp = cell_center_3d(FINISH_CELL)
    draw_shaded_cube(sp[0], 20, sp[2], 4, 40, 4, WALL_DARK)
    draw_shaded_cube(sp[0] + 11, 32, sp[2], 22, 14, 6, START_GREEN)

    finish_flag_col = START_GREEN if collected_medals == TOTAL_MEDALS else FINISH_WHITE
    draw_shaded_cube(fp[0], 20, fp[2], 4, 40, 4, WALL_DARK)
    draw_shaded_cube(fp[0] + 11, 32, fp[2], 22, 14, 6, finish_flag_col)

    # 8. Animated Stickman Player (+ Beacon in Top-Down Mode)
    jump_offset = math.sin((jump_timer / JUMP_DURATION) * math.pi) * JUMP_HEIGHT if jump_timer > 0 else 0.0
    draw_stickman(position[0], position[1], position[2], walk_timer > 0, jump_offset, facing_angle, dance_mode)
    if top_down_view:
        draw_top_down_player_beacon(position[0], position[2])

    # 9. 3D Particles
    for p in particles:
        draw_shaded_cube(p["pos"][0], p["pos"][1], p["pos"][2], 4, 4, 4, p["color"])

# =========================================================
# 2D HUD OVERLAY
# =========================================================
def render_hud_strip(surface, tex_id, x, y, w, h):
    data = pygame.image.tostring(surface, "RGBA", False)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, data)

    glColor4f(1.0, 1.0, 1.0, 1.0)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + w, y)
    glTexCoord2f(1, 1); glVertex2f(x + w, y + h)
    glTexCoord2f(0, 1); glVertex2f(x, y + h)
    glEnd()

def draw_hud_button(surface, rect, label, active, active_bg, active_border):
    bg = active_bg if active else (35, 45, 75, 240)
    border = active_border if active else (100, 145, 220, 255)
    pygame.draw.rect(surface, bg, rect, border_radius=6)
    pygame.draw.rect(surface, border, rect, 2, border_radius=6)
    label_surf = prompt_font.render(label, True, (255, 255, 255))
    surface.blit(
        label_surf,
        (
            rect.centerx - label_surf.get_width() // 2,
            rect.centery - label_surf.get_height() // 2
        )
    )

def draw_ui():
    global top_hud_tex, bottom_hud_tex
    if top_hud_tex is None:
        top_hud_tex = glGenTextures(1)
        bottom_hud_tex = glGenTextures(1)

    top_surf = pygame.Surface((WIDTH, 92), pygame.SRCALPHA)
    pygame.draw.rect(top_surf, (12, 14, 26, 225), (0, 0, WIDTH, 58))
    pygame.draw.line(top_surf, (65, 115, 210, 255), (0, 58), (WIDTH, 58), 2)

    top_surf.blit(font.render(f"LEVEL: {level}", True, (255, 255, 255)), (15, 16))
    top_surf.blit(font.render(f"SCORE: {score}", True, (255, 195, 30)), (125, 16))
    top_surf.blit(font.render(f"APPLES: {collected_medals}/{TOTAL_MEDALS}", True, (255, 130, 130)), (260, 16))

    elapsed = int(time.time() - start_time)
    top_surf.blit(font.render(f"TIME: {elapsed // 60:02}:{elapsed % 60:02}", True, (255, 255, 255)), (420, 16))

    # Interactive Button Prompts: [Q] DANCE, [1] HAKKEN, [T] MUTE, and [E] MAP VIEW
    draw_hud_button(
        top_surf,
        DANCE_BTN_RECT,
        "[Q] DANCE: ON" if dance_mode == "disco" else "[Q] DANCE: OFF",
        dance_mode == "disco",
        (170, 50, 145, 245),
        (255, 130, 225, 255)
    )
    draw_hud_button(
        top_surf,
        HAKKEN_BTN_RECT,
        "[1] HAKKEN: ON" if dance_mode == "hakken" else "[1] HAKKEN: OFF",
        dance_mode == "hakken",
        (210, 75, 25, 245),
        (255, 190, 90, 255)
    )
    draw_hud_button(
        top_surf,
        MUTE_BTN_RECT,
        "[T] MUTE: ON" if is_muted else "[T] MUTE: OFF",
        is_muted,
        (195, 45, 55, 245),
        (255, 140, 145, 255)
    )
    draw_hud_button(
        top_surf,
        MAP_BTN_RECT,
        "[E] MAP: ON" if top_down_view else "[E] MAP: OFF",
        top_down_view,
        (30, 135, 175, 245),
        (110, 235, 255, 255)
    )

    msg = "Collect all 4 apples to unlock the exit flag!" if collected_medals < TOTAL_MEDALS else "EXIT UNLOCKED! Reach the green flag!"
    msg_surface = small_font.render(msg, True, (255, 195, 30) if collected_medals < TOTAL_MEDALS else (100, 255, 130))
    top_surf.blit(msg_surface, (WIDTH // 2 - msg_surface.get_width() // 2, 65))

    bot_surf = pygame.Surface((WIDTH, 40), pygame.SRCALPHA)
    instr = small_font.render(
        "WASD / ARROWS: MOVE   SPACE: JUMP   Q: DANCE   1: HAKKEN   T: MUTE   E: MAP   R: RESTART   CLICK: FIREWORKS",
        True,
        (220, 225, 240)
    )
    bot_surf.blit(instr, (WIDTH // 2 - instr.get_width() // 2, 8))

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, WIDTH, HEIGHT, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glDisable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glEnable(GL_TEXTURE_2D)

    render_hud_strip(top_surf, top_hud_tex, 0, 0, WIDTH, 92)
    render_hud_strip(bot_surf, bottom_hud_tex, 0, HEIGHT - 40, WIDTH, 40)

    glDisable(GL_TEXTURE_2D)
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)

    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glPopMatrix()

# =========================================================
# MAIN GAME LOOP
# =========================================================
generate_level()

running = True
while running:
    dt = min(clock.tick(FPS) / 1000, 0.05)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if DANCE_BTN_RECT.collidepoint(event.pos):
                toggle_dance("disco")
            elif HAKKEN_BTN_RECT.collidepoint(event.pos):
                toggle_dance("hakken")
            elif MUTE_BTN_RECT.collidepoint(event.pos):
                toggle_mute()
            elif MAP_BTN_RECT.collidepoint(event.pos):
                top_down_view = not top_down_view
            else:
                create_firework(event.pos)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                toggle_dance("disco")
            elif event.key in (pygame.K_1, pygame.K_KP1):
                toggle_dance("hakken")
            elif event.key == pygame.K_t:
                toggle_mute()
            elif event.key == pygame.K_e:
                top_down_view = not top_down_view
            elif event.key == pygame.K_SPACE and jump_timer <= 0 and jump_cooldown <= 0:
                jump_timer = JUMP_DURATION
                jump_cooldown = JUMP_COOLDOWN
            elif event.key == pygame.K_r:
                score, level = 0, 1
                top_down_view = False
                generate_level()

    if jump_timer > 0:
        jump_timer = max(0.0, jump_timer - dt)
    if jump_cooldown > 0:
        jump_cooldown = max(0.0, jump_cooldown - dt)

    # 1-to-1 Screen-Aligned Controls
    keys = pygame.key.get_pressed()
    direction = np.array([0.0, 0.0, 0.0])
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        direction[2] -= 1.0
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        direction[2] += 1.0
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        direction[0] -= 1.0
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        direction[0] += 1.0

    if np.linalg.norm(direction) > 0:
        stop_dance()
        direction /= np.linalg.norm(direction)
        facing_angle = math.degrees(math.atan2(direction[0], direction[2]))
        move_player(direction, dt)
        walk_timer += dt
        spark_timer += dt
        while spark_timer >= 0.03:
            create_spark(position)
            spark_timer -= 0.03
    else:
        walk_timer = 0.0

    if dance_mode is not None:
        dance_timer += dt
        spark_timer += dt
        interval = 0.035 if dance_mode == "hakken" else 0.06
        palette = HAKKEN_COLORS if dance_mode == "hakken" else FIREWORK_COLORS
        while spark_timer >= interval:
            create_spark(position, random.choice(palette))
            spark_timer -= interval

    check_water_collision()
    update_enemies(dt)
    check_enemy_collision()
    update_medals()
    check_finish()
    update_particles(dt)

    render_scene()
    draw_ui()
    pygame.display.flip()

if mixer_ready:
    pygame.mixer.music.stop()
pygame.quit()