import json

import utils

MAX_PARTY_MEMBERS = 3
MAX_PERSONAS = 12
MAX_ENEMIES = 5
NUM_OF_STATS = 5
MAX_SKILLS = 8
ADVANTAGE_VALUES = (1, 0, -1)  # 1 = SEES advantage, 0 = no advantage, -1 = Shadow advantage
ENEMY_AGI = 5  # enemy-data.json stats are [HP, SP, St, Ma, En, Ag, Lu]


class InputError(ValueError):
    """The input file breaks one of the input rules (see README.md)."""

    def __init__(self, message):
        super().__init__(f"Invalid input: {message}")


class Parser:

    def __init__(self,data_path_enemies,data_path_skills,input_path):

        with open(data_path_enemies, "r", encoding="utf-8") as eFile:
            self.enemies = json.load(eFile) #Sets up the dict.
        with open(data_path_skills, "r", encoding="utf-8") as sFile:
            self.skills = json.load(sFile) #Sets up the dict.

        # skill-data.json is keyed by ID, so build a name -> skill index once.
        self._skills_by_name = {s["a"][0]: s for s in self.skills.values()}
        self.input_path = input_path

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

    # Reads bin/input.json and validates it. Every input rule is checked here, so the
    # Loader and the domain classes can assume the data they receive is valid.
    def _parseInput(self):
        try:
            with open(self.input_path, "r", encoding="utf-8") as f:
                input_data = json.load(f)
        except FileNotFoundError:
            raise InputError(f"Input file '{self.input_path}' not found.") from None
        except json.JSONDecodeError as e:
            raise InputError(f"'{self.input_path}' is not valid JSON: {e}") from None

        self._validateInput(input_data)
        return input_data

    def _validateInput(self, data):
        if not isinstance(data, dict):
            raise InputError("the input must be a JSON object.")

        for key in ("personas", "party", "enemies", "advantage"):
            if key not in data:
                raise InputError(f"missing required key '{key}'.")

        # personas (the protagonist's)
        personas = data["personas"]
        if not isinstance(personas, list) or not 1 <= len(personas) <= MAX_PERSONAS:
            raise InputError(f"'personas' must be a list of 1 to {MAX_PERSONAS} personas.")
        for i, persona in enumerate(personas):
            self._validate_persona_entry(persona, f"personas[{i}]", ("name", "stats", "skills"))

        # party
        party = data["party"]
        if not isinstance(party, list) or len(party) > MAX_PARTY_MEMBERS:
            raise InputError(f"'party' must be a list of up to {MAX_PARTY_MEMBERS} members.")
        seen = set()
        for i, member in enumerate(party):
            where = f"party[{i}]"
            self._validate_persona_entry(member, where, ("name", "persona", "stats", "skills"))
            name = member["name"]
            if name == utils.PROTAGONIST_NAME:
                raise InputError(f"{where}: '{name}' is the protagonist and must not be in 'party'.")
            if name not in utils.PARTY_MEMBERS:
                allowed = ", ".join(utils.PARTY_MEMBERS)
                raise InputError(f"{where}: unknown party member '{name}'. Allowed: {allowed}.")
            if name in seen:
                raise InputError(f"{where}: '{name}' appears in 'party' more than once.")
            seen.add(name)
            if not isinstance(member["persona"], str) or not member["persona"]:
                raise InputError(f"{where}.persona must be a non-empty string.")

        # enemies
        enemies = data["enemies"]
        if not isinstance(enemies, list) or not 1 <= len(enemies) <= MAX_ENEMIES:
            raise InputError(f"'enemies' must be a list of 1 to {MAX_ENEMIES} enemy names.")
        for i, enemy in enumerate(enemies):
            if not isinstance(enemy, str):
                raise InputError(f"enemies[{i}] must be a string.")
            if enemy not in self.enemies:
                raise InputError(f"enemies[{i}]: enemy '{enemy}' not found in the enemy data.")

        # advantage (bool is a subclass of int in Python, so exclude true/false explicitly)
        adv = data["advantage"]
        if isinstance(adv, bool) or adv not in ADVANTAGE_VALUES:
            raise InputError("'advantage' must be 1 (SEES), 0 (none) or -1 (Shadow).")

    # Shared checks for a protagonist persona and a party member (both have name/stats/skills).
    def _validate_persona_entry(self, entry, where, required):
        if not isinstance(entry, dict):
            raise InputError(f"{where} must be an object.")
        for key in required:
            if key not in entry:
                raise InputError(f"{where} is missing '{key}'.")

        if not isinstance(entry["name"], str) or not entry["name"]:
            raise InputError(f"{where}.name must be a non-empty string.")

        stats = entry["stats"]
        if (not isinstance(stats, list) or len(stats) != NUM_OF_STATS
                or any(isinstance(s, bool) or not isinstance(s, (int, float)) for s in stats)):
            raise InputError(f"{where}.stats must be a list of {NUM_OF_STATS} numbers [STR, MAG, END, AGI, LUC].")

        skills = entry["skills"]
        if not isinstance(skills, list) or len(skills) > MAX_SKILLS:
            raise InputError(f"{where}.skills must be a list of up to {MAX_SKILLS} skill names.")
        for j, skill in enumerate(skills):
            if not isinstance(skill, str):
                raise InputError(f"{where}.skills[{j}] must be a string.")
            if skill not in self._skills_by_name:
                raise InputError(f"{where}.skills[{j}]: skill '{skill}' not found in the skill data.")

    

    
        