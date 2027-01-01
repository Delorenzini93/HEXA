
import random


class CombatDeck:

    def __init__(self):
        self.cards = []
        self.reset()

    def reset(self):
        self.cards = ["Blue"] * 18 + ["Red"] * 18
        random.shuffle(self.cards)

    def remaining(self):
        return {
            "Blue": self.cards.count("Blue"),
            "Red": self.cards.count("Red")
        }

    def can_fight(self):
        counts = self.remaining()
        return counts["Blue"] > 0 and counts["Red"] > 0

    def draw(self, attacker_color):

        if not self.can_fight():
            return None

        result = self.cards.pop()

        attacker_wins = result == attacker_color

        # Reshuffle if either color has reached zero
        if not self.can_fight():
            self.reset()

        return attacker_wins
