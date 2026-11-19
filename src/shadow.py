from math import e
from re import S
import random

class Shadow:

    def __init__(self, en_name, resistances,agility):
        self.name = en_name
        self.resistances = resistances
        self.weaknesses = [element for element, code in self.resistances.items() if code == "Weak"]
        self.down = False
        self.agility = agility

    def clone(self):
        res = Shadow(self.name, self.resistances, self.agility)
        res.down = self.down
        return res

    def get_agility(self):
        return self.agility

    def is_weak_to(self, element):
        return element in self.weaknesses

    def is_down(self):
        return self.down
    
    def hit_enemy(self, element):
        if self.is_weak_to(element):
            self.down = True

    # Mimic shadow's behavior in taking a turn, not actually relevant to the puzzle solving.
    def take_turn(self, state):
        targets = list(state.party.keys()) + [state.protagonist.name]
        target = random.choice(targets)
        state.push_back_to_turn_order(self)

        return [("Shadow: " + self.name + " attacks " + target + ".\n",state,0)]
    
    def __str__(self):
            status = "DOWN" if self.down else "standing"
            lines = [f"{self.name}  [{status}]"]
    
            # Group elements by resistance type, skipping "Normal"
            groups = {}
            for element, res in self.resistances.items():
                if res != "Normal":
                    groups.setdefault(res, []).append(element)
    
            if groups:
                for res, elements in groups.items():
                    lines.append(f"  {res}: {', '.join(elements)}")
            else:
                lines.append("  No resistances or weaknesses")
            return "\n".join(lines)