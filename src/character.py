
FIRST_PERSONA = 0
class Character:
    def __init__(self, name, personas,normal_attack):
        self.name = name
        self.personas = personas
        self.equipped_persona = personas[FIRST_PERSONA]
        self.normal_attack = normal_attack

    def get_equipped_persona(self):
        return self.equipped_persona

    def get_agility(self):
        return self.equipped_persona.get_agility()

    def get_normal_attack(self):
        return self.normal_attack

    #string representation of the character
    def __str__(self):
        lines = [f"{self.name}  (Normal Attack: {self.normal_attack.element})"]
        for persona in self.personas:
            marker = "* " if persona is self.equipped_persona else "  "
            # indent every line of the persona's own string under the character
            lines += ["  " + marker + line if i == 0 else "    " + line
                      for i, line in enumerate(str(persona).split("\n"))]
        return "\n".join(lines)