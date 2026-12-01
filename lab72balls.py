import pygame
import numpy as np
import sys
from collections import deque

def run_kinematics_lab():
    print("==================================================")
    print("STARTING COMPUTER GRAPHICS LAB 7: 2D KINEMATICS (COUNTER)")
    print("==================================================")
    
    pygame.init()
    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Lab 7: 2D Vector Math and Kinematics - Wall Hit Counter")
    clock = pygame.time.Clock()

    # Define our two balls
    balls = [
        {
            "pos": np.array([200.0, 100.0], dtype=np.float32),
            "vel": np.array([4.0, 2.0], dtype=np.float32),
            "radius": 20,
            "trail": deque(maxlen=100),
            "color": (50, 180, 255)  # Blue ball
        },
        {
            "pos": np.array([600.0, 100.0], dtype=np.float32),
            "vel": np.array([-4.0, 3.0], dtype=np.float32),
            "radius": 20,
            "trail": deque(maxlen=100),
            "color": (255, 180, 50)  # Orange ball
        }
    ]

    # Task 2: Interactive Gravity Controller State
    gravity_on = True
    base_gravity_y = 0.35
    gravity = np.array([0.0, base_gravity_y], dtype=np.float32)

    # Task 4: Stationary Circular Obstacle Setup
    obs_pos = np.array([400.0, 330.0], dtype=np.float32)
    obs_radius = 55.0

    # Background Flash Effect & Counter State
    flash_counter = 0
    flash_color = [25, 30, 40]
    wall_hit_count = 0

    font = pygame.font.SysFont("Arial", 16)
    is_running = True

    while is_running:
        # Phase 1: Event Polling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                is_running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    is_running = False
                elif event.key == pygame.K_SPACE:
                    for ball in balls:
                        ball["vel"][1] = -12.0
                        ball["vel"][0] = np.random.uniform(-7.0, 7.0)
                elif event.key == pygame.K_g:
                    gravity_on = not gravity_on
                elif event.key == pygame.K_UP:
                    base_gravity_y = min(1.0, base_gravity_y + 0.05)
                elif event.key == pygame.K_DOWN:
                    base_gravity_y = max(0.0, base_gravity_y - 0.05)
                elif event.key == pygame.K_t:
                    for ball in balls:
                        ball["trail"].clear()
                    wall_hit_count = 0  # Optional: reset counter when clearing trails

        # Task 1: Continuous Key Checking for A/D Horizontal Movement (Applies to Ball 1)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a]:
            balls[0]["vel"][0] -= 1.0
        if keys[pygame.K_d]:
            balls[0]["vel"][0] += 1.0

        balls[0]["vel"][0] = np.clip(balls[0]["vel"][0], -8.0, 8.0)
        gravity[1] = base_gravity_y if gravity_on else 0.0

        # Phase 2: Physics Engine and State Update
        for ball in balls:
            pos = ball["pos"]
            vel = ball["vel"]
            radius = ball["radius"]

            vel += gravity
            pos += vel

            ball["trail"].append((int(pos[0]), int(pos[1])))

            # Reflective Wall Collision Processing & Background Flash Trigger
            wall_hit = False

            if pos[0] - radius <= 0:
                pos[0] = radius
                vel[0] *= -0.85
                wall_hit = True
            elif pos[0] + radius >= WIDTH:
                pos[0] = WIDTH - radius
                vel[0] *= -0.85
                wall_hit = True

            if pos[1] - radius <= 0:
                pos[1] = radius
                vel[1] *= -0.85
                wall_hit = True
            elif pos[1] + radius >= HEIGHT:
                pos[1] = HEIGHT - radius
                vel[1] *= -0.80
                vel[0] *= 0.98
                wall_hit = True

            # If any ball hits a wall, trigger flash and increment counter
            if wall_hit:
                wall_hit_count += 1
                flash_counter = 12  # Number of frames the flash lasts
                flash_color = [
                    np.random.randint(40, 120),
                    np.random.randint(40, 100),
                    np.random.randint(80, 160)
                ]

            # Task 4: Stationary Circular Obstacle Collision Detection
            to_ball = pos - obs_pos
            distance = np.linalg.norm(to_ball)
            min_dist = radius + obs_radius

            if distance < min_dist:
                normal = to_ball / distance
                pos[:] = obs_pos + normal * min_dist
                dot_prod = np.dot(vel, normal)
                vel[:] = vel - 1.8 * dot_prod * normal
                vel *= 0.85

        # Phase 3: Rasterization Rendering
        if flash_counter > 0:
            screen.fill(flash_color)
            flash_counter -= 1
        else:
            screen.fill((25, 30, 40))  # Default slate background

        # Draw stationary circular obstacle
        pygame.draw.circle(screen, (200, 80, 80), (int(obs_pos[0]), int(obs_pos[1])), int(obs_radius))

        # Render elements for each ball
        for ball in balls:
            pos = ball["pos"]
            vel = ball["vel"]
            radius = ball["radius"]

            if len(ball["trail"]) > 1:
                pygame.draw.lines(screen, (100, 100, 150), False, list(ball["trail"]), 2)

            vector_tip = pos + (vel * 3.0)
            pygame.draw.line(screen, (255, 100, 100), (int(pos[0]), int(pos[1])),
                             (int(vector_tip[0]), int(vector_tip[1])), 3)

            pygame.draw.circle(screen, ball["color"], (int(pos[0]), int(pos[1])), radius)

        # Visual Overlay Text
        b1_pos = balls[0]["pos"]
        b1_vel = balls[0]["vel"]
        pos_txt = font.render(f"Ball 1 Pos: [{b1_pos[0]:.1f}, {b1_pos[1]:.1f}]", True, (200, 200, 200))
        vel_txt = font.render(f"Ball 1 Vel: [{b1_vel[0]:.1f}, {b1_vel[1]:.1f}]", True, (200, 200, 200))
        grav_txt = font.render(f"Gravity: {base_gravity_y:.2f} (ON: {gravity_on})", True, (200, 200, 200))
        counter_txt = font.render(f"Total Wall Hits: {wall_hit_count}", True, (255, 255, 100)) # Highlighted in yellow
        hint_txt = font.render("SPACE: Impulse | A/D: Steer Ball 1 | G: Gravity | T: Clear Trails", True, (150, 150, 150))

        screen.blit(pos_txt, (20, 20))
        screen.blit(vel_txt, (20, 45))
        screen.blit(grav_txt, (20, 70))
        screen.blit(counter_txt, (20, 95))
        screen.blit(hint_txt, (20, HEIGHT - 30))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    run_kinematics_lab()