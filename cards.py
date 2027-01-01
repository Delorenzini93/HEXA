
from dataclasses import dataclass


@dataclass(frozen=True)
class Card:
    name: str
    directions: tuple[int, ...]


CARD_CONFIGURATIONS = {
    "A": (2, 6),
    "B": (6, 8),
    "C": (8, 4),
    "D": (4, 2),
    "E": (1, 3),
    "F": (3, 9),
    "G": (9, 7),
    "H": (7, 1),
    "I": (2, 3, 6),
    "J": (6, 8, 9),
    "K": (4, 7, 8),
    "L": (4, 1, 2),
    "M": (1, 2, 3),
    "N": (3, 6, 9),
    "O": (7, 8, 9),
    "P": (1, 4, 7),
    "Q": (1, 3, 7, 9),
    "R": (2, 4, 6, 8),
}


def create_deck():
    return [
        Card(name, directions)
        for name, directions in CARD_CONFIGURATIONS.items()
    ]


def print_deck():

    for card in create_deck():
        print(f"{card.name}: {card.directions}")


if __name__ == "__main__":
    print_deck()
