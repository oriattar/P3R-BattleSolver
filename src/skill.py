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

    def get_element(self):
        return self.element
    
    def __str__(self):
        return f"{self.name} ({self.element}, {self.targeting}, {self.cost} SP)"

    def is_damaging(self):
        return self.element in utils.ELEMENTS

    def apply_skill(self, target):

        #not implamented yet. irrelevant for now, just return for non-damaging skills. purpose is to hit weakness,
        if not self.is_damaging():
            return
        
        if self.is_single_target():
            if isinstance(target, Shadow):
                target.hit_enemy(self.element)
            else:
                raise TypeError("Target must be a Shadow instance for single-target skills")
        elif self.is_aoe():
            if isinstance(target, list):
                for t in target:
                    if isinstance(t, Shadow):
                        t.hit_enemy(self.element)
                    else:
                        raise TypeError("All targets must be Shadow instances for AOE skills")
            else:
                raise TypeError("Target must be a list of Shadow instances for AOE skills")