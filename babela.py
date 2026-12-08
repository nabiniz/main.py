
"""
WATERLOO ANOMALY — PROFESSOR BABELA
CHE 120 Project

Babela uses full-scene images stored in assets/babela_pics.
The main menu handles the three-second goodbackground intro.

Controls:
    ENTER / SPACE = continue from a question
    Y = ask another question
    N = stop asking and make the final decision
    O = open the door
    C = close the door
    R = restart after the ending
    ESC = quit
"""

import os
import random
import sys
import pygame



# SETTINGS


pygame.init()

WIDTH, HEIGHT = 960, 720
FPS = 60

SCREEN = pygame.display.get_surface()

if SCREEN is None:
    SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption("WATERLOO ANOMALY - Professor Babela")
CLOCK = pygame.time.Clock()

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSET_FOLDER = os.path.join(ROOT, "assets")
IMAGE_FOLDER = os.path.join(ASSET_FOLDER, "babela_pics")
MUSIC_FOLDER = os.path.join(ASSET_FOLDER, "music")

SCENE_IMAGES = {}



# IMAGE LOADING


def get_scene_image(scene_name):
    """Load and cache one of Babela's full-scene images."""

    if scene_name not in SCENE_IMAGES:
        image = None

        possible_names = [
            scene_name,
            scene_name.replace(".", "_"),
            scene_name.split(".", 1)[1],
            scene_name.split(".", 1)[1].replace(".", "_")
        ]

        for name in possible_names:
            for extension in (".jpg", ".jpeg", ".png", ".webp"):
                image_path = os.path.join(
                    IMAGE_FOLDER,
                    name + extension
                )

                if os.path.exists(image_path):
                    image = pygame.image.load(image_path).convert()
                    image = pygame.transform.scale(
                        image, (WIDTH, HEIGHT)
                    )
                    break

            if image is not None:
                break

        if image is None:
            raise FileNotFoundError(
                f"Could not find {scene_name} in {IMAGE_FOLDER}. "
                "Check the image filename and extension."
            )

        SCENE_IMAGES[scene_name] = image

    return SCENE_IMAGES[scene_name]


def draw_scene(closed=False):
    """Show the correct real/anomaly image and darkness stage."""

    professor_type = "bad" if is_anomaly else "good"

    if closed:
        scene_stage = "badclosed" if background_level > 0 else "goodclosed"
    elif background_level >= 2:
        scene_stage = "bad2open"
    elif background_level == 1:
        scene_stage = "badopen"
    else:
        scene_stage = "goodopen"

    image_name = f"babela.{professor_type}.{scene_stage}"
    SCREEN.blit(get_scene_image(image_name), (0, 0))



# FONTS AND COLOURS


def make_font(size, bold=False):
    return pygame.font.SysFont("Courier New", size, bold=bold)


FONT_SMALL = make_font(17)
FONT = make_font(21)
FONT_MEDIUM = make_font(26, bold=True)
FONT_LARGE = make_font(42, bold=True)
FONT_TITLE = make_font(54, bold=True)

WHITE = (240, 239, 230)
BLACK = (10, 12, 15)
DARK_PANEL = (18, 22, 27)
PANEL_BORDER = (125, 133, 137)
GREEN = (105, 205, 145)
RED = (210, 65, 65)
GREY = (145, 151, 155)
YELLOW = (225, 195, 105)



# BABELA QUESTION BANK


BABELA = {
    "name": "PROFESSOR BABELA",

    "good_music": os.path.join(
        MUSIC_FOLDER, "goodcriminal.mp3"
    ),

    "bad_music": os.path.join(
        MUSIC_FOLDER, "badcriminal.mp3"
    ),

    "questions": [
        {
            "question": "What kind of music do you like?",
            "good_answer": "Let me play you my favourite song.",
            "bad_answer": "Let me play you my favourite song."
        },
        {
            "question": "Up to what span can the human mind comprehend?",
            "good_answer": "R^3",
            "bad_answer": "R^5"
        },
        {
            "question": (
                "Have you ever waited three hours in an airport "
                "because a certain president wanted to play golf?"
            ),
            "good_answer": "OH MY GOD YES. So annoying.",
            "bad_answer": "No? That doesn't sound like a big deal, I'd wait!"
        }
    ]
}



