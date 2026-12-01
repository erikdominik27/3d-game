import pygame
import numpy as np
import sys
from collections import deque

def run_kinematics_lab():
    print("==================================================")
    print("STARTING COMPUTER GRAPHICS LAB 7: 2D KINEMATICS")
    print("==================================================")
    
    pygame.init()
    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Lab 7: 2D Vector Math and Kinematics - All Tasks")
    clock = pygame.time.Clock()

    # LAB STATE DATA (VECTOR SETUP)
    pos = np.array([400.0, 100.0], dtype=np.float32)
    vel = np.array([5.0, 2.0], dtype=np.float32)
    radius = 20

    # Task 2: Interactive Gravity Controller State
    gravity_on = True
    base_gravity_y = 0.35
    gravity = np.array([0.0, base_gravity_y], dtype=np.float32)

    # Task 3: Movement Trail Setup (Stores up to 100 recent positions)
    position_trail = deque(maxlen=100)

    # Task 4: Stationary Circular Obstacle Setup
    obs_pos = np.array([400.0, 330.0], dtype=np.float32)
    obs_radius = 55.0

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
                    # Apply upward impulse
                    vel[1] = -12.0
                    vel[0] = np.random.uniform(-7.0, 7.0)
                    print(f"[Input Tracker] Impulse Applied. New Velocity Vector: {vel}")
                # Task 2: Gravity Controls
                elif event.key == pygame.K_g:
                    gravity_on = not gravity_on
                elif event.key == pygame.K_UP:
                    base_gravity_y = min(1.0, base_gravity_y + 0.05)
                elif event.key == pygame.K_DOWN:
                    base_gravity_y = max(0.0, base_gravity_y - 0.05)
                # Task 3: Clear Trail
                elif event.key == pygame.K_t:
                    position_trail.clear()

        # Task 1: Continuous Key Checking for A/D Horizontal Movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a]:
            vel[0] -= 1.0  # Accelerate left
        if keys[pygame.K_d]:
            vel[0] += 1.0  # Accelerate right

        # Clamp horizontal velocity to a maximum magnitude of 8.0
        vel[0] = np.clip(vel[0], -8.0, 8.0)
        
        # Update dynamic gravity vector
        gravity[1] = base_gravity_y if gravity_on else 0.0

        # Phase 2: Physics Engine and State Update
        vel += gravity
        pos += vel

        # Record position into trail queue
        position_trail.append((int(pos[0]), int(pos[1])))

        # Reflective Wall Collision Processing
        if pos[0] - radius <= 0:
            pos[0] = radius
            vel[0] *= -0.85
        elif pos[0] + radius >= WIDTH:
            pos[0] = WIDTH - radius
            vel[0] *= -0.85

        if pos[1] - radius <= 0:
            pos[1] = radius
            vel[1] *= -0.85
        elif pos[1] + radius >= HEIGHT:
            pos[1] = HEIGHT - radius
            vel[1] *= -0.80
            vel[0] *= 0.98  # Floor sliding friction

        # Task 4: Stationary Circular Obstacle Collision Detection
        to_ball = pos - obs_pos
        distance = np.linalg.norm(to_ball)
        min_dist = radius + obs_radius

        if distance < min_dist:
            normal = to_ball / distance
            # Correct position overlap to prevent sticking inside
            pos = obs_pos + normal * min_dist
            # Elastic reflection across the collision normal with damping
            dot_prod = np.dot(vel, normal)
            vel = vel - 1.8 * dot_prod * normal
            vel *= 0.85  # Energy loss coefficient

        # Phase 3: Rasterization Rendering
        screen.fill((25, 30, 40))  # Slate background

        # Draw movement trail (Task 3)
        if len(position_trail) > 1:
            pygame.draw.lines(screen, (100, 100, 150), False, list(position_trail), 2)

        # Draw stationary circular obstacle (Task 4)
        pygame.draw.circle(screen, (200, 80, 80), (int(obs_pos[0]), int(obs_pos[1])), int(obs_radius))

        # Draw velocity vector direction line
        vector_tip = pos + (vel * 3.0)
        pygame.draw.line(screen, (255, 100, 100), (int(pos[0]), int(pos[1])),
                         (int(vector_tip[0]), int(vector_tip[1])), 3)

        # Draw physics particle object
        pygame.draw.circle(screen, (50, 180, 255), (int(pos[0]), int(pos[1])), radius)

        # Visual Overlay Text
        pos_txt = font.render(f"Position: [{pos[0]:.1f}, {pos[1]:.1f}]", True, (200, 200, 200))
        vel_txt = font.render(f"Velocity: [{vel[0]:.1f}, {vel[1]:.1f}]", True, (200, 200, 200))
        grav_txt = font.render(f"Gravity: {base_gravity_y:.2f} (ON: {gravity_on})", True, (200, 200, 200))
        hint_txt = font.render("SPACE: Impulse | A/D: Steer | G/Up/Down: Gravity | T: Clear Trail", True, (150, 150, 150))

        screen.blit(pos_txt, (20, 20))
        screen.blit(vel_txt, (20, 45))
        screen.blit(grav_txt, (20, 70))
        screen.blit(hint_txt, (20, HEIGHT - 30))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    run_kinematics_lab()