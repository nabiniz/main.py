
# That's Not My PROF: Title Screen
# main.py by Nabiha Nizam, 21237980
#Nabiha Nizam, 21237980: Connected code files
# CHE 120 Project

#Import libraries
#code uses operating system for the file pathway, random selection
#using pygame
#We want to make sure the program has the ability to load each professor's code#

import sys
import os
import random
import pygame
import importlib

from pygame.examples.cursors import color_cursor

#Initialize the audio before the game
#https://www.pygame.org/docs/ref/mixer.html
#This allows us to configure the audio

pygame.mixer.pre_init(44100, -16, 2, 4096) #Sets the audio
pygame.init() #initialize pygame modules
#test if the mixer is initialized
if not pygame.mixer.get_init():
    try:
        pygame.mixer.init(44100, -16, 2, 4096)
    except pygame.error as error:
        print("AUDIO INITIALIZATION FAILED:", error, flush=True)

#Settings: Dimensions and colours that will be consistent throughout
#This allows us to have a consistent theme and design for every path
#https://www.pygame.org/docs/ref/display.html

WIDTH = 960
HEIGHT = 720

BONE = (225, 225, 210)
RED = (190, 30, 30)
DARK = (15, 20, 20)
DARK_RED = (60, 10, 10)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("That's Not My Prof")
clock = pygame.time.Clock()

#Files: location and paths
#Identifies folders and files
#Find the soundtrack we have
#Load the background images (with the appropriate dimensions)
folder = os.path.dirname(os.path.abspath(__file__))
pygame.mouse.set_cursor(*pygame.cursors.ball)
#I just wanted to see different cursors...

image_path = os.path.join(folder, "assets", "titlescreen.jpg")
good_background_path = os.path.join(folder, "assets", "goodbackground.jpg")

# Find the soundtrack inside assets/music. This accepts game_theme.mp3,
# game_theme.ogg, and filename variations such as game-theme.mp3.
music_folder = os.path.join(folder, "assets", "music")

background = pygame.image.load(image_path)
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

good_background = pygame.image.load(good_background_path)
good_background = pygame.transform.scale(good_background, (WIDTH, HEIGHT))

#
# All professor files are beside main.py.
#Each member coded one professor so we needed to keep the files together
#The main program loops towards this list to be under one launch function
professors_files = [
    "milad.py",
    "itti.py",
    "babela.py",
    "zim.py"
]

#MUSIC
#Check if the music is muted, playing, or failed (easy for debugging)

muted = False
music_playing = False
music_error = ""
loaded_music_path = None

#Starts the music whenever needed

def start_background_music():
    """Load and loop the soundtrack from assets/music."""
    global music_playing, music_error, loaded_music_path

    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(44100, -16, 2, 4096)

        # Check whether the music folder exists before searching inside it.
        if os.path.isdir(music_folder):

            # Create a list of supported audio file formats.
            audio_files = []
            for filename in os.listdir(music_folder):
                if filename.lower().endswith((".mp3", ".ogg", ".wav")):
                    audio_files.append(os.path.join(music_folder, filename))

            # Give preference to the game theme file.
            audio_files.sort(key=lambda path: (
                "game_theme" not in os.path.basename(path).lower().replace("-", "_").replace(" ", "_"),
                not path.lower().endswith(".ogg")
            ))

            # Only attempt to load music if audio files were found.
            if len(audio_files) > 0:

                for audio_path in audio_files:
                    try:
                        pygame.mixer.music.load(audio_path)
                        pygame.mixer.music.set_volume(0.85 if not muted else 0)
                        pygame.mixer.music.play(-1)

                        music_playing = True
                        music_error = ""
                        loaded_music_path = audio_path

                        print("BACKGROUND MUSIC PLAYING:", audio_path, flush=True)
                        return

                    except pygame.error as error:
                        print("COULD NOT PLAY:", audio_path, str(error), flush=True)

                # If none of the audio files worked, record the error.
                music_playing = False
                music_error = "No supported music file could be loaded."
                loaded_music_path = None

            else:
                music_playing = False
                music_error = "No MP3, OGG, or WAV file was found in assets/music."
                loaded_music_path = None

        else:
            music_playing = False
            music_error = "I cannot find the folder: " + music_folder
            loaded_music_path = None

    except (pygame.error, OSError) as error:
        music_playing = False
        music_error = str(error)
        loaded_music_path = None
        print("BACKGROUND MUSIC ERROR:", music_error, flush=True)
#We made the function separate to make it easier when we restart and pause the main track
start_background_music()


def keep_background_music_playing():
    """Restart the loop if a module or audio device interrupts playback."""
    global music_playing
    if muted or not loaded_music_path:
        return
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(44100, -16, 2, 4096)
            pygame.mixer.music.load(loaded_music_path)
        if not pygame.mixer.music.get_busy():
            pygame.mixer.music.play(-1)
        music_playing = True
    except pygame.error as error:
        music_playing = False
        print("BACKGROUND MUSIC RESTART FAILED:", error, flush=True)

