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

    def resolve_secondary_captures(self, row, col, player):

        card = self.grid[row][col]["card"]
        captured = []

        for direction in card.directions:

            dx, dy = DIRECTION_OFFSETS[direction]

            target_row = row + dy
            target_col = col + dx

            if not (
                0 <= target_row < 6
                and 0 <= target_col < 6
            ):
                continue

            target = self.grid[target_row][target_col]

            if target is None:
                continue

            if target["owner"] == player:
                continue

            target["owner"] = player
            captured.append((target_row, target_col))

        return captured

    def resolve_placement(self, row, col, combat_deck):

        attacking_cell = self.grid[row][col]

        if attacking_cell is None:
            return []

        attacking_card = attacking_cell["card"]
        attacking_player = attacking_cell["owner"]

        events = []

        for direction in attacking_card.directions:

            dx, dy = DIRECTION_OFFSETS[direction]

            target_row = row + dy
            target_col = col + dx

            if not (
                0 <= target_row < 6
                and 0 <= target_col < 6
            ):
                continue

            target = self.grid[target_row][target_col]

            if target is None or target["owner"] == attacking_player:
                continue

            target_card = target["card"]

            opposite = OPPOSITE_DIRECTIONS[direction]

            if opposite not in target_card.directions:

                target["owner"] = attacking_player

                events.append(
                    ("direct", (target_row, target_col))
                )

            else:

                won = combat_deck.draw(attacking_player.name)

                if won is None:
                    continue

                if won:

                    target["owner"] = attacking_player

                    events.append(
                        ("combat_win", (target_row, target_col))
                    )

                    secondary = self.resolve_secondary_captures(
                        target_row,
                        target_col,
                        attacking_player
                    )

                    for position in secondary:
                        events.append(
                            ("secondary", position)
                        )

                else:

                    events.append(
                        ("combat_loss", (target_row, target_col))
                    )

        return events

