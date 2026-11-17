import json

import utils

MAX_PARTY_MEMBERS = 3
MAX_PERSONAS = 12
MAX_ENEMIES = 5
NUM_OF_STATS = 5
MAX_SKILLS = 8
ADVANTAGE_VALUES = (1, 0, -1)  # 1 = SEES advantage, 0 = no advantage, -1 = Shadow advantage
ENEMY_AGI = 5  # enemy-data.json stats are [HP, SP, St, Ma, En, Ag, Lu]

class Parser:

    def __init__(self,data_path_enemies,data_path_skills):

        with open(data_path_enemies, "r", encoding="utf-8") as eFile:
            self.enemies = json.load(eFile) #Sets up the dict.
        with open(data_path_skills, "r", encoding="utf-8") as sFile:
            self.skills = json.load(sFile) #Sets up the dict.

        # skill-data.json is keyed by ID, so build a name -> skill index once.
        self._skills_by_name = {s["a"][0]: s for s in self.skills.values()}

    def get_enemy_by_name(self, en_name):
        if en_name not in self.enemies:
            raise ValueError(f"Enemy with name '{en_name}' not found in data.")

        raw = self.enemies[en_name]
        return {
            "name": en_name,
            "resistances": utils._decode(raw["resists"], utils.ELEMENTS),
            "agility": raw["stats"][ENEMY_AGI],
        }

    def get_skill_by_name(self, sk_name):
        if sk_name not in self._skills_by_name:
            raise ValueError(f"Skill with name '{sk_name}' not found in data.")

        raw = self._skills_by_name[sk_name]
        name, elem_code, targeting = raw["a"]
        raw_cost = raw["b"][1]  # 1000+ = SP cost (minus 1000), below 1000 = % of HP

        return {
            "name": name,
            "element": utils.convert(elem_code),
            "targeting": targeting,
            "cost": raw_cost - 1000 if raw_cost >= 1000 else 0,
        }

    #Method that reads and parses the input JSON file, validating its structure and constraints
    def _parseInput(self):
        with open("bin/input.json", "r", encoding="utf-8") as f:
            input_data = json.load(f)
            self._validateInput(input_data)
            return input_data

    def _validateInput(self,data):
    # Validate the presence of required keys in the input JSON
        if "personas" not in data or not isinstance(data["personas"], list):
            raise ValueError("Invalid input: 'personas' must be a list.")
        if "party" not in data or not isinstance(data["party"], list) or len(data["party"]) > MAX_PARTY_MEMBERS:
            raise ValueError(f"Invalid input: 'party' must be a list of up to {MAX_PARTY_MEMBERS} members.")
        if "enemies" not in data or not isinstance(data["enemies"], list):
            raise ValueError("Invalid input: 'enemies' must be a list.")
        # bool is a subclass of int in Python, so exclude true/false explicitly
        if ("advantage" not in data or isinstance(data["advantage"], bool)
                or data["advantage"] not in ADVANTAGE_VALUES):
            raise ValueError("Invalid input: 'advantage' must be 1 (SEES), 0 (none) or -1 (Shadow).")

        # Validate the number of personas, party members, and enemies
        if len(data["personas"]) > MAX_PERSONAS or len(data["personas"]) <= 0:
            raise ValueError(f"Invalid input: 'personas' can have at most {MAX_PERSONAS} entries.")
        if len(data["party"]) > MAX_PARTY_MEMBERS:
            raise ValueError(f"Invalid input: 'party' can have at most {MAX_PARTY_MEMBERS} members.")
        if len(data["enemies"]) > MAX_ENEMIES or len(data["enemies"]) <= 0:
            raise ValueError(f"Invalid input: 'enemies' can have 1 to {MAX_ENEMIES} entries.")

        # Validate each party member's structure and constraints
        for persona in data["personas"]:
            if "name" not in persona or "stats" not in persona or "skills" not in persona:
                raise ValueError("Invalid input: each persona must have 'name', 'stats', and 'skills'.")
            elif not isinstance(persona["stats"], list) or len(persona["stats"]) != NUM_OF_STATS:
                raise ValueError(f"Invalid input: 'stats' must be a list of {NUM_OF_STATS} elements.")
            elif not isinstance(persona["skills"], list) or len(persona["skills"]) > MAX_SKILLS:
                raise ValueError(f"Invalid input: 'skills' must be a list of up to {MAX_SKILLS} elements.")

        # Validate each party member's structure and constraints
        for member in data["party"]:
            if "name" not in member or "persona" not in member or "stats" not in member or "skills" not in member:
                raise ValueError("Invalid input: each party member must have 'name', 'persona', 'stats', and 'skills'.")
            elif not isinstance(member["stats"], list) or len(member["stats"]) != NUM_OF_STATS:
                raise ValueError(f"Invalid input: 'stats' must be a list of {NUM_OF_STATS} elements.")
            elif not isinstance(member["skills"], list) or len(member["skills"]) > MAX_SKILLS:
                raise ValueError(f"Invalid input: 'skills' must be a list of up to {MAX_SKILLS} elements.")

        # Validate each enemy's structure and constraints
        for enemy in data["enemies"]:
            if not isinstance(enemy, str):
                raise ValueError("Invalid input: each enemy must be a string.")



    

    
        