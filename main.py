
import pygame
import sys

from settings import *
from cards import create_deck
from card_renderer import draw_card

pygame.init()

screen = pygame.display.set_mode(
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

pygame.display.set_caption("HEXA")

clock = pygame.time.Clock()


def draw_gallery():

    deck = create_deck()

    columns = 6
    spacing = 15

    total_width = columns * 80 + (columns - 1) * spacing
    start_x = (WINDOW_WIDTH - total_width) // 2
    start_y = 240

    for index, card in enumerate(deck):

        row = index // columns
        col = index % columns

        x = start_x + col * (80 + spacing)
        y = start_y + row * (80 + spacing)

        draw_card(screen, card, x, y)


def main():

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

        screen.fill(BLACK)

        title_font = pygame.font.SysFont(
            "Arial", 36, bold=True
        )

        title = title_font.render(
            "HEXA", True, WHITE
        )

        screen.blit(
            title,
            (WINDOW_WIDTH // 2 - title.get_width() // 2, 130)
        )

        draw_gallery()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
