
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

OPPOSITE_DIRECTIONS = {
    1: 9,
    2: 8,
    3: 7,
    4: 6,
    6: 4,
    7: 3,
    8: 2,
    9: 1,
}


class Board:

    def __init__(self):

        self.grid = [
            [None for _ in range(6)]
            for _ in range(6)
        ]

    def is_empty(self, row, col):
        return self.grid[row][col] is None

    def place_card(self, row, col, card, player):

        if not self.is_empty(row, col):
            return False

        self.grid[row][col] = {
            "card": card,
            "owner": player
        }

        return True

    def get_card(self, row, col):
        return self.grid[row][col]

    def resolve_direct_captures(self, row, col):

        attacking_cell = self.grid[row][col]

        if attacking_cell is None:
            return []

        attacking_card = attacking_cell["card"]
        attacking_player = attacking_cell["owner"]

        captured_positions = []

        for direction in attacking_card.directions:

            dx, dy = DIRECTION_OFFSETS[direction]

            target_row = row + dy
            target_col = col + dx

            if not (
                0 <= target_row < 6
                and 0 <= target_col < 6
            ):
                continue

            target_cell = self.grid[target_row][target_col]

            if target_cell is None:
                continue

            if target_cell["owner"] == attacking_player:
                continue

            target_card = target_cell["card"]

            opposite = OPPOSITE_DIRECTIONS[direction]

            if opposite not in target_card.directions:

                target_cell["owner"] = attacking_player

                captured_positions.append(
                    (target_row, target_col)
                )

        return captured_positions
