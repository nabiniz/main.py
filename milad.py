# Mahmuda Ramisa - 21252787

"""THAT'S NOT MY PROFESSOR! — PROFESSOR MILAD KAMKAR"""
import os
import random
import sys
import pygame

# SETTINGS
pygame.init() # INITIALIZE ALL PYGAME MODULES
WIDTH, HEIGHT = 960, 720
FPS = 60
SCREEN = pygame.display.get_surface()
if SCREEN is None:
    SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("THAT'S NOT MY PROFESSOR! — Professor Milad")
CLOCK = pygame.time.Clock()

# Professor-specific full-scene images, matching the Ittisak image system.
ROOT = os.path.dirname(os.path.abspath(__file__))
ASSET_FOLDER = os.path.join(ROOT, "assets")
IMAGE_FOLDER = os.path.join(ASSET_FOLDER, "milad_pics")
SCENE_IMAGES = {}


def get_scene_image(scene_name):
    """Load and cache one of Milad's full-scene images."""
    if scene_name not in SCENE_IMAGES:
        image = None
        for extension in (".jpg", ".jpeg", ".png", ".webp"):
            image_path = os.path.join(IMAGE_FOLDER, scene_name + extension)
            if os.path.exists(image_path):
                image = pygame.image.load(image_path).convert()
                image = pygame.transform.scale(image, (WIDTH, HEIGHT))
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

    image_name = f"milad.{professor_type}.{scene_stage}"
    SCREEN.blit(get_scene_image(image_name), (0, 0))


# FONTS — all fonts are created in one place
def make_font(size, bold=False):
    return pygame.font.SysFont("Courier New", size, bold=bold)



FONT_SMALL = make_font(16)
FONT = make_font(20)
FONT_MEDIUM = make_font(26, bold=True)
FONT_LARGE = make_font(40, bold=True)
FONT_TITLE = make_font(50, bold=True)


# Colours
WHITE = (240, 239, 230)
BLACK = (10, 12, 15)
DARK_PANEL = (18, 22, 27)
PANEL_BORDER = (125, 133, 137)
GREEN = (105, 205, 145)
RED = (210, 65, 65)
GREY = (145, 151, 155)
YELLOW = (225, 195, 105)




# PROFESSOR MILAD — QUESTION BANKS

# The conversion questions and the two original professor questions
# are kept in separate banks. The randomizer chooses a bank equally.
MILAD = {
    "name": "PROFESSOR MILAD KAMKAR",
    "good_image": "assets/professors/milad_good.png",
    "bad_image": "assets/professors/milad_bad.png",
    "questions": [
        {"question": "Convert 1.25 g/cm^3 to lb/ft^3.", "good_answer": "78.0 lb/ft^3", "bad_answer": "12.5 lb/ft^3"},
        {"question": "Convert 850 kg/m^3 to lb/ft^3.", "good_answer": "53.05 lb/ft^3", "bad_answer": "0.85 lb/ft^3"},
        {"question": "Convert 45 mi/h to m/s.", "good_answer": "20.12 m/s", "bad_answer": "45 m/s"},
        {"question": "Convert 250 kPa to psi.", "good_answer": "36.26 psi", "bad_answer": "25 psi"},
    ],
}


PROFESSOR_QUESTIONS = [
    {
        "question": "I don't know where the extra questions are!",
        "good_answer": "It's in the textbook. Just look.",
        "bad_answer": "OH NO! I'll send you over 100 questions.",
    },
    {
        "question": "What's your gym routine?",
        "good_answer": "Instead of worrying about my gym routine, worry about your grades.",
        "bad_answer": "Oh yeah, sure! Here's my gym routine...",
    },
]



# QUESTION RANDOMIZER
# Shuffle-bag: questions are shuffled and are not repeated within their
# bank until that bank has been used up. Each bank has a 50% chance.
QUESTION_POOLS = {
    "conversions": MILAD["questions"][:],
    "professor_questions": PROFESSOR_QUESTIONS[:],
}
for question_pool in QUESTION_POOLS.values():
    random.shuffle(question_pool)


def get_next_question():
    bank_name = random.choice(list(QUESTION_POOLS.keys()))
    question_pool = QUESTION_POOLS[bank_name]


    # Refill only the selected bank when it runs out of questions.
    if not question_pool:
        if bank_name == "conversions":
            QUESTION_POOLS[bank_name] = MILAD["questions"][:]
        else:
            QUESTION_POOLS[bank_name] = PROFESSOR_QUESTIONS[:]
        random.shuffle(QUESTION_POOLS[bank_name])
        question_pool = QUESTION_POOLS[bank_name]


    return question_pool.pop()