# GAME STATE


STATE_QUESTION = "question"
STATE_CONTINUE = "continue"
STATE_DECISION = "decision"
STATE_ENDING = "ending"

state = STATE_QUESTION

point = (
    int(sys.argv[1])
    if len(sys.argv) > 1 and sys.argv[1].isdigit()
    else 0
)

is_anomaly = False
question_index = 0
background_level = 0

ending_message = ""
ending_success = False
ending_closed = False



# MUSIC


def stop_music():
    """Stop the current soundtrack."""

    if pygame.mixer.get_init():
        pygame.mixer.music.stop()


def play_music():
    """Play the correct soundtrack for real or anomalous Babela."""

    if is_anomaly:
        music_path = BABELA["bad_music"]
    else:
        music_path = BABELA["good_music"]

    print(
        "BABELA SELECTED:",
        "ANOMALY" if is_anomaly else "REAL",
        flush=True
    )

    print("BABELA MUSIC PATH:", music_path, flush=True)

    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(44100, -16, 2, 4096)

        if not os.path.isfile(music_path):
            print(
                "BABELA MUSIC FILE NOT FOUND:",
                music_path,
                flush=True
            )
            return

        # Stop the main game's theme first.
        pygame.mixer.music.stop()

        # Replace the main theme with Babela's soundtrack.
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.set_volume(0.85)
        pygame.mixer.music.play(-1)

        print(
            "BABELA MUSIC STARTED:",
            pygame.mixer.music.get_busy(),
            flush=True
        )

    except (pygame.error, OSError) as error:
        print("BABELA MUSIC ERROR:", error, flush=True)



# GAME FUNCTIONS


def start_game():
    """Start a fresh Babela encounter."""

    global state, point, is_anomaly
    global question_index, background_level
    global ending_message, ending_success, ending_closed

    # Keep cumulative campaign points.
    is_anomaly = random.choice([True, False])

    question_index = 0
    background_level = 0

    ending_message = ""
    ending_success = False
    ending_closed = False

    state = STATE_QUESTION

    # Start the correct Babela soundtrack.
    play_music()

    print(
        "BABELA GAME STARTED:",
        "ANOMALY" if is_anomaly else "REAL",
        flush=True
    )


def current_answer():
    question = BABELA["questions"][question_index]

    if is_anomaly:
        return question["bad_answer"]

    return question["good_answer"]


def ask_next_question():
    """Move to the next question and update the anomaly darkness."""

    global question_index, background_level, state

    if question_index < len(BABELA["questions"]) - 1:
        question_index += 1

        if is_anomaly:
            background_level = min(question_index, 2)

        state = STATE_QUESTION

    else:
        state = STATE_DECISION


def stop_asking():
    """Move from questioning to the final decision."""

    global state
    state = STATE_DECISION


def make_decision(choice):
    """O = open; C = close. Correct decisions earn one point."""

    global point, state
    global ending_message, ending_success, ending_closed

    ending_closed = (choice == "C")

    correct = (
        (not is_anomaly and choice == "O")
        or (is_anomaly and choice == "C")
    )

    if correct:
        point += 1
        ending_success = True

        if is_anomaly:
            ending_message = (
                "CORRECT. YOU STOPPED THE ANOMALY.\n"
                "THE FYT OFFICE IS SAFE... FOR NOW."
            )
        else:
            ending_message = (
                "CORRECT. THE REAL PROFESSOR IS ALLOWED IN.\n"
                "THE FYT OFFICE IS SAFE... FOR NOW."
            )

    else:
        ending_success = False

        if is_anomaly:
            ending_message = (
                "WRONG. YOU LET THE ANOMALY INSIDE.\n"
                "THE FYT OFFICE HAS FALLEN."
            )
        else:
            ending_message = (
                "WRONG. YOU TURNED AWAY A REAL PROFESSOR.\n"
                "THE FYT OFFICE HAS LOST ITS TRUST."
            )

    state = STATE_ENDING
    stop_music()



