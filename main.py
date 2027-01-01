
import pygame
import sys
import random

from combat import CombatDeck
from settings import *
from cards import create_deck
from player import Player
from board import Board
from card_renderer import draw_card

pygame.init()

screen = pygame.display.set_mode(
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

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
event_log = []

def draw_board():

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):

            x = BOARD_X + col * CELL_SIZE
            y = BOARD_Y + row * CELL_SIZE

            rect = pygame.Rect(
                x, y, CELL_SIZE, CELL_SIZE
            )

            pygame.draw.rect(screen, GRAY, rect, 1)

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
            pygame.draw.rect(
                screen, WHITE,
                (x - 3, y - 3, card_width + 6, card_width + 6), 2
            )

        draw_card(
            screen,
            card,
            x,
            y,
            size=card_width,
            color=player.color
        )

def draw_preview():

    if selected_card is None:
        return

    mouse_x, mouse_y = pygame.mouse.get_pos()

    size = CELL_SIZE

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

    title_font = pygame.font.SysFont("Arial", 20, bold=True)
    count_font = pygame.font.SysFont("Arial", 18)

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

    title_font = pygame.font.SysFont("Arial", 20, bold=True)
    score_font = pygame.font.SysFont("Arial", 18, bold=True)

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

    title_font = pygame.font.SysFont("Arial", 20, bold=True)
    text_font = pygame.font.SysFont("Arial", 18)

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

        screen.blit(title, (50, y))
        screen.blit(cards, (50, y + 25))
        screen.blit(turn, (50, y + 47))

def draw_event_log():

    title_font = pygame.font.SysFont("Arial", 18, bold=True)
    text_font = pygame.font.SysFont("Arial", 15)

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

    title_font = pygame.font.SysFont("Arial", 48, bold=True)
    score_font = pygame.font.SysFont("Arial", 30, bold=True)
    info_font = pygame.font.SysFont("Arial", 20)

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

    screen.blit(
        title,
        title.get_rect(center=(WINDOW_WIDTH // 2, 330))
    )

    screen.blit(
        score,
        score.get_rect(center=(WINDOW_WIDTH // 2, 400))
    )

    screen.blit(
        info,
        info.get_rect(center=(WINDOW_WIDTH // 2, 460))
    )

def restart_game():

    global blue, red
    global players, current_player_index
    global board, combat_deck
    global selected_card, game_over

    blue = Player("Blue", BLUE)
    red = Player("Red", RED)

    players = [blue, red]

    current_player_index = random.randint(0, 1)

    board = Board()
    combat_deck = CombatDeck()

    selected_card = None
    game_over = False

    print(
        f"New game! {players[current_player_index].name} starts!"
    )

def handle_click(pos):

    global selected_card, current_player_index, game_over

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


def main():

    global selected_card

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and game_over:
                    restart_game()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    handle_click(event.pos)

        screen.fill(BLACK)

        draw_board()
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
