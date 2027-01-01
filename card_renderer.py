
import pygame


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


def draw_card(surface, card, x, y, size=80, color=(240, 240, 240)):

    rect = pygame.Rect(x, y, size, size)

    pygame.draw.rect(surface, (25, 25, 25), rect)
    pygame.draw.rect(surface, color, rect, 2)

    center = (x + size // 2, y + size // 2)

    font = pygame.font.SysFont("Arial", max(12, size // 6), bold=True)
    label = font.render(card.name, True, color)

    surface.blit(label, (x + 4, y + 3))

    for direction in card.directions:

        dx, dy = DIRECTION_OFFSETS[direction]

        start = (
            center[0] + dx * size * 0.08,
            center[1] + dy * size * 0.08
        )

        end = (
            center[0] + dx * size * 0.32,
            center[1] + dy * size * 0.32
        )

        pygame.draw.line(surface, color, start, end, 3)

        # Arrowhead
        arrow_size = size * 0.09

        tip = pygame.Vector2(end)
        direction_vector = pygame.Vector2(dx, dy).normalize()

        perpendicular = pygame.Vector2(
            -direction_vector.y,
            direction_vector.x
        )

        base = tip - direction_vector * arrow_size

        points = [
            tip,
            base + perpendicular * arrow_size * 0.55,
            base - perpendicular * arrow_size * 0.55
        ]

        pygame.draw.polygon(surface, color, points)

    pygame.draw.circle(surface, color, center, max(2, size // 25))
