import json
import utils
ELEMENTS = ["Slash", "Strike", "Pierce", "Fire", "Ice",
            "Elec", "Wind", "Light", "Dark", "Almighty"]

PROTAGONIST_NAME = "Makoto"

# Each allowed party member -> element of their normal attack (the protagonist is not a party member)
PARTY_MEMBERS = {
    "Yukari": "Pierce",
    "Junpei": "Slash",
    "Mitsuru": "Pierce",
    "Akihiko": "Strike",
    "Aigis": "Pierce",
    "Koromaru": "Slash",
    "Ken": "Pierce",
    "Shinjiro": "Slash",
}
PROTAGONIST_ATTACK = "Slash"

CODES = {
    "-": "Normal", "_": "Normal",
    "w": "Weak", "z": "Weak",
    "v": "Vulnerable", "V": "Vulnerable", "u": "Vulnerable",
    "s": "Resist", "S": "Resist", "t": "Resist", "T": "Resist",
    "n": "Null", "r": "Repel", "d": "Drain",
}

# Element codes used in data/skill-data.json (skill["a"][1])
ELEM_DECODE = {
    # damaging elements (same order as ELEMENTS)
    "sla": "Slash",
    "str": "Strike",
    "pie": "Pierce",
    "fir": "Fire",
    "ice": "Ice",
    "ele": "Elec",
    "win": "Wind",
    "lig": "Light",
    "dar": "Dark",
    "alm": "Almighty",
    # non-damaging skill types
    "ail": "Ailment",
    "rec": "Recovery",
    "sup": "Support",
    "spe": "Special",
    "pas": "Passive",
}


# Decodes a string of resistance codes into a dictionary mapping names to their corresponding resistances
def _decode(code_string, names):
    return {name: CODES.get(c, f"Unknown ({c})")
        for name, c in zip(names, code_string)}
# Validates the input JSON structure and constraints

# Converts a skill element code (e.g. "fir") to its name (e.g. "Fire")
def convert(code):
    if code not in ELEM_DECODE:
        raise ValueError(f"Unknown element code: {code}")
    return ELEM_DECODE[code]

def find_fastest(actors):
    if len(actors) == 0:
        return None
    
    maxAgility = actors[0].get_agility()
    fastest = actors[0]
    
    for actor in actors:
        if actor.get_agility() > maxAgility:
            maxAgility = actor.get_agility()
            fastest = actor
    actors.remove(fastest)
    return fastest
