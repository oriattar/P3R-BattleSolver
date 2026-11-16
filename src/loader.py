from persona import Persona
from skill import Skill
from shadow import Shadow
from state import State


class Loader:

    def __init__(self,parser):
        self.parser = parser
        self.input_data = self.parser._parseInput()
    
    def load_personas(self):
        personas = []
        for persona in self.input_data["personas"]:
            p = Persona(persona["name"],
                        persona["stats"],
                        self.load_skills(persona["skills"]))
            personas.append(p)

        return personas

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
            p = Persona(member["persona"], member["stats"], self.load_skills(member["skills"]))
            party[member["name"]] = p

        return party

    def load_enemies(self):
        enemies = []
        for enemy_name in self.input_data["enemies"]:
            enemy_data = self.parser.get_enemy_by_name(enemy_name)
            e = Shadow(enemy_data["name"], enemy_data["resistances"])
            enemies.append(e)
        return enemies
    
    def create_init_state(self):
        return State(self.load_personas(), self.load_party(), self.load_enemies())