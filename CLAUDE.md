# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Turns the *Persona 3 Reload* battle system into a puzzle: hitting an enemy's weakness knocks it down, and the goal state is every enemy down (an All-Out Attack). The aim is an AI that uses heuristic search to find a sequence of actions from the start state to that goal. Successor generation (`State.generate_neighbors`) works, and a breadth-first test search over it reaches an All-Out Attack for the current `bin/input.json`. `src/search.py` (the heuristic search itself) is still an empty stub; `main.py` only builds and prints the initial state. The battle rules the generator implements are written up for users in README.md ("Battle rules"); keep that section in sync when the rules change.

## Commands

Run from the project root. All paths (`bin/input.json`, `data/*.json`) are relative to the root, and the modules use flat imports (`from parser import Parser`), so `src/` must be the script's directory:

```bash
python src/main.py        # parse bin/input.json, build the initial State, print it (plus a notice if it's a dead state)
```

`Shadow.take_turn` uses `random.choice`; call `random.seed(...)` first if you need repeatable runs:

```bash
python -c "import sys, random; sys.path.insert(0,'src'); random.seed(0); import main; main.main()"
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
- **Domain objects**: `Character` (name, personas, equipped persona = first, normal attack, `is_protagonist`, `can_switch_persona`) → `Persona` (name, `[STR, MAG, END, AGI, LUC]`, skills) → `Skill` (name, element, targeting string from data such as `"1 foe"` / `"All foes"`, SP cost; `is_single_target()` / `is_aoe()` / `is_damaging()`). `Shadow` (name, resistances, agility) derives `weaknesses` from `resistances` and tracks `down`; `Shadow.hit_enemy(skill)` takes a `Skill` (not an element) and sets `down` on a weakness hit.
- **Turns**: `State.generate_neighbors()` clones the state, pops the current actor with `get_current_actor()` and returns `actor.take_turn(copy)`: a list of `(action description, resulting State, cost)` tuples. Each tuple is one successor.
  - `Character.take_turn` concatenates `handle_basic_attack` (one node per enemy), `handle_phase_shift` (one node per eligible member, only during a One More), `handle_persona_usage` (equipped persona's damaging skills only: one node per enemy for single-target, one node hitting every enemy for `"All foes"`) and `switch_persona` (protagonist only, one node per other persona).
  - Knockdown rule used by every attack handler: a One More is granted only if the hit *newly* knocks an enemy down (`was_down` check), and at most once per action even if a multi-target skill knocks several down. Otherwise the actor goes to the back, and the One More flag and `phase_shift_set` are cleared (plus `can_switch_persona` reset for the protagonist).
  - Costs: `skill.get_cost()` (SP; HP-cost skills are 0), normal attack 0, `PHASE_SHIFT_COST` and `PERSONA_SWITCH_COST` (both 0, constants in `character.py`).
  - Descriptions come from `_describe_skill` / `_describe_knockdown` (one sentence and a single "One More!" for all enemies an action knocked down).
  - `Shadow.take_turn` returns one node: a downed Shadow gets back up, then it "attacks" a random SEES member via `random.choice`, re-queues itself at the back and costs 0. It's flavor only, since Shadow attacks don't affect the puzzle.
- **`State`** holds `protagonist`, `party` (dict name → `Character`), `enemies` (list of `Shadow`), and `advantage` (the label string from `Loader.Adv`, not the integer). The constructor builds `turn_order`, a `deque` of actors (`Character`s and `Shadow`s, both expose `get_agility()`), by repeatedly taking `utils.find_fastest` (which removes the actor from the list it's given): the advantaged side goes first, or one merged agility order with no advantage. Turn-order helpers: `get_current_actor()` pops the head; `push_back_to_turn_order(actor)` / `push_front_to_turn_order(actor)` re-queue; `apply_1_more(member)` puts the member back at the head and sets the One More flag (field `state_1_more`, read with `is_in_1_more()`, cleared with `clear_1_more()`; don't reuse the name `is_in_1_more` for the field, it would shadow the method); `shift_phase(src, dst)`, only while the flag is set, puts `dst` at the head, `src` at the back, adds `src` to `phase_shift_set` and clears the flag. The shifted-to member keeps their normal turn too (matches the game), so they can appear twice in `turn_order`. `phase_shift_set` (`is_in_phase_shift`, `clear_phase_shift_set`) stops a Shift chain from returning to someone who already shifted. `is_goal_state()` is true when every enemy is down. `is_dead_state()` is true when some enemy can't be knocked down by anyone. It uses `Character.can_knock_down` (normal attack, or any of the character's personas) → `Persona.can_knock_down` (any damaging skill) → `Shadow.is_weak_to` (only `"Weak"` counts). SP costs and current `down` flags are ignored, so it's a static solvability check, usable as a pruning test in search. `main.py` prints a notice after the state when it's dead. A dead state isn't an `InputError`; keep it out of the Parser. Every class has a `__str__`; `State.__str__` composes them, ending with the turn order.

### Copying states for search

Search branches with `State.clone()`, not `copy.deepcopy`. A state is defined by enemy `down` flags, the protagonist's equipped persona and `can_switch_persona`, `turn_order`, the One More flag and `phase_shift_set`. `clone()` makes new `Shadow`s (`Shadow.clone()`) and a new protagonist (`Character.clone()`), and copies `turn_order` and `phase_shift_set`. The `party` dict, party-member `Character`s and all `Persona`/`Skill` objects are shared between clones and must stay immutable during search. Any new per-state field needs to be copied in `clone()`.

Every per-state object must be the clone's own object wherever the clone refers to it: `State.__str__` labels sides by identity (`actor in self.enemies`), and successors mutate the actors they reach through `turn_order`. `clone()` remaps `turn_order` and `phase_shift_set` through an `id(old) → new` dict covering the enemies and the protagonist; party members aren't in the map and pass through shared. Keep this remap if `clone()` changes.

Inside `Character` handlers, `self` belongs to the state *before* the handler's own `state.clone()`. Anything put into a copy (`apply_1_more`, `push_back_to_turn_order`, `shift_phase`) must use `self._in(copy)`, which returns `copy.protagonist` for the protagonist and `self` for party members.

The protagonist may switch persona once per turn (`switch_persona`, one node per persona; he is pushed to the front and acts again). `can_switch_persona` resets when his turn ends: a hit without a knockdown, or a Shift away. Switching currently calls `clear_1_more()`, so a switch during a One More cancels it (no Shift afterwards); README documents this behavior.

For a search's visited set, compare states by value, not identity, using the fields that define a state: `(tuple(e.down for e in enemies), tuple(a.name for a in turn_order), is_in_1_more(), frozenset(a.name for a in phase_shift_set), protagonist.equipped_persona.name, protagonist.can_switch_persona)`.

## Data and input

- `data/enemy-data.json`: dict keyed by enemy name; `resists` is a 10-char string in `ELEMENTS` order, `ailments` is 6 chars (Charm, Poison, Distress, Confuse, Fear, Rage).
- `data/skill-data.json`: dict keyed by skill ID (see Parser above).
- `bin/input.json`: `personas` (1–12, each `{name, stats[5], skills[≤8]}`), `party` (≤3, each `{name, persona, stats[5], skills[≤8]}`), `enemies` (1–5 names), `advantage` (`1` SEES / `0` none / `-1` Shadow). Names must match the data files exactly. Full format is in `README.md`; keep it in sync when input rules change.
