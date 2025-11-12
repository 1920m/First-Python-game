import pygame
import json
import os
import time
import random
import sys

pygame.init()
clock = pygame.time.Clock()
fps = 60

screen_width = 1280
screen_height = 720
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Idle Reactor 1")

# Time
last_save_time = time.time()
last_money_time = time.time()
last_population_time = time.time()
last_level_time = time.time()

# Load images
log_factory_level_1 = pygame.image.load('img/log_factory_1-removebg-preview.png')
log_factory_level_8 = pygame.image.load('img/log_cabin-removebg-preview.png')
log_factory_level_15 = pygame.image.load('img/log_factory_3-removebg-preview.png')
steam_factory_level_23 = pygame.image.load('img/steam_factory_2-removebg-preview.png')
steam_factory_level_29 = pygame.image.load('img/steam_factory_1-removebg-preview.png')
steam_factory_level_36 = pygame.image.load('img/steam_factory_4-removebg-preview.png')
steam_factory_level_43 = pygame.image.load('img/level_50_coal_factory_no_bg.png')
backround_log = pygame.image.load('img/idle reactor background.jpeg')
backround_steam = pygame.image.load('img/industrial background.jpg')
backround_modern = pygame.image.load('img/modern background.jpg')
purchase_menue = pygame.image.load('img/menue-removebg-preview.png')
house = pygame.image.load('img/house2-removebg-preview.png')
exit_button = pygame.image.load('img/exit_button-removebg-preview.png')
enter_menue = pygame.image.load('img/menue enter key.png')

# Scale images for backgrounds and buttons
scale_backround_steam = pygame.transform.scale(backround_steam, (
    backround_steam.get_width() * 1.07, backround_steam.get_height() * 1.07))
