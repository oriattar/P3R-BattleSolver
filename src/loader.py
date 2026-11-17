from character import Character
from persona import Persona
from skill import Skill
from shadow import Shadow
from state import State

PROTAGONIST_NAME = "Makoto"
PartyBasicAttackDict = {
    "Makoto": Skill("Normal Attack", "Slash", "1 foe", 0),
    "Yukari": Skill("Normal Attack", "Pierce", "1 foe", 0),
    "Junpei": Skill("Normal Attack", "Slash", "1 foe", 0),
    "Mitsuru": Skill("Normal Attack", "Pierce", "1 foe", 0),
    "Akihiko": Skill("Normal Attack", "Strike", "1 foe", 0),
    "Aigis": Skill("Normal Attack", "Pierce", "1 foe", 0),
    "Koromaru": Skill("Normal Attack", "Slash", "1 foe", 0),
    "Ken": Skill("Normal Attack", "Pierce", "1 foe", 0),
    "Shinjiro": Skill("Normal Attack", "Slash", "1 foe", 0)
}

Adv = {
    1: "SEES advantage",
    0: "None",
    -1: "Shadow advantage"
}

class Loader:

    def __init__(self,parser):
        self.parser = parser
        self.input_data = self.parser._parseInput()
    
    def load_protagonist(self):
        personas = []

        for persona in self.input_data["personas"]:
            p = Persona(persona["name"],
                        persona["stats"],
                        self.load_skills(persona["skills"]))
            personas.append(p)
        protagonist = Character(PROTAGONIST_NAME, personas, PartyBasicAttackDict[PROTAGONIST_NAME])

        return protagonist

    def load_skills(self,skill_list):
        skills = []
        for skill in skill_list:
            skill_data = self.parser.get_skill_by_name(skill)
            s = Skill(skill_data["name"], skill_data["element"], skill_data["targeting"], skill_data["cost"])
            skills.append(s)
        return skills

    def load_party(self):
        party = {}
        for member in self.input_data["party"]:
            if member["name"] not in PartyBasicAttackDict:
                raise ValueError(f"Unknown party member: {member['name']}")
            if member["name"] == PROTAGONIST_NAME:
                raise ValueError(f"Protagonist should not be in the party list: {member['name']}")
            
            p = Persona(member["persona"], member["stats"], self.load_skills(member["skills"]))
            ch = Character(member["name"], [p], PartyBasicAttackDict[member["name"]])
            party[member["name"]] = ch

        return party

    def load_enemies(self):
        enemies = []
        for enemy_name in self.input_data["enemies"]:
            enemy_data = self.parser.get_enemy_by_name(enemy_name)
            e = Shadow(enemy_data["name"], enemy_data["resistances"], enemy_data["agility"])
            enemies.append(e)
        return enemies
    
    def create_init_state(self):
        return State(self.load_protagonist(), self.load_party(), self.load_enemies(), Adv[self.input_data["advantage"]])