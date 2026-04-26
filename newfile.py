import pygame
import random

# --- 1. Configuration ---
# Keeping resolution small for better performance on mobile
WIDTH, HEIGHT = 400, 400  
CELL_SIZE = 5             
COLS, ROWS = WIDTH // CELL_SIZE, HEIGHT // CELL_SIZE
FPS = 60

# Colors (RGB)
COLORS = {
    "EMPTY": (0, 0, 0),
    "SAND": (194, 178, 128),
    "WATER": (0, 119, 190),
    "WALL": (100, 100, 100),
    "FIRE": (255, 69, 0),
    "STEAM": (200, 200, 255)
}

# Particle IDs
EMPTY, SAND, WATER, WALL, FIRE, STEAM = 0, 1, 2, 3, 4, 5

def create_grid():
    # Creates a 2D list filled with 0s (EMPTY)
    return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]

def main():
    pygame.init()
    
    # Defining 'screen' here so it's available for the whole function
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Particle Sandbox")
    
    clock = pygame.time.Clock()
    grid = create_grid()
    current_element = SAND

    running = True
    while running:
        # Fill background every frame
        screen.fill(COLORS["EMPTY"])
        
        # --- Handle Input ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            # Mobile users can use keys if they have a keyboard, 
            # otherwise it defaults to SAND
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: current_element = SAND
                if event.key == pygame.K_2: current_element = WATER
                if event.key == pygame.K_3: current_element = WALL
                if event.key == pygame.K_4: current_element = FIRE
                if event.key == pygame.K_c: grid = create_grid()

        # Touch/Mouse Drawing
        if pygame.mouse.get_pressed()[0]:
            mx, my = pygame.mouse.get_pos()
            cx, cy = mx // CELL_SIZE, my // CELL_SIZE
            if 0 <= cx < COLS and 0 <= cy < ROWS:
                grid[cy][cx] = current_element

        # --- Physics Update ---
        # Create a copy so we don't interfere with the current frame's logic
        new_grid = [row[:] for row in grid]
        
        # Scan from bottom to top to make things fall correctly
        for y in range(ROWS - 2, -1, -1):
            for x in range(COLS):
                p = grid[y][x]
                
                if p == SAND:
                    # Try down, then diagonals
                    if grid[y+1][x] == EMPTY:
                        new_grid[y][x], new_grid[y+1][x] = EMPTY, SAND
                    elif x > 0 and grid[y+1][x-1] == EMPTY:
                        new_grid[y][x], new_grid[y+1][x-1] = EMPTY, SAND
                    elif x < COLS-1 and grid[y+1][x+1] == EMPTY:
                        new_grid[y][x], new_grid[y+1][x+1] = EMPTY, SAND
                
                elif p == WATER:
                    # Down first
                    if grid[y+1][x] == EMPTY:
                        new_grid[y][x], new_grid[y+1][x] = EMPTY, WATER
                    # Then try moving sideways to behave like liquid
                    else:
                        direction = random.choice([-1, 1])
                        if 0 <= x + direction < COLS and grid[y][x+direction] == EMPTY:
                            new_grid[y][x], new_grid[y][x+direction] = EMPTY, WATER

                elif p == FIRE:
                    # Fire has a chance to disappear (burn out)
                    if random.random() < 0.15: 
                        new_grid[y][x] = EMPTY
                    # Fire moves UP
                    elif y > 0 and grid[y-1][x] == EMPTY:
                        new_grid[y][x], new_grid[y-1][x] = EMPTY, FIRE
                    
                    # Interaction: If Fire touches Water, it creates Steam
                    if y < ROWS-1 and grid[y+1][x] == WATER:
                        new_grid[y+1][x] = STEAM
                
                elif p == STEAM:
                    # Steam always floats up
                    if y > 0 and grid[y-1][x] == EMPTY:
                        new_grid[y][x], new_grid[y-1][x] = EMPTY, STEAM
                    # Steam disappears quickly
                    if random.random() < 0.05: 
                        new_grid[y][x] = EMPTY

        grid = new_grid

        # --- Draw Particles ---
        for y in range(ROWS):
            for x in range(COLS):
                if grid[y][x] != EMPTY:
                    # Get the color based on the ID
                    particle_type = grid[y][x]
                    # Map the ID to the dictionary keys
                    color_key = list(COLORS.keys())[particle_type]
                    color = COLORS[color_key]
                    
                    pygame.draw.rect(screen, color, 
                                     (x * CELL_SIZE, y * CELL_SIZE, 
                                      CELL_SIZE, CELL_SIZE))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