STATE_HOME = "home"
STATE_QUESTION = "question"
STATE_CONTINUE = "continue"
STATE_DECISION = "decision"
STATE_ENDING = "ending"

state = STATE_HOME
point = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 0
is_anomaly = False
questions_asked = 0
background_level = 0
ending_message = ""
ending_success = False
ending_closed = False
current_question = None
professor_answer = ""



def start_game():
    """Start a fresh Milad encounter."""
    global state, point, is_anomaly, questions_asked
    global background_level, ending_message, ending_success, ending_closed
    global current_question, professor_answer


    # Keep the cumulative campaign points.
    is_anomaly = random.choice([True, False])
    questions_asked = 0
    background_level = 0
    ending_message = ""
    ending_success = False
    ending_closed = False
    current_question = get_next_question()
    professor_answer = current_answer()
    state = STATE_QUESTION




def current_answer():
    if current_question is None:
        return ""
    if is_anomaly:
        return current_question["bad_answer"]
    return current_question["good_answer"]




def ask_next_question():
    """Pick another question and make the anomaly scene darker."""
    global current_question, professor_answer, questions_asked
    global background_level, state


    current_question = get_next_question()
    professor_answer = current_answer()
    questions_asked += 1
    if is_anomaly:
        background_level = min(questions_asked, 2)
    state = STATE_QUESTION




def stop_asking():
    global state
    state = STATE_DECISION




def make_decision(choice):
    """O = open door; C = close door. A correct choice earns one point."""
    global point, state, ending_message, ending_success, ending_closed



    ending_closed = (choice == "C")
    correct = ((not is_anomaly and choice == "O") or (is_anomaly and choice == "C"))
    if correct:
        point += 1
        ending_success = True
        if is_anomaly:
            ending_message = "CORRECT! YOU CAUGHT THE ANOMALY.\nTHE OFFICE IS SAFE."
        else:
            ending_message = "CORRECT! YOU RECOGNIZED THE REAL PROFESSOR.\nWELCOME, PROFESSOR MILAD."
    else:
        ending_success = False
        if is_anomaly:
            ending_message = "WRONG! YOU LET THE ANOMALY INSIDE.\nTHE OFFICE HAS FALLEN."
        else:
            ending_message = "WRONG! YOU TURNED AWAY THE REAL PROFESSOR.\nTHE OFFICE HAS LOST ITS TRUST."
    state = STATE_ENDING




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



def draw_wrapped_text(surface, text, font, colour, rect, line_spacing=5):
    """Draw text within a rectangle, wrapping when it reaches the edge."""
    words = str(text).split()
    lines = []
    current_line = ""

    for word in words:
        test_line = word if not current_line else current_line + " " + word
        if font.size(test_line)[0] <= rect.width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)

    y = rect.y
    for line in lines:
        draw_text(surface, line, font, colour, rect.x, y)
        y += font.get_linesize() + line_spacing
    return y



def draw_button(surface, rect, label, enabled=True, accent=GREY):
    fill = (37, 43, 49) if enabled else (25, 28, 31)
    border = accent if enabled else (75, 78, 80)
    pygame.draw.rect(surface, fill, rect, border_radius=7)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=7)
    draw_text(surface, label, FONT_MEDIUM, WHITE if enabled else GREY, rect.centerx, rect.centery, center=True)




# DRAW THE OFFICE BACKGROUND

def draw_office():
    """Draw Milad's full-scene background image."""
    draw_scene(closed=False)


def draw_professor_portrait():
    """Milad is already included in the full-scene image."""
    pass




# SCREEN DRAWING

def draw_header():
    draw_text(SCREEN, "THAT'S NOT MY PROFESSOR!", FONT_MEDIUM, WHITE, 28, 20)
    draw_text(SCREEN, "UNIT CONVERSIONS // PROFESSOR MILAD", FONT_SMALL, GREY, 30, 55)
    draw_text(SCREEN, f"POINTS: {point}", FONT_MEDIUM, YELLOW, WIDTH - 190, 22)