scale_backround_modern = pygame.transform.scale(backround_modern, (
    backround_modern.get_width() // 1.5, backround_modern.get_height() // 1.5))
scale_exit_button = pygame.transform.scale(exit_button, (exit_button.get_width() // 10, exit_button.get_height() // 10))
scale_enter_menue = pygame.transform.scale(enter_menue, (enter_menue.get_width() // 3, enter_menue.get_height() // 3))

# Load reactor animation frames
factory_level_20_frames = [
    pygame.image.load(f"img/Reactor_glow_{num}.png") for num in range(1, 5)
]

# Scale images
max_width, max_height = 500, 300
factory_level_20_frames = [
    pygame.transform.scale(frame, (max_width, max_height)) for frame in factory_level_20_frames
]

# Animation settings
animation_index = 0  # Current frame index
animation_speed = 10  # Change frame every 10 game ticks
frame_counter = 0  # Keeps track of time for animation
# Load or initialize game data
SAVE_FILE = "game_data.json"


def load_game():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r") as f:
            return json.load(f)
    return {"money": 0, "population": 10, "level": 1}


def save_game(data):
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f)


game_data = load_game()
money = game_data["money"]
level = int(game_data["level"])
population = game_data["population"]


# Get factory image based on the level
def get_factory_image(level, frame_index=0):
    if level < 8:
        return pygame.transform.scale(log_factory_level_1,
                                      (log_factory_level_1.get_width() // 1.5, log_factory_level_1.get_height() // 1.5))
    elif level < 15:
        return pygame.transform.scale(log_factory_level_8,
                                      (log_factory_level_8.get_width() // 1.5, log_factory_level_8.get_height() // 1.5))
    elif level < 23:
        return pygame.transform.scale(log_factory_level_15,
                                      (log_factory_level_15.get_width() // 1.25, log_factory_level_15.get_height() // 1.25))
    elif level < 29:
        return pygame.transform.scale(steam_factory_level_23,
                                      (steam_factory_level_23.get_width(), steam_factory_level_23.get_height()))
    elif level < 36:
        return pygame.transform.scale(steam_factory_level_29,
                                      (steam_factory_level_29.get_width(), steam_factory_level_29.get_height()))
    elif level < 43:
        return pygame.transform.scale(steam_factory_level_36,
                                      (steam_factory_level_36.get_width(), steam_factory_level_36.get_height()))
    elif level < 50:
        return pygame.transform.scale(steam_factory_level_43,
                                      (steam_factory_level_43.get_width(), steam_factory_level_43.get_height()))
    else:
        return factory_level_20_frames[frame_index]


# Position of the factory
def factory_position():
    factory_y = screen_height - get_factory_image(level).get_height() - 10
    factory_rect = get_factory_image(level).get_rect(topleft=(100, factory_y))
    return factory_rect


# Money animation logic
money_animations = []


def draw_anim():
    for anim in money_animations[:]:
        x, y, opacity = anim
        money_surface = font.render("$$", True, (0, 255, 25))
        money_surface.set_alpha(opacity)
        screen.blit(money_surface, (x, y))

        anim[1] -= 1  # Move up
        anim[2] -= 5  # Reduce opacity

        if anim[2] <= 0:
            money_animations.remove(anim)


# Logic to earn money and create animations
def get_money():
    global money, last_money_time
    current_time = time.time()

    money_earnings = {
        (0, 14): random.randint(0, 692) + 1000,
        (14, 23): random.randint(0, 346) + 2500,
        (23, 30): random.randint(0, 596) + 6000,
        (30, 50): random.randint(0, 2429) + 10000,
        (50, float('inf')): random.randint(0, 3078) + 30000,
    }

    for level_range, earning in money_earnings.items():
        if level_range[0] <= level < level_range[1]:
            if current_time - last_money_time >= 3.5:
                money += earning
                last_money_time = current_time
                money_animations.append([factory_rect.centerx + random.randint(-30, 30), factory_rect.top - 20, 255])
                game_data["money"] = money
                save_game(game_data)


def get_population():
    global population, last_population_time
    current_time = time.time()

    if level < 23:
        population_increment = random.randint(2, 428)
    elif level < 50:
        population_increment = random.randint(2, 1287)
    else:
        population_increment = 0  # No population increase at level >= 50

    if population_increment and current_time - last_population_time >= 2:
        population += population_increment
        last_population_time = current_time
        game_data["population"] = population
        save_game(game_data)


def level_up():
    global level, last_level_time
    current_time = time.time()
    level_ups = {
        (0, 22): 10,
        (22, 49): 15,
        (49, float('inf')): 20,
    }

    for level_range, time_interval in level_ups.items():
        if level_range[0] <= level < level_range[1]:
            if current_time - last_level_time >= time_interval:
                level += 1
                last_level_time = current_time
                game_data["level"] = level
                save_game(game_data)


# Main loop
font = pygame.font.SysFont('Bauhaus 93', 30)

enter_menue_cordonates = (1100, 0)
exit_menue_cordonates = (1200, 18)
menu_position = (485, -25)

white = (255, 255, 255)
menu_open = False
run = True
while run:
    current_time = time.time()
    clock.tick(fps)

    if level < 23:
        screen.blit(backround_log, (0, 0))
    elif level < 50:
        screen.blit(scale_backround_steam, (0, 0))
    else:
        screen.blit(scale_backround_modern, (0, 0))

    factory_rect = factory_position()
    get_money()
    get_population()
    level_up()
    draw_anim()

    if level >= 50:
        screen.blit(factory_level_20_frames[animation_index], factory_rect.topleft)

        # Update animation frame
        frame_counter += 1
        if frame_counter >= animation_speed:
            frame_counter = 0
            animation_index = (animation_index + 1) % len(factory_level_20_frames)
    else:
        screen.blit(get_factory_image(level), factory_rect.topleft)\

    # Display money, population, and level
    screen.blit(font.render(f"Money: ${money:.2f}", True, white), (20, 20))
    screen.blit(font.render(f"Population: {population}", True, white), (20, 60))
    screen.blit(font.render(f"Level: {level}", True, white), (20, 100))

    if current_time - last_save_time >= 2:
        game_data = {"money": money, "population": population, "level": level}
        save_game(game_data)
        last_save_time = current_time

    # Display menu if open
    if menu_open:
        screen.blit(purchase_menue, menu_position)  # Show the menu
        screen.blit(scale_exit_button, exit_menue_cordonates)  # Exit button for the menu

    else:
        screen.blit(scale_enter_menue, enter_menue_cordonates)  # Show the Enter menu button

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            # Open menu if Enter button is clicked
            if not menu_open and pygame.Rect(enter_menue_cordonates[0], enter_menue_cordonates[1],
                                             scale_enter_menue.get_width(),
                                             scale_enter_menue.get_height()).collidepoint(event.pos):
                menu_open = True

            # Close menu if Exit button is clicked
            elif menu_open and pygame.Rect(exit_menue_cordonates[0], exit_menue_cordonates[1],
                                           scale_exit_button.get_width(), scale_exit_button.get_height()).collidepoint(
                    event.pos):
                menu_open = False

    pygame.display.flip()  # Update the screen

# Save on exit
save_game(game_data)
pygame.quit()

