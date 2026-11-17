class State:
    def __init__(self, protagonist, party, enemies):
        self.protagonist = protagonist
        self.party = party
        self.enemies = enemies

    def __str__(self):
        lines = ["=== Protagonist ===  (* = equipped persona)"]
        lines.append(str(self.protagonist))

        lines.append("\n=== Party ===")
        lines += [str(character) for character in self.party.values()]

        lines.append("\n=== Enemies ===")
        lines += [str(e) for e in self.enemies]
        return "\n".join(lines)
    