import pygame
import sys
import random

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
    font = pygame.font.SysFont("Arial", 22)

    
    middle_box = pygame.Rect(0, 0, 120, 120)
    middle_box.center = (width // 2, height // 2)

    # Top moving box setup
    box_size = 80
    box_x = 100
    box_y = 50
    box_speed = 10

    # Colors
    box_default_color = (70, 130, 180)    
    box_hover_color = (255, 165, 0)       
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
        # Move top box horizontally and bounce off boundaries
        box_x += box_speed
        if box_x <= 0 or box_x + box_size >= width:
            box_speed = -box_speed

        moving_rect = pygame.Rect(box_x, box_y, box_size, box_size)

        
        mouse_pos = pygame.mouse.get_pos()
        middle_hovered = middle_box.collidepoint(mouse_pos)

        
        screen.fill(bg_color)

        
        pygame.draw.rect(screen, (0, 200, 150), moving_rect)
        pygame.draw.rect(screen, (255, 255, 255), moving_rect, 2)

        
        middle_color = box_hover_color if middle_hovered else box_default_color
        pygame.draw.rect(screen, middle_color, middle_box)
        pygame.draw.rect(screen, (255, 255, 255), middle_box, 3)

        
        frame_text = font.render(f"Frames: {frame_count}", True, text_color)
        hover_text = font.render(f"Middle Hovered: {middle_hovered}", True, text_color)
        controls_text = font.render("Controls: [SPACE] Change BG | [ESC] Exit", True, (180, 180, 180))

        screen.blit(frame_text, (20, 20))
        screen.blit(hover_text, (20, 50))
        screen.blit(controls_text, (20, height - 40))

        pygame.display.flip()
        clock.tick(fps)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    run_realtime_engine_lab()