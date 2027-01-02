
import pygame
import sys
import random
import math

from combat import CombatDeck
from settings import *
from cards import create_deck
from player import Player
from board import Board, DIRECTION_OFFSETS, OPPOSITE_DIRECTIONS
from card_renderer import draw_card

pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode(
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

title_background = pygame.image.load(
    "assets/backgrounds/title.png"
).convert()

title_background = pygame.transform.scale(
    title_background,
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

game_background = pygame.image.load(
    "assets/backgrounds/game.png"
).convert()

game_background = pygame.transform.scale(
    game_background,
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

subtitle_font = pygame.font.SysFont("Steelfish", 48)

panel_title_font = pygame.font.SysFont("Steelfish", 24)

ui_font = pygame.font.Font(
    "assets/fonts/IBMPlexSans-Medium.ttf", 18
)

small_ui_font = pygame.font.Font(
    "assets/fonts/IBMPlexSans-Medium.ttf", 15
)

gameover_title_font = pygame.font.SysFont("Steelfish", 96)

gameover_score_font = pygame.font.Font(
    "assets/fonts/IBMPlexSans-Medium.ttf", 45
)

gameover_info_font = pygame.font.Font(
    "assets/fonts/IBMPlexSans-Medium.ttf", 20
)

restart_font = pygame.font.Font(
    "assets/fonts/IBMPlexSans-Medium.ttf", 18
)

prompt_font = pygame.font.Font(
    "assets/fonts/IBMPlexSans-Medium.ttf",
    18
)

place_sound = pygame.mixer.Sound("assets/sounds/place.wav")
capture_sound = pygame.mixer.Sound("assets/sounds/capture.wav")
combat_win_sound = pygame.mixer.Sound("assets/sounds/combat_win.wav")
combat_loss_sound = pygame.mixer.Sound("assets/sounds/combat_loss.wav")
#pygame.mixer.music.load("assets/sounds/hexa_theme.wav")
pygame.mixer.music.set_volume(0.25)

place_sound.set_volume(0.5)
capture_sound.set_volume(0.6)
combat_win_sound.set_volume(0.7)
combat_loss_sound.set_volume(0.6)

pygame.display.set_caption("HEXA")
clock = pygame.time.Clock()

blue = Player("Blue", BLUE)
red = Player("Red", RED)

players = [blue, red]
current_player_index = random.randint(0, 1)

print(
    f"Coin toss: {players[current_player_index].name} starts!"
)

board = Board()
combat_deck = CombatDeck()
selected_card = None
game_over = False
game_started = False
event_log = []
capture_effects = []
placement_effects = []

def draw_board():

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):

            x = BOARD_X + col * CELL_SIZE
            y = BOARD_Y + row * CELL_SIZE

            rect = pygame.Rect(
                x, y, CELL_SIZE, CELL_SIZE
            )

            pygame.draw.rect(screen, (65, 95, 115), rect, 1)

            cell = board.get_card(row, col)

            if cell:
                card = cell["card"]
                owner = cell["owner"]

                pygame.draw.rect(
                    screen, owner.color, rect.inflate(-8, -8)
                )

                draw_card(
                    screen,
                    card,
                    x + 10,
                    y + 10
                )

def draw_hand():

    player = players[current_player_index]

    card_width = CARD_WIDTH
    spacing = HAND_SPACING

    total_width = (
        len(player.hand) * card_width
        + (len(player.hand) - 1) * spacing
    )

    start_x = (WINDOW_WIDTH - total_width) // 2

    for index, card in enumerate(player.hand):

        x = start_x + index * (card_width + spacing)
        y = HAND_Y

        is_selected = card == selected_card

        if is_selected:

            glow = pygame.Surface(
                (card_width + 12, card_width + 12),
                pygame.SRCALPHA
            )

            glow.fill((*player.color, 65))

            screen.blit(
                glow,
                (x - 6, y - 6)
            )

            pygame.draw.rect(
                screen,
                WHITE,
                (x - 3, y - 3, card_width + 6, card_width + 6),
                2
            )

        draw_card(
            screen,
            card,
            x,
            y,
            size=card_width,
            color=player.color
        )

def get_attack_preview(row, col, card, player):

    preview = []

    for direction in card.directions:

        dx, dy = DIRECTION_OFFSETS[direction]

        target_row = row + dy
        target_col = col + dx

        if not (0 <= target_row < BOARD_SIZE and
                0 <= target_col < BOARD_SIZE):
            continue

        target = board.get_card(target_row, target_col)

        if target is None or target["owner"] == player:
            continue

        target_card = target["card"]

        opposite = OPPOSITE_DIRECTIONS[direction]

        if opposite in target_card.directions:
            preview.append((target_row, target_col, "combat"))
        else:
            preview.append((target_row, target_col, "direct"))

    return preview

def draw_preview():

    if selected_card is None:
        return

    mouse_x, mouse_y = pygame.mouse.get_pos()

    col = (mouse_x - BOARD_X) // CELL_SIZE
    row = (mouse_y - BOARD_Y) // CELL_SIZE

    size = CELL_SIZE

    if (0 <= row < BOARD_SIZE and
            0 <= col < BOARD_SIZE):

        x = BOARD_X + col * CELL_SIZE
        y = BOARD_Y + row * CELL_SIZE

        if board.is_empty(row, col):

            player = players[current_player_index]

            preview = get_attack_preview(
                row, col, selected_card, player
            )

            for target_row, target_col, attack_type in preview:

                target_x = BOARD_X + target_col * CELL_SIZE
                target_y = BOARD_Y + target_row * CELL_SIZE

                if attack_type == "direct":
                    color = player.color
                else:
                    color = WHITE

                pygame.draw.rect(
                    screen,
                    color,
                    (target_x, target_y, CELL_SIZE, CELL_SIZE),
                    4
                )

        else:

            pygame.draw.rect(
                screen,
                RED,
                (x, y, size, size),
                4
            )

    else:

        x = mouse_x - size // 2
        y = mouse_y - size // 2

    draw_card(
        screen,
        selected_card,
        x,
        y,
        size=size,
        color=players[current_player_index].color
    )

def draw_combat_status():

    counts = combat_deck.remaining()

    title_font = panel_title_font
    count_font = ui_font

    title = title_font.render(
        "COMBAT DECK", True, WHITE
    )

    blue_text = count_font.render(
        f"BLUE: {counts['Blue']}", True, BLUE
    )

    red_text = count_font.render(
        f"RED: {counts['Red']}", True, RED
    )

    screen.blit(title, (50, 40))
    screen.blit(blue_text, (50, 75))
    screen.blit(red_text, (50, 100))

def draw_score():

    blue_score = 0
    red_score = 0

    for row in board.grid:
        for cell in row:

            if cell is None:
                continue

            if cell["owner"] == blue:
                blue_score += 1
            else:
                red_score += 1

    title_font = panel_title_font
    score_font = ui_font

    title = title_font.render(
        "TERRITORY", True, WHITE
    )

    blue_text = score_font.render(
        f"BLUE: {blue_score}", True, BLUE
    )

    red_text = score_font.render(
        f"RED: {red_score}", True, RED
    )

    screen.blit(title, (800, 350))
    screen.blit(blue_text, (800, 385))
    screen.blit(red_text, (800, 415))

def draw_player_status():

    title_font = panel_title_font
    text_font = small_ui_font

    for index, player in enumerate(players):

        y = 500 + index * 75

        is_active = index == current_player_index

        color = player.color if is_active else GRAY

        title = title_font.render(
            player.name.upper(), True, color
        )

        cards = text_font.render(
            f"Cards remaining: {len(player.hand)}",
            True, WHITE
        )

        status = "YOUR TURN" if is_active else "WAITING"

        turn = text_font.render(
            status, True, color
        )

        if is_active:

            pulse = 4 + math.sin(
                pygame.time.get_ticks() * 0.005
            ) * 1.5

            pygame.draw.circle(
                screen,
                player.color,
                (38, y + 10),
                int(pulse)
            )

        screen.blit(title, (50, y))
        screen.blit(cards, (50, y + 25))
        screen.blit(turn, (50, y + 47))

def draw_event_log():

    title_font = panel_title_font
    text_font = small_ui_font

    title = title_font.render(
        "LAST TURN", True, WHITE
    )

    screen.blit(title, (800, 150))

    for index, message in enumerate(event_log):

        text = text_font.render(
            message, True, GRAY
        )

        screen.blit(
            text,
            (800, 180 + index * 25)
        )

def draw_text_glow(surface, text_surface, center, color, radius=20):

    width, height = text_surface.get_size()

    glow_surface = pygame.Surface(
        (width + radius * 2, height + radius * 2),
        pygame.SRCALPHA
    )

    glow_text = text_surface.copy()

    glow_text.fill(
        (*color, 255),
        special_flags=pygame.BLEND_RGB_MULT
    )

    glow_text.set_alpha(35)

    for x in range(-radius, radius + 1, 2):
        for y in range(-radius, radius + 1, 2):

            if x * x + y * y <= radius * radius:

                glow_surface.blit(
                    glow_text,
                    (radius + x, radius + y)
                )

    small_size = (
        max(1, glow_surface.get_width() // 4),
        max(1, glow_surface.get_height() // 4)
    )

    glow_surface = pygame.transform.smoothscale(
        glow_surface,
        small_size
    )

    glow_surface = pygame.transform.smoothscale(
        glow_surface,
        (width + radius * 2, height + radius * 2)
    )

    glow_rect = glow_surface.get_rect(center=center)
    surface.blit(glow_surface, glow_rect)

    text_rect = text_surface.get_rect(center=center)
    surface.blit(text_surface, text_rect)

def draw_game_over():

    blue_score = 0
    red_score = 0

    for row in board.grid:
        for cell in row:
            if cell is not None:
                if cell["owner"] == blue:
                    blue_score += 1
                else:
                    red_score += 1

    overlay = pygame.Surface(
        (WINDOW_WIDTH, WINDOW_HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 190))
    screen.blit(overlay, (0, 0))

    title_font = gameover_title_font
    score_font = gameover_score_font
    info_font = gameover_info_font

    if blue_score > red_score:
        result = "BLUE WINS!"
        result_color = BLUE
    elif red_score > blue_score:
        result = "RED WINS!"
        result_color = RED
    else:
        result = "DRAW!"
        result_color = WHITE

    title = title_font.render(
        result, True, result_color
    )

    score = score_font.render(
        f"{blue_score} - {red_score}", True, WHITE
    )

    info = info_font.render(
        "GAME OVER", True, GRAY
    )

    restart_text = restart_font.render(
        "PRESS R TO RESTART", True, WHITE
    )

    screen.blit(
        restart_text,
        restart_text.get_rect(
            center=(WINDOW_WIDTH // 2, 550)
        )
    )

    draw_text_glow(
        screen,
        title,
        (WINDOW_WIDTH // 2, 330),
        result_color,
        radius=5
    )

    draw_text_glow(
        screen,
        score,
        (WINDOW_WIDTH // 2, 400),
        (100, 200, 255),
        radius=3
    )

    screen.blit(
        info,
        info.get_rect(center=(WINDOW_WIDTH // 2, 460))
    )

def start_game():

    global blue, red
    global players, current_player_index
    global board, combat_deck
    global selected_card, game_over
    global selected_card, game_over, event_log
    global placement_effects

    blue = Player("Blue", BLUE)
    red = Player("Red", RED)

    players = [blue, red]

    current_player_index = random.randint(0, 1)

    board = Board()
    combat_deck = CombatDeck()

    selected_card = None
    game_over = False
    event_log = []
    capture_effects = []
    placement_effects = []

    print(
        f"New game! {players[current_player_index].name} starts!"
    )

    #pygame.mixer.music.play(-1)

def handle_click(pos):

    global selected_card, current_player_index, game_over, capture_effects, placement_effects

    if game_over:
        return

    player = players[current_player_index]

    card_width = CARD_WIDTH
    spacing = HAND_SPACING

    total_width = (
        len(player.hand) * card_width
        + (len(player.hand) - 1) * spacing
    )

    start_x = (WINDOW_WIDTH - total_width) // 2

    for index, card in enumerate(player.hand):

        x = start_x + index * (card_width + spacing)
        y = HAND_Y

        rect = pygame.Rect(
            x, y, card_width, card_width
        )

        if rect.collidepoint(pos):
            selected_card = card
            return

    if selected_card:

        mouse_x, mouse_y = pos

        col = (mouse_x - BOARD_X) // CELL_SIZE
        row = (mouse_y - BOARD_Y) // CELL_SIZE

        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:

            if board.is_empty(row, col):

                player.play_card(selected_card)

                board.place_card(
                    row, col, selected_card, player
                )

                place_sound.play()

                placement_effects.append(
                    (row, col, player.color, pygame.time.get_ticks())
                )

                events = board.resolve_placement(
                    row, col, combat_deck
                )

                global event_log

                event_log = []

                for event_type, position in events:

                    row, col = position
                    message = f"{player.name}: "

                    if event_type == "direct":
                        message += f"Direct capture at ({row + 1}, {col + 1})"

                    elif event_type == "combat_win":
                        message += f"Won combat at ({row + 1}, {col + 1})"

                    elif event_type == "combat_loss":
                        message += f"Lost combat at ({row + 1}, {col + 1})"

                    elif event_type == "secondary":
                        message += f"Secondary capture at ({row + 1}, {col + 1})"

                    event_log.append(message)
                    if event_type in ("direct", "secondary"):
                        capture_sound.play()

                    elif event_type == "combat_win":
                        combat_win_sound.play()

                    elif event_type == "combat_loss":
                        combat_loss_sound.play()
                    if event_type in ("direct", "combat_win", "secondary"):
                        capture_effects.append(
                            (row, col, player.color, pygame.time.get_ticks())
                        )

                selected_card = None

                board_full = all(
                    cell is not None
                    for row in board.grid
                    for cell in row
                )

                if board_full:
                    game_over = True
                else:
                    current_player_index = (
                        1 - current_player_index
                    )

def draw_title_screen():

    screen.blit(title_background, (0, 0))

    subtitle = subtitle_font.render(
        "TWO PLAYER STRATEGY GAME",
        True,
        WHITE
    )

    pulse = (math.sin(pygame.time.get_ticks() * 0.003) + 1) / 2

    prompt = prompt_font.render(
        "PRESS ENTER TO START",
        True,
        WHITE
    )

    prompt.set_alpha(int(100 + pulse * 155))

    screen.blit(
        subtitle,
        subtitle.get_rect(center=(WINDOW_WIDTH // 2, 680))
    )

    screen.blit(
        prompt,
        prompt.get_rect(center=(WINDOW_WIDTH // 2, 730))
    )

def draw_capture_effects():

    current_time = pygame.time.get_ticks()

    active_effects = []

    for row, col, color, start_time in capture_effects:

        elapsed = current_time - start_time

        if elapsed < 300:

            alpha = int(255 * (1 - elapsed / 300))

            overlay = pygame.Surface(
                (CELL_SIZE, CELL_SIZE),
                pygame.SRCALPHA
            )

            overlay.fill((*color, alpha))

            x = BOARD_X + col * CELL_SIZE
            y = BOARD_Y + row * CELL_SIZE

            screen.blit(overlay, (x, y))

            active_effects.append(
                (row, col, color, start_time)
            )

    capture_effects[:] = active_effects

def draw_placement_effects():

    current_time = pygame.time.get_ticks()

    active_effects = []

    for row, col, color, start_time in placement_effects:

        elapsed = current_time - start_time

        if elapsed < 250:

            alpha = int(100 * (elapsed / 250))

            glow = pygame.Surface(
                (CELL_SIZE, CELL_SIZE),
                pygame.SRCALPHA
            )

            glow.fill((*color, alpha))

            x = BOARD_X + col * CELL_SIZE
            y = BOARD_Y + row * CELL_SIZE

            screen.blit(glow, (x, y))

            active_effects.append(
                (row, col, color, start_time)
            )

    placement_effects[:] = active_effects

def main():
    global game_started
    global selected_card

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_RETURN and not game_started:
                    start_game()
                    game_started = True

                elif event.key == pygame.K_r and game_over:
                    start_game()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and game_started and not game_over:
                    handle_click(event.pos)

        screen.fill(BLACK)

        if not game_started:
            draw_title_screen()

        else:
            screen.blit(game_background, (0, 0))

            draw_board()
            draw_capture_effects()
            draw_placement_effects()
            draw_hand()
            draw_preview()
            draw_combat_status()
            draw_event_log()
            draw_score()
            draw_player_status()

            if game_over:
                draw_game_over()

        pygame.display.flip()

        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
