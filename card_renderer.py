
import pygame


CARD_SIZE = 80

CARD_BACKGROUND = (25, 25, 25)
CARD_BORDER = (180, 180, 180)
ARROW_COLOR = (240, 240, 240)
TEXT_COLOR = (240, 240, 240)

DIRECTION_OFFSETS = {
    1: (-1, -1),
    2: (0, -1),
    3: (1, -1),
    4: (-1, 0),
    6: (1, 0),
    7: (-1, 1),
    8: (0, 1),
    9: (1, 1),
}


def draw_card(surface, card, x, y):

    rect = pygame.Rect(x, y, CARD_SIZE, CARD_SIZE)

    pygame.draw.rect(
        surface, CARD_BACKGROUND, rect
    )

    pygame.draw.rect(
        surface, CARD_BORDER, rect, 2
    )

    center = (x + CARD_SIZE // 2, y + CARD_SIZE // 2)

    font = pygame.font.SysFont("Arial", 16, bold=True)
    label = font.render(card.name, True, TEXT_COLOR)

    surface.blit(label, (x + 6, y + 5))

    for direction in card.directions:

        dx, dy = DIRECTION_OFFSETS[direction]

        start = (
            center[0] + dx * 5,
            center[1] + dy * 5
        )

        end = (
            center[0] + dx * 27,
            center[1] + dy * 27
        )

        pygame.draw.line(
            surface, ARROW_COLOR, start, end, 3
        )

        # Arrowhead
        pygame.draw.circle(
            surface, ARROW_COLOR, end, 4
        )

    pygame.draw.circle(
        surface, ARROW_COLOR, center, 3
    )