# DRAWING HELPERS


def draw_text(surface, text, font, colour, x, y, center=False):
    image = font.render(str(text), True, colour)
    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    surface.blit(image, rect)
    return rect


def draw_wrapped_text(
    surface, text, font, colour, rect, line_spacing=7
):
    """Draw text inside a rectangle, wrapping at word boundaries."""

    words = str(text).split()
    lines = []
    current = ""

    for word in words:
        test = word if not current else current + " " + word

        if font.size(test)[0] <= rect.width:
            current = test
        else:
            if current:
                lines.append(current)

            current = word

    if current:
        lines.append(current)

    y = rect.y

    for line in lines:
        draw_text(surface, line, font, colour, rect.x, y)
        y += font.get_linesize() + line_spacing

    return y


def draw_office(closed=False):
    draw_scene(closed=closed)


def draw_header():
    draw_text(
        SCREEN, "WATERLOO ANOMALY",
        FONT_MEDIUM, WHITE, 28, 20
    )

    draw_text(
        SCREEN, "FYT OFFICE // EXAM SEASON",
        FONT_SMALL, GREY, 30, 55
    )

    draw_text(
        SCREEN, f"POINT: {point}",
        FONT_MEDIUM, YELLOW, WIDTH - 190, 22
    )


def draw_dialogue_panel(question, answer):
    panel = pygame.Rect(35, 485, 710, 185)

    pygame.draw.rect(
        SCREEN, DARK_PANEL, panel, border_radius=8
    )

    pygame.draw.rect(
        SCREEN, PANEL_BORDER, panel, 2, border_radius=8
    )

    draw_text(
        SCREEN, "INCOMING PROFESSOR:",
        FONT_SMALL, GREEN, 55, 502
    )

    draw_wrapped_text(
        SCREEN,
        question,
        FONT_MEDIUM,
        WHITE,
        pygame.Rect(55, 532, 665, 55)
    )

    pygame.draw.line(
        SCREEN, (75, 83, 87),
        (55, 585), (720, 585), 2
    )

    draw_text(
        SCREEN, "RESPONSE:",
        FONT_SMALL, YELLOW, 55, 598
    )

    draw_wrapped_text(
        SCREEN,
        answer,
        FONT,
        (255, 145, 145) if is_anomaly else WHITE,
        pygame.Rect(55, 625, 665, 35),
        line_spacing=3
    )



# SCREEN DRAWING


def draw_question_screen():
    draw_office()
    draw_header()

    question_data = BABELA["questions"][question_index]

    draw_dialogue_panel(
        question_data["question"],
        current_answer()
    )

    draw_text(
        SCREEN,
        f"QUESTION {question_index + 1} / 3",
        FONT_MEDIUM,
        YELLOW,
        850,
        595,
        center=True
    )

    if question_index < 2:
        draw_text(
            SCREEN,
            "Press ENTER to continue",
            FONT_SMALL,
            WHITE,
            850,
            630,
            center=True
        )
    else:
        draw_text(
            SCREEN,
            "FINAL QUESTION",
            FONT_MEDIUM,
            RED,
            850,
            630,
            center=True
        )


def draw_continue_screen():
    draw_office()
    draw_header()

    panel = pygame.Rect(260, 500, 580, 145)

    pygame.draw.rect(
        SCREEN, DARK_PANEL, panel, border_radius=8
    )

    pygame.draw.rect(
        SCREEN, PANEL_BORDER, panel, 2, border_radius=8
    )

    draw_text(
        SCREEN,
        "DO YOU WANT TO ASK ANOTHER QUESTION?",
        FONT_MEDIUM,
        WHITE,
        WIDTH // 2,
        530,
        center=True
    )

    draw_text(
        SCREEN,
        "Y = YES, ASK ANOTHER QUESTION",
        FONT,
        GREEN,
        WIDTH // 2,
        575,
        center=True
    )

    draw_text(
        SCREEN,
        "N = NO, MAKE YOUR FINAL DECISION",
        FONT,
        YELLOW,
        WIDTH // 2,
        610,
        center=True
    )


