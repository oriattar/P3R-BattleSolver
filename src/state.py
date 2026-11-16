class State:
    def __init__(self, personas, party, enemies):
        self.personas = personas
        self.party = party
        self.enemies = enemies

    def __str__(self):
        lines = ["=== Personas ==="]
        lines += [str(p) for p in self.personas]

        lines.append("\n=== Party ===")
        for member_name, persona in self.party.items():
            lines.append(f"{member_name} -> {persona}")

        lines.append("\n=== Enemies ===")
        lines += [str(e) for e in self.enemies]
        return "\n".join(lines)
    