import numpy as np
from PIL import Image

def exercise_1_parametric_lines():
    print("\n --- Running exercise 1: Precision target flag ---")
    
    canvas = np.zeros((400, 400, 3), dtype=np.uint8)
    color = [255, 255, 255]
    
    x0, y0 = 30, 50
    x1, y1 = 370, 350

    gapped_steps = 15
    for t in np.linspace(0, 1, gapped_steps):
        x = int(x0 + t * (x1 - x0))
        y = int(y0 + t * (y1 - y0))  # Fixed: changed x0 to y0
        canvas[y, x] = [255, 0, 0]

    solid_steps = 500
    for t in np.linspace(0, 1, solid_steps):
        x = int(x0 + t * (x1 - x0))
        y = int(y0 + t * (y1 - y0))  # Fixed: changed x0 to y0
        canvas[y, x] = color

    Image.fromarray(canvas).save("lab1_ex1_target.png")
    print("saved 'lab1_ex1_target.png'")



def exercise_2_implicit_circle():
    print("\n --- Running exercise 2: Precision target flag ---")
    width, height = 400,400
    canvas = np.zeros((height, width, 3), dtype=np.uint8)
    center_x, center_y = 200, 200
    radius=120
    circle_color = [255, 255, 255]

    for y in range(height):
        for x in range(width):
            dx = x - center_x
            dy = y - center_y

            if (dx**2 + dy**2) <= radius**2:
             canvas[y,x] = circle_color


    Image.fromarray(canvas).save("lab5_ex2_target.png")
    print("saved 'lab5_ex5_target.png'")
    
import numpy as np
from PIL import Image

import numpy as np
from PIL import Image

def exercise_3_distance_fields():
    print("\n --- Running exercise 3: Precision target flag ---")
    width, height = 400, 400
    canvas = np.zeros((height, width, 3), dtype=np.uint8)
    
    center_x, center_y = 200, 200
    radius_inner = 95
    radius_outer = 120
    green_ring = [0, 255, 180]
    
    max_dist = np.sqrt(center_x**2 + center_y**2)  

    for y in range(height):
        for x in range(width):
            dx = x - center_x
            dy = y - center_y
            dist = np.sqrt(dx**2 + dy**2)

            if dist <= radius_inner:
                
                blue_val = int(255 * (1.0 - dist / radius_inner))
                canvas[y, x] = [0, 0, blue_val]
            elif dist <= radius_outer:
                
                canvas[y, x] = green_ring
            else:
                
                bg_factor = (dist - radius_outer) / (max_dist - radius_outer)
                blue_val = int(np.clip(255 * bg_factor, 0, 255))
                canvas[y, x] = [0, 0, blue_val]

    Image.fromarray(canvas).save("lab5_ex3_target.png")
    print("saved 'lab5_ex3_target.png'")




if __name__ == "__main__":

    print("=========================================")
    print("STARTING COOMPUTER GRAPHICS LAB 5")
    print("=========================================")

    exercise_1_parametric_lines()
    exercise_2_implicit_circle()
    exercise_3_distance_fields()

    print("\n=======================================")
    print("LAB COMPLETE VERIFY OUTPUT FILES IN YOUR FOLDER.")
    print("=========================================")