
from cards import create_deck


class Player:

    def __init__(self, name, color):

        self.name = name
        self.color = color
        self.hand = create_deck()

    def play_card(self, card):

        if card in self.hand:
            self.hand.remove(card)
            return card

        return None

    def has_cards(self):
        return len(self.hand) > 0