def draw_decision_screen():
    draw_office()
    draw_header()

    panel = pygame.Rect(230, 500, 640, 150)

    pygame.draw.rect(
        SCREEN, DARK_PANEL, panel, border_radius=8
    )

    pygame.draw.rect(
        SCREEN, PANEL_BORDER, panel, 2, border_radius=8
    )

    draw_text(
        SCREEN,
        "FINAL DECISION",
        FONT_LARGE,
        WHITE,
        WIDTH // 2,
        530,
        center=True
    )

    draw_text(
        SCREEN,
        "O = OPEN THE DOOR",
        FONT_MEDIUM,
        GREEN,
        410,
        595,
        center=True
    )

    draw_text(
        SCREEN,
        "C = CLOSE THE DOOR",
        FONT_MEDIUM,
        RED,
        700,
        595,
        center=True
    )


def draw_ending_screen():
    draw_scene(closed=ending_closed)

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 145))
    SCREEN.blit(overlay, (0, 0))

    if ending_success:
        title_colour = GREEN
        title = "SHIFT SURVIVED"
    else:
        title_colour = RED
        title = "GAME OVER"

    draw_text(
        SCREEN,
        title,
        FONT_TITLE,
        title_colour,
        WIDTH // 2,
        190,
        center=True
    )

    y = 300

    for line in ending_message.split("\n"):
        draw_text(
            SCREEN,
            line,
            FONT,
            WHITE,
            WIDTH // 2,
            y,
            center=True
        )

        y += 42

    draw_text(
        SCREEN,
        f"FINAL POINTS: {point}",
        FONT_LARGE,
        YELLOW,
        WIDTH // 2,
        440,
        center=True
    )

    draw_text(
        SCREEN,
        "PRESS ENTER TO CONTINUE",
        FONT_MEDIUM,
        WHITE,
        WIDTH // 2,
        535,
        center=True
    )

    draw_text(
        SCREEN,
        "PRESS ESC TO QUIT",
        FONT_SMALL,
        GREY,
        WIDTH // 2,
        585,
        center=True
    )



# MAIN GAME LOOP


def main():
    global state

    # The main menu already handled the intro screen.
    start_game()

    running = True
    finished_round = False

    while running:
        CLOCK.tick(FPS)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                elif state == STATE_QUESTION:

                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):

                        if question_index < len(BABELA["questions"]) - 1:
                            state = STATE_CONTINUE
                        else:
                            state = STATE_DECISION

                elif state == STATE_CONTINUE:

                    if event.key == pygame.K_y:
                        ask_next_question()

                    elif event.key == pygame.K_n:
                        stop_asking()

                elif state == STATE_DECISION:

                    if event.key == pygame.K_o:
                        make_decision("O")

                    elif event.key == pygame.K_c:
                        make_decision("C")

                elif state == STATE_ENDING:

                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        finished_round = True
                        running = False

        if state == STATE_QUESTION:
            draw_question_screen()

        elif state == STATE_CONTINUE:
            draw_continue_screen()

        elif state == STATE_DECISION:
            draw_decision_screen()

        elif state == STATE_ENDING:
            draw_ending_screen()

        pygame.display.flip()

    # Stop Babela's music when leaving his round.
    stop_music()

    if finished_round and ending_success:
        return 0

    if finished_round:
        return 1

    return 2



# RUN STANDALONE OR FROM MAIN CAMPAIGN


if __name__ == "__main__":
    result = main()
    pygame.quit()
    sys.exit(result)
