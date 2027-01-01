
from player import Player
from settings import BLUE, RED

blue = Player("Blue", BLUE)
red = Player("Red", RED)

print("Blue cards:", len(blue.hand))
print("Red cards:", len(red.hand))

card = blue.play_card(blue.hand[0])

print("Played:", card.name)
print("Blue remaining:", len(blue.hand))
