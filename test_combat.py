
from combat import CombatDeck

deck = CombatDeck()

print("Initial deck:", deck.remaining())

result = deck.draw("Blue")

print("Blue attack:", result)
print("Remaining deck:", deck.remaining())

print("Combat available:", deck.can_fight())