#Switching to the professor from main screen
#
def launch_random_professor():
    """
    Run one complete campaign in a randomized order.
    Each professor is played once. A loss ends the campaign immediately.
    """
    print("START GAME BUTTON CLICKED", flush=True)

    # Keep the original three-second transition screen.
    start_time = pygame.time.get_ticks()
    while pygame.time.get_ticks() - start_time < 3000:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        screen.blit(good_background, (0, 0))
        pygame.display.flip()
        clock.tick(60)

    # Shuffle a copy so every professor appears exactly once.
    professor_order = professors_files[:]
    random.shuffle(professor_order)

    print("Professor order:", professor_order, flush=True)

    points = 0
    completed_professors = []
    lost = False
    interrupted = False
    error_message = ""

    for selected_professor in professor_order:
        professor_path = os.path.join(folder, selected_professor)
        module_name = os.path.splitext(selected_professor)[0]

        print("Starting:", selected_professor, flush=True)

        if not os.path.isfile(professor_path):
            error_message = "MISSING PROFESSOR FILE: " + selected_professor
            print(error_message, flush=True)
            interrupted = True
            break

        try:
            keep_background_music_playing()
            # Import the professor file as a module. It reuses the existing
            # Pygame window instead of starting another Python process.
            professor_module = importlib.import_module(module_name)
            professor_module.point = points
            pygame.display.set_caption("That's Not My Prof")
            result = professor_module.main()

            # Restore the game theme after Babela finishes.
            if selected_professor.lower() == "babela.py":
                start_background_music()
            else:
                keep_background_music_playing()

        except Exception as error:
            error_message = "COULD NOT START " + selected_professor
            print("Professor error:", error, flush=True)
            interrupted = True
            break

        print("Professor round finished with result:", result, flush=True)

        if result == 0:
            # The professor module already added the point for a correct decision.
            points = professor_module.point
            completed_professors.append(selected_professor)

        elif result == 1:
            # The player made the wrong door decision. End the campaign.
            points = professor_module.point
            lost = True
            break

        else:
            # ESC or closing the game stops the campaign.
            points = professor_module.point
            interrupted = True
            break

    # Show the official campaign ending after all four rounds or a loss.
    if not interrupted:
        show_campaign_result(
            points,
            won=(len(completed_professors) == len(professors_files)),
            lost=lost
        )
    elif error_message:
        show_campaign_result(points, won=False, lost=False, error_message=error_message)

    # Restore the main menu caption. The same music keeps playing.
    pygame.display.set_caption("That's Not My Prof")


