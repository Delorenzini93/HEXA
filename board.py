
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