def draw_home():
    SCREEN.fill((12, 15, 19))
    draw_text(SCREEN, "THAT'S NOT", FONT_TITLE, WHITE, WIDTH // 2, 190, center=True)
    draw_text(SCREEN, "MY PROFESSOR!", FONT_TITLE, RED, WIDTH // 2, 250, center=True)
    draw_text(SCREEN, "PROFESSOR MILAD KAMKAR", FONT, GREY, WIDTH // 2, 330, center=True)
    draw_button(SCREEN, pygame.Rect(390, 410, 320, 65), "PRESS ENTER TO START", accent=GREEN)
    draw_text(SCREEN, "Courier New // Unit Conversion Professor", FONT_SMALL, GREY, WIDTH // 2, 535, center=True)
    draw_text(SCREEN, "ESC TO QUIT", FONT_SMALL, GREY, WIDTH // 2, 580, center=True)




def draw_question_screen():
    draw_office()
    draw_header()
    draw_professor_portrait()
    question_data = current_question


    # Dialogue panel
    panel = pygame.Rect(35, 485, 710, 185)
    pygame.draw.rect(SCREEN, DARK_PANEL, panel, border_radius=8)
    pygame.draw.rect(SCREEN, PANEL_BORDER, panel, 2, border_radius=8)
    draw_text(SCREEN, "QUESTION:", FONT_SMALL, GREEN, 55, 502)
    draw_wrapped_text(SCREEN, question_data["question"], FONT_MEDIUM, WHITE, pygame.Rect(55, 532, 665, 55))
    pygame.draw.line(SCREEN, (75, 83, 87), (55, 585), (720, 585), 2)
    draw_text(SCREEN, "PROFESSOR'S ANSWER:", FONT_SMALL, YELLOW, 55, 598)
    draw_wrapped_text(SCREEN, professor_answer, FONT, (255, 145, 145) if is_anomaly else WHITE, pygame.Rect(55, 625, 665, 35), line_spacing=3)
    draw_text(SCREEN, f"QUESTION {questions_asked + 1} / 3", FONT_MEDIUM, YELLOW, 850, 595, center=True)
    if questions_asked < 2:
        draw_text(SCREEN, "Press ENTER to continue", FONT_SMALL, WHITE, 850, 630, center=True)
    else:
        draw_text(SCREEN, "FINAL QUESTION", FONT_MEDIUM, RED, 850, 630, center=True)




def draw_continue_screen():
    draw_office()
    draw_header()
    draw_professor_portrait()
    panel = pygame.Rect(260, 500, 580, 145)
    pygame.draw.rect(SCREEN, DARK_PANEL, panel, border_radius=8)
    pygame.draw.rect(SCREEN, PANEL_BORDER, panel, 2, border_radius=8)
    draw_text(SCREEN, "DO YOU WANT TO ASK ANOTHER QUESTION?", FONT_MEDIUM, WHITE, WIDTH // 2, 530, center=True)
    draw_text(SCREEN, "Y = YES, ASK ANOTHER QUESTION", FONT, GREEN, WIDTH // 2, 575, center=True)
    draw_text(SCREEN, "N = NO, MAKE YOUR FINAL DECISION", FONT, YELLOW, WIDTH // 2, 610, center=True)




def draw_decision_screen():
    draw_office()
    draw_header()
    draw_professor_portrait()
    panel = pygame.Rect(230, 500, 640, 150)
    pygame.draw.rect(SCREEN, DARK_PANEL, panel, border_radius=8)
    pygame.draw.rect(SCREEN, PANEL_BORDER, panel, 2, border_radius=8)
    draw_text(SCREEN, "FINAL DECISION", FONT_LARGE, WHITE, WIDTH // 2, 530, center=True)
    draw_text(SCREEN, "O = OPEN / ACCEPT", FONT_MEDIUM, GREEN, 410, 595, center=True)
    draw_text(SCREEN, "C = CLOSE / REJECT", FONT_MEDIUM, RED, 700, 595, center=True)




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

    draw_text(SCREEN, title, FONT_TITLE, title_colour, WIDTH // 2, 190, center=True)
    y = 300
    for message_line in ending_message.split("\n"):
        draw_text(SCREEN, message_line, FONT, WHITE, WIDTH // 2, y, center=True)
        y += 42
    draw_text(SCREEN, f"FINAL POINTS: {point}", FONT_LARGE, YELLOW, WIDTH // 2, 440, center=True)
    draw_text(SCREEN, "PRESS ENTER TO CONTINUE", FONT_MEDIUM, WHITE, WIDTH // 2, 535, center=True)
    draw_text(SCREEN, "PRESS ESC TO QUIT", FONT_SMALL, GREY, WIDTH // 2, 585, center=True)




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
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif state == STATE_QUESTION:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if questions_asked < 2:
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
    if finished_round and ending_success:
        return 0
    if finished_round:
        return 1
    return 2


if __name__ == "__main__":
    result = main()
    pygame.quit()
    sys.exit(result)
