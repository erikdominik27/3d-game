import pygame
import sys
import numpy as np
import random
from collections import deque

def run_realtime_balls():
    print("==================================================")
    print("STARTING COMPUTER GRAPHICS LAB 8: Jump Mechanic Added")
    print("==================================================")

    pygame.init()
    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Lab 8: Snake Maze - Jump, Enemy Stalker, Levels, & Auto-Retry")
    clock = pygame.time.Clock()

    # Fonts for UI and Game Over message
    try:
        font = pygame.font.SysFont("Arial", 18, bold=True)
        game_over_font = pygame.font.SysFont("Arial", 48, bold=True)
    except:
        font = pygame.font.Font(None, 24)
        game_over_font = pygame.font.Font(None, 50)

    MAX_PARTICLES = 250

    def reset_game():
        """Resets game state for an automatic retry."""
        nonlocal snake, enemy_snake, sparks, score, food_dots, golden_balls, game_over, wall_hit_flash_timer, last_jump_time, is_jumping
        snake = {
            "pos": np.array([400.0, 300.0], dtype=np.float32),
            "radius": 16,
            "body": deque(maxlen=30),
            "color": (46, 139, 87) # Sea Green Player
        }
        
        # Dark red enemy snake starting at a corner
        enemy_snake = {
            "pos": np.array([100.0, 100.0], dtype=np.float32),
            "radius": 15,
            "body": deque(maxlen=25),
            "color": (139, 0, 0),    # Dark Red
            "speed": 2.2             
        }

        sparks.clear()
        score = 0
        wall_hit_flash_timer = 0
        game_over = False
        last_jump_time = -5000  # Allow immediate jump on start
        is_jumping = False

        food_dots.clear()
        golden_balls.clear()
        for _ in range(5):
            food_dots.append(spawn_food())
        for _ in range(2):
            golden_balls.append(spawn_golden_ball())

    def spawn_food():
        return {
            "pos": np.array([random.uniform(60, WIDTH - 60), random.uniform(80, HEIGHT - 80)], dtype=np.float32),
            "radius": 7
        }

    def spawn_golden_ball():
        angle = random.uniform(0, 2 * np.pi)
        speed = random.uniform(1.2, 2.2)
        return {
            "pos": np.array([random.uniform(100, WIDTH - 100), random.uniform(100, HEIGHT - 100)], dtype=np.float32),
            "vel": np.array([np.cos(angle) * speed, np.sin(angle) * speed], dtype=np.float32),
            "radius": 10
        }

    # Complex Maze with Vertical and Horizontal Lines
    base_maze_obstacles = [
        {"rect": pygame.Rect(80, 120, 220, 16), "speed": 0.4, "axis": "y"},
        {"rect": pygame.Rect(450, 200, 260, 16), "speed": -0.35, "axis": "y"},
        {"rect": pygame.Rect(180, 350, 320, 16), "speed": 0.5, "axis": "y"},
        {"rect": pygame.Rect(350, 480, 280, 16), "speed": -0.45, "axis": "y"},
        {"rect": pygame.Rect(150, 80, 16, 180), "speed": 0.35, "axis": "x"},
        {"rect": pygame.Rect(600, 150, 16, 200), "speed": -0.4, "axis": "x"},
        {"rect": pygame.Rect(300, 320, 16, 180), "speed": 0.45, "axis": "x"},
        {"rect": pygame.Rect(500, 400, 16, 150), "speed": -0.5, "axis": "x"},
    ]

    snake = {}
    enemy_snake = {}
    sparks = []
    score = 0
    food_dots = []
    golden_balls = []
    game_over = False
    wall_hit_flash_timer = 0
    flash_frame_counter = 0

    # Jump mechanics state variables
    is_jumping = False
    jump_start_time = 0
    jump_duration = 600      # Jump lasts 600 milliseconds
    jump_cooldown = 5000     # 5 seconds cooldown
    last_jump_time = -5000

    base_speed = 6.0         
    sprint_speed_boost = 7.5 

    reset_game()

    running = True
    while running:
        current_time = pygame.time.get_ticks()

        # Determine current level based on score
        if score < 180:
            current_level = 1
            maze_speed_multiplier = 1.0
        elif score < 360:
            current_level = 2
            maze_speed_multiplier = 1.6
        else:
            current_level = 3
            maze_speed_multiplier = 2.4

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # --- MOUSE CLICK EXPLOSIVE SPARK MECHANIC ---
            elif event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                if event.button == 1:  # Left click
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    click_pos = np.array([mouse_x, mouse_y], dtype=np.float32)
                    
                    for _ in range(35):
                        angle = random.uniform(0, 2 * np.pi)
                        spark_speed = random.uniform(2.0, 8.0)
                        sparks.append({
                            "pos": click_pos.copy(),
                            "vel": np.array([np.cos(angle) * spark_speed, np.sin(angle) * spark_speed], dtype=np.float32),
                            "life": random.randint(15, 35),
                            "max_life": 35,
                            "size": random.randint(3, 7)
                        })

        keys = pygame.key.get_pressed()

        # Automatic Retry Handling
        if game_over:
            if keys[pygame.K_r]:
                reset_game()
            if keys[pygame.K_ESCAPE]:
                running = False
            clock.tick(60)
            continue

        if not game_over:
            # --- JUMP MECHANIC TRIGGER (SPACEBAR) ---
            if keys[pygame.K_SPACE] and not is_jumping:
                if current_time - last_jump_time >= jump_cooldown:
                    is_jumping = True
                    jump_start_time = current_time
                    last_jump_time = current_time
                    # Spawn jump burst sparks
                    for _ in range(20):
                        angle = random.uniform(0, 2 * np.pi)
                        sparks.append({
                            "pos": snake["pos"].copy(),
                            "vel": np.array([np.cos(angle) * 4.0, np.sin(angle) * 4.0], dtype=np.float32),
                            "life": 25,
                            "max_life": 25,
                            "size": 5
                        })

            # Check if jump duration has expired
            if is_jumping:
                if current_time - jump_start_time > jump_duration:
                    is_jumping = False

            # Animate maze obstacles
            for obs in base_maze_obstacles:
                if obs["axis"] == "y":
                    obs["rect"].y += int(obs["speed"] * maze_speed_multiplier * 2.0)
                    if obs["rect"].y > HEIGHT - 50:
                        obs["rect"].y = 50
                    elif obs["rect"].y < 40:
                        obs["rect"].y = HEIGHT - 70
                else:
                    obs["rect"].x += int(obs["speed"] * maze_speed_multiplier * 2.0)
                    if obs["rect"].x > WIDTH - 50:
                        obs["rect"].x = 50
                    elif obs["rect"].x < 40:
                        obs["rect"].x = WIDTH - 70

            # Update Randomly Moving Golden Balls
            for gb in golden_balls:
                gb["pos"] += gb["vel"] * (0.8 + 0.2 * current_level)
                if gb["pos"][0] < 40 or gb["pos"][0] > WIDTH - 40:
                    gb["vel"][0] *= -1
                if gb["pos"][1] < 40 or gb["pos"][1] > HEIGHT - 40:
                    gb["vel"][1] *= -1

            # --- STALKING ENEMY SNAKE AI MOVEMENT ---
            enemy_snake["body"].append(enemy_snake["pos"].copy())
            direction_to_player = snake["pos"] - enemy_snake["pos"]
            dist_to_player = np.linalg.norm(direction_to_player)
            
            if dist_to_player > 1.0:
                direction_vector = direction_to_player / dist_to_player
                current_enemy_speed = enemy_snake["speed"] + (current_level - 1) * 0.4
                enemy_snake["pos"] += direction_vector * current_enemy_speed

            # Check if dark red enemy snake touches player -> YOU DIED (Jump does not protect against enemy bite)
            if dist_to_player < snake["radius"] + enemy_snake["radius"]:
                game_over = True
                wall_hit_flash_timer = 30

            # Continuous key checking for player movement & sprint
            is_sprinting = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
            current_speed = base_speed + sprint_speed_boost if is_sprinting else base_speed

            dx, dy = 0.0, 0.0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= current_speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += current_speed
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy -= current_speed
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy += current_speed

            movement = np.array([dx, dy], dtype=np.float32)
            is_moving = np.any(movement != 0)

            if is_moving:
                snake["body"].append(snake["pos"].copy())
                flash_frame_counter += 1
                
                spawn_count = 5 if is_sprinting else 2
                for _ in range(spawn_count):
                    angle = random.uniform(0, 2 * np.pi)
                    spark_speed = random.uniform(2.0, 7.0 if is_sprinting else 4.0)
                    sparks.append({
                        "pos": snake["pos"].copy() + np.array([random.uniform(-5, 5), random.uniform(-5, 5)], dtype=np.float32),
                        "vel": np.array([np.cos(angle) * spark_speed, np.sin(angle) * spark_speed], dtype=np.float32),
                        "life": random.randint(10, 25),
                        "max_life": 25,
                        "size": random.randint(2, 5)
                    })

            # Update and age existing sparks
            updated_sparks = []
            for spark in sparks:
                spark["pos"] += spark["vel"]
                spark["life"] -= 1
                if spark["life"] > 0:
                    updated_sparks.append(spark)
            sparks = updated_sparks

            # Maximum Particle Buffer Capacity (Max 250)
            if len(sparks) > MAX_PARTICLES:
                sparks = sparks[-MAX_PARTICLES:]

            # Calculate next position before clamping
            next_pos = snake["pos"] + movement

            # Wall/Boundary constraints (Top-left corner 20, 20)
            min_x = 20 + snake["radius"]
            min_y = 20 + snake["radius"]
            max_x = WIDTH - 20 - snake["radius"]
            max_y = HEIGHT - 20 - snake["radius"]

            # Check if player hits the bottom wall boundary -> YOU DIED
            if next_pos[1] >= max_y:
                game_over = True
                wall_hit_flash_timer = 30

            # Check collision with maze obstacles (BYPASSED IF JUMPING!)
            snake_rect = pygame.Rect(int(next_pos[0] - snake["radius"]), int(next_pos[1] - snake["radius"]), snake["radius"] * 2, snake["radius"] * 2)
            if not is_jumping:
                for obs in base_maze_obstacles:
                    if snake_rect.colliderect(obs["rect"]):
                        game_over = True
                        wall_hit_flash_timer = 30

            # Check collision with standard food dots
            new_food_dots = []
            for food in food_dots:
                food_dist = np.linalg.norm(next_pos - food["pos"])
                if food_dist < snake["radius"] + food["radius"]:
                    score += 10
                    for _ in range(15):
                        angle = random.uniform(0, 2 * np.pi)
                        sparks.append({
                            "pos": food["pos"].copy(),
                            "vel": np.array([np.cos(angle) * 3.5, np.sin(angle) * 3.5], dtype=np.float32),
                            "life": 20,
                            "max_life": 20,
                            "size": 4
                        })
                    new_food_dots.append(spawn_food())
                else:
                    new_food_dots.append(food)
            food_dots = new_food_dots

            # Check collision with moving Golden Balls (+50 points!)
            new_golden_balls = []
            for gb in golden_balls:
                gb_dist = np.linalg.norm(next_pos - gb["pos"])
                if gb_dist < snake["radius"] + gb["radius"]:
                    score += 50
                    for _ in range(30):
                        angle = random.uniform(0, 2 * np.pi)
                        sparks.append({
                            "pos": gb["pos"].copy(),
                            "vel": np.array([np.cos(angle) * 5.0, np.sin(angle) * 5.0], dtype=np.float32),
                            "life": 30,
                            "max_life": 30,
                            "size": 6
                        })
                    new_golden_balls.append(spawn_golden_ball())
                else:
                    new_golden_balls.append(gb)
            golden_balls = new_golden_balls

            if is_moving and not game_over:
                if (next_pos[0] < min_x or next_pos[0] > max_x or 
                    next_pos[1] < min_y):
                    wall_hit_flash_timer = 12

            # Update position
            if not game_over:
                snake["pos"][0] = np.clip(next_pos[0], min_x, max_x)
                snake["pos"][1] = np.clip(next_pos[1], min_y, max_y)

        if wall_hit_flash_timer > 0:
            wall_hit_flash_timer -= 1

        # --- DRAWING ---
        if game_over or wall_hit_flash_timer > 0:
            bg_color = (90, 20, 20)  
        else:
            bg_color = (25, 25, 30)
            
        screen.fill(bg_color)

        # Draw boundary walls
        wall_border_color = (255, 50, 50) if game_over else ((255, 100, 100) if wall_hit_flash_timer > 0 else (120, 120, 150))
        wall_rect = pygame.Rect(20, 20, WIDTH - 40, HEIGHT - 40)
        pygame.draw.rect(screen, wall_border_color, wall_rect, 3 if wall_hit_flash_timer > 0 or game_over else 2)

        # Draw Maze Obstacles
        for obs in base_maze_obstacles:
            pygame.draw.rect(screen, (220, 140, 40), obs["rect"], border_radius=4)
            pygame.draw.rect(screen, (255, 200, 80), obs["rect"].inflate(-4, -4), border_radius=2)

        # Draw Standard Food Dots
        for food in food_dots:
            pygame.draw.circle(screen, (255, 215, 0), (int(food["pos"][0]), int(food["pos"][1])), food["radius"] + 2)
            pygame.draw.circle(screen, (255, 255, 255), (int(food["pos"][0]), int(food["pos"][1])), food["radius"])

        # Draw Moving Golden Balls (+50 Points)
        for gb in golden_balls:
            pygame.draw.circle(screen, (255, 140, 0), (int(gb["pos"][0]), int(gb["pos"][1])), gb["radius"] + 3)
            pygame.draw.circle(screen, (255, 223, 0), (int(gb["pos"][0]), int(gb["pos"][1])), gb["radius"])
            pygame.draw.circle(screen, (255, 255, 255), (int(gb["pos"][0] - 3), int(gb["pos"][1] - 3)), 3)

        # Draw spark particles
        for spark in sparks:
            fade_ratio = spark["life"] / spark["max_life"]
            spark_color = (255, int(220 * fade_ratio), int(120 * fade_ratio))
            current_size = max(1, int(spark["size"] * fade_ratio))
            pygame.draw.circle(screen, spark_color, (int(spark["pos"][0]), int(spark["pos"][1])), current_size)

        # --- DRAW ENEMY STALKER SNAKE (Dark Red) ---
        enemy_body_list = list(enemy_snake["body"])
        for i, segment in enumerate(enemy_body_list):
            seg_ratio = (i + 1) / len(enemy_body_list) if len(enemy_body_list) > 0 else 1.0
            seg_radius = max(4, int(enemy_snake["radius"] * seg_ratio * 0.85))
            pygame.draw.circle(screen, (100, 0, 0), (int(segment[0]), int(segment[1])), seg_radius)
        
        # Enemy Head
        pygame.draw.circle(screen, enemy_snake["color"], (int(enemy_snake["pos"][0]), int(enemy_snake["pos"][1])), enemy_snake["radius"])
        pygame.draw.circle(screen, (255, 0, 0), (int(enemy_snake["pos"][0] - 5), int(enemy_snake["pos"][1] - 4)), 3)
        pygame.draw.circle(screen, (255, 0, 0), (int(enemy_snake["pos"][0] + 5), int(enemy_snake["pos"][1] - 4)), 3)

        # Draw Player Snake Body Segments
        body_list = list(snake["body"])
        for i, segment in enumerate(body_list):
            seg_ratio = (i + 1) / len(body_list) if len(body_list) > 0 else 1.0
            seg_radius = max(5, int(snake["radius"] * seg_ratio * 0.9))
            seg_color = (34, 139 - int(i * 2), 34)
            pygame.draw.circle(screen, seg_color, (int(segment[0]), int(segment[1])), seg_radius)

        # If jumping, draw an elevation shadow underneath and an aura
        if is_jumping:
            shadow_pos = (int(snake["pos"][0]), int(snake["pos"][1] + 10))
            pygame.draw.circle(screen, (10, 10, 10), shadow_pos, snake["radius"] - 2) # Shadow on ground
            # Floating elevation aura
            pygame.draw.circle(screen, (255, 255, 255), (int(snake["pos"][0]), int(snake["pos"][1])), snake["radius"] + 6, 2)
        elif is_moving and not game_over:
            pulse_max = 10 if is_sprinting else 6
            pulse_radius = snake["radius"] + int(pulse_max * abs(np.sin(flash_frame_counter * 0.3)))
            pulse_color = (255, 255, 255) if is_sprinting else (152, 251, 152)
            pygame.draw.circle(screen, pulse_color, (int(snake["pos"][0]), int(snake["pos"][1])), pulse_radius, 2)

        # Draw Player Snake Head (offset slightly upwards if jumping)
        draw_y_offset = -8 if is_jumping else 0
        head_draw_pos = (int(snake["pos"][0]), int(snake["pos"][1] + draw_y_offset))
        
        pygame.draw.circle(screen, snake["color"], head_draw_pos, snake["radius"])
        pygame.draw.circle(screen, (255, 255, 0), (head_draw_pos[0] - 6, head_draw_pos[1] - 5), 4)
        pygame.draw.circle(screen, (255, 255, 0), (head_draw_pos[0] + 6, head_draw_pos[1] - 5), 4)
        pygame.draw.circle(screen, (0, 0, 0), (head_draw_pos[0] - 6, head_draw_pos[1] - 5), 2)
        pygame.draw.circle(screen, (0, 0, 0), (head_draw_pos[0] + 6, head_draw_pos[1] - 5), 2)
        
        if (flash_frame_counter // 10) % 2 == 0 and not is_jumping:
            tongue_tip = (head_draw_pos[0], head_draw_pos[1] - snake["radius"] - 6)
            pygame.draw.line(screen, (255, 0, 0), (head_draw_pos[0], head_draw_pos[1] - snake["radius"]), tongue_tip, 2)

        # --- UI DISPLAY (Score, Level, Jump Cooldown, & Particles) ---
        time_since_jump = current_time - last_jump_time
        jump_cooldown_remaining = max(0.0, (jump_cooldown - time_since_jump) / 1000.0)
        jump_status = "READY (SPACE)" if jump_cooldown_remaining == 0 else f"Jump CD: {jump_cooldown_remaining:.1f}s"

        score_surface = font.render(f"Score: {score}  |  Level: {current_level}  |  {jump_status}", True, (255, 215, 0))
        screen.blit(score_surface, (30, 25))

        counter_text = f"Particles: {len(sparks)} / {MAX_PARTICLES}"
        text_surface = font.render(counter_text, True, (200, 200, 200))
        screen.blit(text_surface, (WIDTH - 210, 25))

        # --- GAME OVER & AUTO-RETRY POPUP ---
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))

            go_surface = game_over_font.render("YOU DIED", True, (255, 50, 50))
            go_rect = go_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40))
            screen.blit(go_surface, go_rect)

            final_score_surface = font.render(f"Final Score: {score}  |  Reached Level {current_level}", True, (255, 255, 255))
            fs_rect = final_score_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 5))
            screen.blit(final_score_surface, fs_rect)

            retry_surface = font.render("Press 'R' to Retry or 'ESC' to Quit", True, (100, 255, 100))
            retry_rect = retry_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
            screen.blit(retry_surface, retry_rect)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    run_realtime_balls()