def show_campaign_result(points, won, lost=False, error_message=""):
    """Show the final score after the full campaign has ended."""
    showing = True

    while showing:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                    showing = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                showing = False

        if won:
            screen.blit(good_background, (0, 0))
            heading_text = "SHIFT SURVIVED"
            detail_text = "ALL FOUR PROFESSORS CLEARED!"
            heading_colour = BONE
        else:
            screen.blit(background, (0, 0))
            heading_text = "GAME OVER" if lost else "CAMPAIGN STOPPED"
            detail_text = (
                "AN ANOMALY ENTERED THE FYT OFFICE."
                if lost else error_message
            )
            heading_colour = RED

        dark_cover = pygame.Surface((WIDTH, HEIGHT))
        dark_cover.set_alpha(175)
        dark_cover.fill((0, 0, 0))
        screen.blit(dark_cover, (0, 0))

        heading = title_font.render(heading_text, True, heading_colour)
        screen.blit(heading, heading.get_rect(center=(WIDTH // 2, 220)))

        detail = subtitle_font.render(detail_text, True, BONE)
        screen.blit(detail, detail.get_rect(center=(WIDTH // 2, 310)))

        score = title_font.render(
            f"FINAL POINTS: {points} / {len(professors_files)}",
            True, BONE
        )
        screen.blit(score, score.get_rect(center=(WIDTH // 2, 405)))

        hint = body_font.render(
            "PRESS ENTER TO RETURN TO THE MAIN MENU",
            True, BONE
        )
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 520)))

        pygame.display.flip()
        clock.tick(60)

#Create fonts consistent for the game
title_font = pygame.font.SysFont("courier new", 48, bold=True)
subtitle_font = pygame.font.SysFont("courier new", 28)
button_font = pygame.font.SysFont("courier new", 26, bold=True)
body_font = pygame.font.SysFont("courier new", 18)
small_font = pygame.font.SysFont("courier new", 16)


#Instructions (For start page)
#Store instructions in a list of strings to make display easier
#Each line uses a loop to edit the instructions without changing the drawing code
how_to_play = [
    "It's exam season. You are a First Year Tutor",
    "working late in the office.",
    "",
    "Professors come to your door with requests.",
    "But an email warned that something is out there...",
    "They look like the profs, but something's not right.",
    "Listen closely. STAY CALM. Watch for anything unusual.",
    "",
    "Press O to OPEN the door for a real professor.",
    "Press C to CLOSE the door on an impostor.",
    "Press Y to ask another question",
    "Press N to stop asking and make final decision",
    "ENTER / SPACE = continue after each professor",
    "Survive all four professors to finish your shift.",
    "",
    "If an impostor gets in, all the FYTs are in danger.",
    "First-year eng students can't pass without their FYTs.",
    "Don't let them down!"
]


#Defines the start buttons and their functions
start_button = pygame.Rect(330, 440, 300, 56)
howto_button = pygame.Rect(330, 510, 300, 56)
quit_button = pygame.Rect(330, 580, 300, 56)
close_button = pygame.Rect(380, 600, 200, 48)

#Design for the buttons
#One function allows a hover effect
def draw_button(text, rect, mouse):

    if rect.collidepoint(mouse):
        pygame.draw.rect(screen, DARK_RED, rect)
        pygame.draw.rect(screen, RED, rect, 2)

    else:
        pygame.draw.rect(screen, DARK, rect)
        pygame.draw.rect(screen, (110, 120, 110), rect, 2)

    label = button_font.render(text, True, BONE)
    label_rect = label.get_rect(center=rect.center)
    screen.blit(label, label_rect)


#MAIN LOOP
#Allows the menu to keep running until the player quics and reptition
#Chceks the input, updates the screan and limtis FPS
page = "menu"
running = True

while running:
#processing keys, mouse clicks and closing windows
#pygame uses the event queue so that the game is responsive to the user
    keep_background_music_playing()
    mouse = pygame.mouse.get_pos()

    # --- Check player input ---
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_m:
                muted = not muted

                if music_playing and pygame.mixer.get_init():
                    if muted:
                        pygame.mixer.music.set_volume(0)
                    else:
                        pygame.mixer.music.set_volume(0.75)

            if event.key == pygame.K_ESCAPE and page == "howto":
                page = "menu"

        if event.type == pygame.MOUSEBUTTONDOWN:

            if page == "menu":

                if start_button.collidepoint(event.pos):
                    launch_random_professor()

                elif howto_button.collidepoint(event.pos):
                    page = "howto"

                elif quit_button.collidepoint(event.pos):
                    running = False

            elif page == "howto":

                if close_button.collidepoint(event.pos):
                    page = "menu"

    #Rdedraw the background each frame
    screen.blit(background, (0, 0))

    if page == "menu" or page == "howto":
#Randomly changes the title colour to make a flickering effect
#Random numbr keep sthe effect unpredictable and doesn't need animation
        # Original title flicker
        if random.randint(1, 40) == 1:
            title_colour = RED
        else:
            title_colour = BONE

        title = title_font.render(
            "That's Not My Prof", True, title_colour
        )

        screen.blit(
            title,
            title.get_rect(center=(WIDTH // 2, 130))
        )

        subtitle = subtitle_font.render(
            "First Year Tutor Office Ver.",
            True,
            (150, 160, 150)
        )

        screen.blit(
            subtitle,
            subtitle.get_rect(center=(WIDTH // 2, 185))
        )

        if page == "menu":

            draw_button("START GAME", start_button, mouse)
            draw_button("HOW TO PLAY", howto_button, mouse)
            draw_button("QUIT", quit_button, mouse)

        else:

            draw_button("START GAME", start_button, (-1, -1))
            draw_button("HOW TO PLAY", howto_button, (-1, -1))
            draw_button("QUIT", quit_button, (-1, -1))

        hint = small_font.render(
            "M = mute music", True, (140, 145, 140)
        )

        screen.blit(hint, (12, HEIGHT - 26))

        if music_playing:
            music_status_text = "MUSIC: PLAYING"
            music_status_colour = (140, 170, 140)
        else:
            music_status_text = "MUSIC ERROR: CHECK CONSOLE"
            music_status_colour = RED

        music_status = small_font.render(
            music_status_text, True, music_status_colour
        )
        screen.blit(music_status, (WIDTH - music_status.get_width() - 12, HEIGHT - 26))

    #Instructions pop up,
#Displayed as an overlay to keep it hovering and the game active
#Design choices
    if page == "howto":

        dark_cover = pygame.Surface((WIDTH, HEIGHT))
        dark_cover.set_alpha(170)
        dark_cover.fill((0, 0, 0))

        screen.blit(dark_cover, (0, 0))

        box = pygame.Rect(100, 80, 760, 560)

        pygame.draw.rect(screen, DARK, box)
        pygame.draw.rect(screen, RED, box, 3)

        heading = title_font.render("HOW TO PLAY", True, BONE)

        screen.blit(
            heading,
            heading.get_rect(center=(WIDTH // 2, 130))
        )

        y = 180

        for line in how_to_play:

            text = body_font.render(line, True, BONE)
            screen.blit(text, (130, y))
            y += 26

        draw_button("CLOSE", close_button, mouse)

#Flips the display after drawign everythign so all changes are together
#clock.tick(60) allows the loop to cap at 60fps so the game doesn't run unncessarilt and is consistent
    pygame.display.flip()
    clock.tick(60)


pygame.quit()
sys.exit()
