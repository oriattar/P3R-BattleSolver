from math import e

import utils
from shadow import Shadow

NAME = 0
ELEMENT = 1
TARGETING = 2
COST = 1

class Skill:

    def __init__(self, name,element,targeting,cost):
        self.name = name
        self.element = element
        self.targeting = targeting
        self.cost = cost

    def is_single_target(self):
        return self.targeting == "1 foe"

    def is_aoe(self):
        return self.targeting == "All foes"

    def get_cost(self):
        return self.cost

    def get_name(self):
        return self.name

    def get_element(self):
        return self.element

    def is_damaging(self):
        return self.element in utils.ELEMENTS

    def __eq__(self, other):
        if not isinstance(other, Skill):
            return False
        return (self.name == other.name and
                self.element == other.element and
                self.targeting == other.targeting and
                self.cost == other.cost)

    def __hash__(self):
        return hash((self.name, self.element, self.targeting, self.cost))

    def __str__(self):
        return f"{self.name} ({self.element}, {self.targeting}, {self.cost} SP)"