
from board import Board
from player import Player
from settings import BLUE, RED

board = Board()

blue = Player("Blue", BLUE)

card = blue.play_card(blue.hand[0])

success = board.place_card(0, 0, card, blue)

print("Placement successful:", success)
print("Occupied position:", board.get_card(0, 0))
print("Position (0, 1) empty:", board.is_empty(0, 1))
