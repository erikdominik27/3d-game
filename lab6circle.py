import pygame
import sys
import random
import math


def move_vertical_circle(circle, bottom_limit, top_limit=0):
    """Moves a circle vertically and bounces off boundaries."""
    circle["y"] += circle["speed"]
    if circle["y"] - circle["radius"] <= top_limit or circle["y"] + circle["radius"] >= bottom_limit:
        circle["speed"] = -circle["speed"]


def run_realtime_engine_lab():
    print("=======")
    print("Starting lab 6")
    print("=======")

    pygame.init()
    width, height = 800, 600

    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Real-Time Engine Lab 6")

    clock = pygame.time.Clock()
    fps = 60
    frame_count = 0
    font = pygame.font.SysFont("Arial", 20)

    # 1. Middle Target Circle Setup
    middle_radius = 60
    middle_center = (width // 2, height // 2)

    # 2. Left Moving Circle Setup
    left_circle = {
        "x": 80,
        "y": 100,
        "radius": 35,
        "speed": 6
    }

    # 3. Right Moving Circle Setup
    right_circle = {
        "x": width - 80,
        "y": height - 150,
        "radius": 35,
        "speed": -6
    }

    # Colors
    circle_default_color = (70, 130, 180)   # Steel blue
    circle_hover_color = (255, 165, 0)      # Bright orange
    side_circle_color = (0, 200, 150)       # Teal/Green
    bg_color = (30, 30, 30)
    text_color = (255, 255, 255)

    running = True
    while running:
        frame_count += 1

        # ----------------- EVENT HANDLING -----------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    bg_color = (
                        random.randint(0, 255),
                        random.randint(0, 255),
                        random.randint(0, 255),
                    )

        # ----------------- UPDATE LOGIC -----------------
        # Move circles using the function
        bottom_limit = height - 80
        move_vertical_circle(left_circle, bottom_limit)
        move_vertical_circle(right_circle, bottom_limit)

        # Check mouse hover on the center circle
        mouse_pos = pygame.mouse.get_pos()
        dist_to_middle = math.hypot(mouse_pos[0] - middle_center[0], mouse_pos[1] - middle_center[1])
        middle_hovered = dist_to_middle <= middle_radius

        # ----------------- RENDERING -----------------
        screen.fill(bg_color)

        # Draw Left Circle
        pygame.draw.circle(screen, side_circle_color, (left_circle["x"], int(left_circle["y"])), left_circle["radius"])
        pygame.draw.circle(screen, (255, 255, 255), (left_circle["x"], int(left_circle["y"])), left_circle["radius"], 2)

        # Draw Right Circle
        pygame.draw.circle(screen, side_circle_color, (right_circle["x"], int(right_circle["y"])), right_circle["radius"])
        pygame.draw.circle(screen, (255, 255, 255), (right_circle["x"], int(right_circle["y"])), right_circle["radius"], 2)

        # Draw Center Target Circle
        current_center_color = circle_hover_color if middle_hovered else circle_default_color
        pygame.draw.circle(screen, current_center_color, middle_center, middle_radius)
        pygame.draw.circle(screen, (255, 255, 255), middle_center, middle_radius, 3)

        # Bottom UI Text
        frame_text = font.render(f"Frames: {frame_count}", True, text_color)
        hover_text = font.render(f"Center Hovered: {middle_hovered}", True, text_color)
        controls_text = font.render("Controls: [SPACE] Change BG | [ESC] Exit", True, (180, 180, 180))

        screen.blit(frame_text, (20, height - 65))
        screen.blit(hover_text, (200, height - 65))
        screen.blit(controls_text, (20, height - 35))

        pygame.display.flip()
        clock.tick(fps)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    run_realtime_engine_lab()