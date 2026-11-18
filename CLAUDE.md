# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Turns the *Persona 3 Reload* battle system into a puzzle: hitting an enemy's weakness knocks it down, and the goal state is every enemy down (an All-Out Attack). The aim is an AI that uses heuristic search to find a sequence of actions from the start state to that goal. `src/search.py` is still an empty stub; everything else builds and prints the initial state.

## Commands

Run from the project root. All paths (`bin/input.json`, `data/*.json`) are relative to the root, and the modules use flat imports (`from parser import Parser`), so `src/` must be the script's directory:

```bash
python src/main.py        # parse bin/input.json, build the initial State, print it (plus a notice if it's a dead state)
```

Python 3.10 (dev container). `pytest` is installed but there are no tests yet. To exercise code ad hoc, put `src` on the path: `python -c "import sys; sys.path.insert(0,'src'); from parser import Parser; ..."`. Note `src/parser.py` would shadow the stdlib `parser` module on Python < 3.10.

## Architecture

Pipeline: `main.py` → `Parser` (loads data files, reads/validates input) → `Loader` (turns dicts into objects) → `State`.

- **`Parser`** (`parser.py`) owns all raw-data knowledge. It returns simplified dicts so no other class touches the compressed data formats:
  - `get_skill_by_name` → `{name, element, targeting, cost}`. `skill-data.json` is keyed by numeric ID, so `__init__` builds `_skills_by_name`. Raw entry: `a = [name, element_code, target]`, `b[1]` = cost (≥1000 means SP cost + 1000, <1000 means % HP; HP costs become `0`).
  - `get_enemy_by_name` → `{name, resistances, agility}`. Enemy `stats` are `[HP, SP, St, Ma, En, Ag, Lu]` (agility = index `ENEMY_AGI` = 5), unlike input stats which have no HP/SP. `resistances` is `resists` decoded via `utils._decode` into `{element: "Weak"|"Resist"|"Null"|"Repel"|"Drain"|"Normal"|...}`.
  - `_parseInput` / `_validateInput` are the **only** place input rules are checked: structure, types, limits (constants at the top of `parser.py`), skill/enemy names against the data files, and party names against `utils.PARTY_MEMBERS` (no protagonist, no duplicates). Violations raise `InputError` (a `ValueError` subclass, message prefixed `Invalid input:` and naming the entry, e.g. `party[1].skills[2]`). `main.py` catches only `InputError`; anything else is a bug and keeps its traceback. Downstream code (Loader, domain classes) assumes valid input and must not re-check it; add new input rules here.
- **`utils.py`**: `ELEMENTS` (the 10 damaging elements, in the same order as an enemy's `resists` string), `CODES` (resistance letters), `ELEM_DECODE` + `convert` (skill element codes like `fir` → `Fire`, including non-damaging types `ail/rec/sup/spe/pas`). `ELEMENTS` is the single source of truth for "damaging" (`Skill.is_damaging`).
- **`Loader`** (`loader.py`): `PartyBasicAttackDict` maps each character name to its normal-attack `Skill`, built from `utils.PROTAGONIST_NAME` (`"Makoto"`), `utils.PROTAGONIST_ATTACK` and `utils.PARTY_MEMBERS` (name → attack element). The protagonist gets all input `personas`; each `party` member is a `Character` with one persona and must be a key of that dict (Makoto may not be in `party`). The `Adv` dict maps the input's `advantage` integer to a label (`"SEES advantage"`, `"None"`, `"Shadow advantage"`).
- **Domain objects**: `Character` (name, personas, equipped persona = first, normal attack) → `Persona` (name, `[STR, MAG, END, AGI, LUC]`, skills) → `Skill` (name, element, targeting string from data such as `"1 foe"` / `"All foes"`, SP cost). `Shadow` (name, resistances, agility) derives `weaknesses` from `resistances` and tracks `down`; `Skill.apply_skill` → `Shadow.hit_enemy` sets `down` on a weakness hit.
- **`State`** holds `protagonist`, `party` (dict name → `Character`), `enemies` (list of `Shadow`), and `advantage` (the label string from `Loader.Adv`, not the integer). The constructor builds `turn_order`, a `deque` of actors (`Character`s and `Shadow`s, both expose `get_agility()`), by repeatedly taking `utils.find_fastest` (which removes the actor from the list it's given): the advantaged side goes first, or one merged agility order with no advantage. `is_goal_state()` is true when every enemy is down. `is_dead_state()` is true when some enemy can't be knocked down by anyone. It uses `Character.can_knock_down` (normal attack, or any of the character's personas) → `Persona.can_knock_down` (any damaging skill) → `Shadow.is_weak_to` (only `"Weak"` counts). SP costs and current `down` flags are ignored, so it's a static solvability check, usable as a pruning test in search. `main.py` prints a notice after the state when it's dead. A dead state isn't an `InputError`; keep it out of the Parser. Every class has a `__str__`; `State.__str__` composes them, ending with the turn order.

Objects are shared by reference: if search needs to branch on states, copy them (e.g. `copy.deepcopy`) rather than mutating a shared `State`.

## Data and input

- `data/enemy-data.json`: dict keyed by enemy name; `resists` is a 10-char string in `ELEMENTS` order, `ailments` is 6 chars (Charm, Poison, Distress, Confuse, Fear, Rage).
- `data/skill-data.json`: dict keyed by skill ID (see Parser above).
- `bin/input.json`: `personas` (1–12, each `{name, stats[5], skills[≤8]}`), `party` (≤3, each `{name, persona, stats[5], skills[≤8]}`), `enemies` (1–5 names), `advantage` (`1` SEES / `0` none / `-1` Shadow). Names must match the data files exactly. Full format is in `README.md`; keep it in sync when input rules change.
