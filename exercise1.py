import numpy as np
from PIL import Image 


def exercise_1_target():
#Objective: Layer multi channel sub matrices using coordinate slices

# 1. Initialize the 300x300 black matrice
    print("\n --- Running exercise 1: Precision target flag ---")

    canvas = np.zeros((300, 300, 3), dtype = np.uint8)

# 2. fill the entire canvas background with dark gray


    canvas[:,:] = [50,50,50]
# 3. Layer a bright red outer ring from row/col 50 up to excluding 250

    canvas[50:250, 50:250] = [255, 0, 0]

# 4. layer a solid gold core square directly over the center

    canvas[120:180, 120:180] = [255, 215, 0]

# 5. convert memory layout to image and save 

    Image.fromarray(canvas).save("lab1_ex1_target.png")
    print("saved 'lab1_ex1_target.png'")


def exercise_2_stripes():
    print("\n loading loading big block with stripes coming up")

    #loop logic 

    canvas = np.zeros((400, 400, 3), dtype=np.uint8)

    #fill backrgound with green 

    canvas[:,:] = [191, 0, 255]

    #drawing vertical line with 40 pixels apart each time 

    for y in range (0, 400, 40):
        canvas[ y : y + 15, 0:400] = [255, 255, 255]

        Image.fromarray(canvas).save("lab_ex2_stripes.png")
        print("we just totally stole 40kb of space from your pc with this png")


def exercise_3_gradient():

    print("\n an even better picture coming right up")

    # mapping the physical points of the colours in the pic 

    width, height = 256, 256
    canvas = np.zeros((height, width, 3), dtype = np.uint8)

    #loop every single pixel 

    for y in range(height):
        for x in range(width):
            #calculate color values based on coordinates normalizing x and y for resolution independence 
            
         red_value = 255
         green_value = 255 - x
         blue_value = 255 - x

         canvas[y, x] = [red_value, green_value, blue_value]

    Image.fromarray(canvas).save("lab5_exercise1.png")
    print("saved the pic")















































if __name__ == "__main__":

    print("=========================================")
    print("STARTING COOMPUTER GRAPHICS LAB 3")
    print("=========================================")

    exercise_1_target()
    exercise_2_stripes()
    exercise_3_gradient()

    print("\n=======================================")
    print("LAB COMPLETE VERIFY OUTPUT FILES IN YOUR FOLDER.")
    print("=========================================")

