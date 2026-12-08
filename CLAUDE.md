# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Turns the *Persona 3 Reload* battle system into a puzzle: hitting an enemy's weakness knocks it down, and the goal state is every enemy down (an All-Out Attack). The aim is an AI that uses heuristic search to find a sequence of actions from the start state to that goal. Successor generation (`State.generate_neighbors`) works. `src/search.py` has an A* search (`SearchAlgorithm`) with an admissible SP heuristic. It minimizes, in order, SP, then number of actions, then wasted attacks. For `bin/input.json` it finds 18 SP in 7 actions with 0 wasted attacks (844 expansions, about 1.5 s). The whole reachable state space for that input is finite (~1.8k states). `main.py` runs the whole pipeline: validate input, build the initial state, stop if it's dead, search, print the path, total SP and node counts. The battle rules the generator implements are written up for users in README.md ("Battle rules"); keep that section in sync when the rules change. README has a "Future work" section (open refactoring items, and game rules not modeled yet). Refactoring changes must keep behavior identical: same SP, actions and node counts on `battles/` (the tests check this). Remove items from that list as they get done.

## Commands

Run from the project root. All paths (the input file, `data/*.json`) are relative to the root, and the modules use flat imports (`from parser import Parser`), so `src/` must be the script's directory:

```bash
python src/main.py                            # input from bin/input.json
python src/main.py battles/hard/hard_1.json   # input file as the first argument (sys.argv[1])
```

It validates the input, searches, then prints the cheapest path and total SP, followed by "Performance Notes" (generated/expanded node counts and search time from `time.perf_counter()`, around `search()` only). To check every example battle at once: `for f in battles/*/*.json; do echo "== $f"; python src/main.py "$f" | grep -E "Total cost|expanded"; done`.

Exit status 1 (message, no search) for an `InputError` (including a missing input file), a dead initial state, or no solution found. `print(state)` (`State.__str__`) is no longer called by `main.py` but is handy for debugging a state.

`Shadow.take_turn` uses `random.choice`; call `random.seed(...)` first if you need repeatable runs:

```bash
python -c "import sys, random; sys.path.insert(0,'src'); random.seed(0); sys.argv = ['main.py', 'bin/input.json']; import main; main.main()"
```

Tests (`tests/`, config in `pytest.ini`):

```bash
python -m pytest                          # all 80 tests, ~2 min
python -m pytest -m "not slow"            # 72 fast tests, ~10 s: run these after every change
python -m pytest tests/test_rules.py -k shift   # a single test file / matching tests
```

- **Slow tests:** tests marked `slow` cover the hard battles and the A*-vs-uniform-cost comparisons (hard battles plus 20 fixed random battles). Run the full suite before committing a change to the search, heuristic or rules.
- **`conftest.py`:** puts `src/` on `sys.path` and provides the shared helpers.
  - `load_state(path)` builds the initial state exactly as `main.py` does, with `random.seed(0)`.
  - `solve(state)` returns `(sp, actions, path, alg)`.
  - The `make_state(dict)` / `write_input(dict)` fixtures write an input dict to a temp file.
  - `base_input` is a fresh copy of `bin/input.json`.
  - `persona` / `member` / `battle` build small hand-made battles. With SEES advantage and an empty party, Makoto acts first.
  - `find(neighbors, *words)` picks the single action whose description contains those words.
- **Expected results:** `test_battles.EXPECTED` must stay in sync with the README "Example battles" table.

Python 3.10 (dev container). To exercise code ad hoc, put `src` on the path: `python -c "import sys; sys.path.insert(0,'src'); from parser import Parser; ..."`. Note `src/parser.py` would shadow the stdlib `parser` module on Python < 3.10.

## Architecture

Pipeline: `main.py` → `Parser` (loads data files, reads/validates input) → `Loader` (turns dicts into objects) → `State`.

- **`Parser`** (`parser.py`), constructed as `Parser(enemy_data_path, skill_data_path, input_path)`, owns all raw-data knowledge. `main.py` takes `input_path` from `sys.argv[1]` (default `bin/input.json`), and `Loader` calls `parser._parseInput()`, which reads `self.input_path`. It returns simplified dicts so no other class touches the compressed data formats:
  - `get_skill_by_name` → `{name, element, targeting, cost}`. `skill-data.json` is keyed by numeric ID, so `__init__` builds `_skills_by_name`. Raw entry: `a = [name, element_code, target]`, `b[1]` = cost (≥1000 means SP cost + 1000, <1000 means % HP; HP costs become `0`).
  - `get_enemy_by_name` → `{name, resistances, agility}`. Enemy `stats` are `[HP, SP, St, Ma, En, Ag, Lu]` (agility = index `ENEMY_AGI` = 5), unlike input stats which have no HP/SP. `resistances` is `resists` decoded via `utils._decode` into `{element: "Weak"|"Resist"|"Null"|"Repel"|"Drain"|"Normal"|...}`.
  - `_parseInput` / `_validateInput` are the **only** place input rules are checked: structure, types, limits (constants at the top of `parser.py`), skill/enemy names against the data files, and party names against `utils.PARTY_MEMBERS` (no protagonist, no duplicates). Violations raise `InputError` (a `ValueError` subclass, message prefixed `Invalid input:` and naming the entry, e.g. `party[1].skills[2]`). `main.py` catches only `InputError`; anything else is a bug and keeps its traceback. Downstream code (Loader, domain classes) assumes valid input and must not re-check it; add new input rules here.
- **`utils.py`**: `ELEMENTS` (the 10 damaging elements, in the same order as an enemy's `resists` string), `CODES` (resistance letters), `ELEM_DECODE` + `convert` (skill element codes like `fir` → `Fire`, including non-damaging types `ail/rec/sup/spe/pas`). `ELEMENTS` is the single source of truth for "damaging" (`Skill.is_damaging`).
- **`Loader`** (`loader.py`): `PartyBasicAttackDict` maps each character name to its normal-attack `Skill`, built from `utils.PROTAGONIST_NAME` (`"Makoto"`), `utils.PROTAGONIST_ATTACK` and `utils.PARTY_MEMBERS` (name → attack element). The protagonist gets all input `personas`; each `party` member is a `Character` with one persona and must be a key of that dict (Makoto may not be in `party`). The `Adv` dict maps the input's `advantage` integer to a label (`"SEES advantage"`, `"None"`, `"Shadow advantage"`).
- **Domain objects**: `Character` (name, personas, equipped persona = first, normal attack, `is_protagonist`, `can_switch_persona`) → `Persona` (name, `[STR, MAG, END, AGI, LUC]`, skills) → `Skill` (name, element, targeting string from data such as `"1 foe"` / `"All foes"`, SP cost; `is_single_target()` / `is_aoe()` / `is_damaging()`). `Shadow` (name, resistances, agility) derives `weaknesses` from `resistances` and tracks `down`; `Shadow.hit_enemy(skill)` takes a `Skill` (not an element) and sets `down` on a weakness hit.
- **Turns**: `State.generate_neighbors()` clones the state, pops the current actor with `get_current_actor()` and returns `actor.take_turn(copy)`: a list of `(action description, resulting State, sp_cost, wasted)` tuples. Each tuple is one successor. `wasted` is True only for a Character attack or skill that newly knocks nothing down (the handlers' "no knockdown" branch); knockdowns, Shifts, persona switches and Shadow turns are False. Every place that unpacks neighbors must take all four values.
  - `Character.take_turn` concatenates `handle_basic_attack` (one node per enemy), `handle_phase_shift` (one node per eligible member, only during a One More), `handle_persona_usage` (equipped persona's damaging skills only: one node per enemy for single-target, one node hitting every enemy for `"All foes"`) and `switch_persona` (protagonist only, one node per other persona).
  - Knockdown rule used by every attack handler: a One More is granted only if the hit *newly* knocks an enemy down (`was_down` check), and at most once per action even if a multi-target skill knocks several down. Otherwise the actor's turn ends via `state.end_turn(actor)` (never `push_back_to_turn_order` directly), and the One More flag and `phase_shift_set` are cleared (plus `can_switch_persona` reset for the protagonist).
  - Costs: `skill.get_cost()` (SP; HP-cost skills are 0), normal attack 0, `PHASE_SHIFT_COST` and `PERSONA_SWITCH_COST` (both 0, constants in `character.py`).
  - Descriptions come from `_describe_skill` / `_describe_knockdown` (one sentence and a single "One More!" for all enemies an action knocked down).
  - `Shadow.take_turn` returns one node: a downed Shadow gets back up, then it "attacks" a random SEES member via `random.choice`, re-queues itself at the back and costs 0. It's flavor only, since Shadow attacks don't affect the puzzle.
- **`State`** holds `protagonist`, `party` (dict name → `Character`), `enemies` (list of `Shadow`), and `advantage` (the label string from `Loader.Adv`, not the integer). The constructor builds `turn_order`, a `deque` of actors (`Character`s and `Shadow`s, both expose `get_agility()`), by repeatedly taking `utils.find_fastest` (which removes the actor from the list it's given): the advantaged side goes first, or one merged agility order with no advantage. Turn-order helpers: `get_current_actor()` pops the head; `push_back_to_turn_order(actor)` / `push_front_to_turn_order(actor)` re-queue; `apply_1_more(member)` puts the member back at the head and sets the One More flag (field `state_1_more`, read with `is_in_1_more()`, cleared with `clear_1_more()`; don't reuse the name `is_in_1_more` for the field, it would shadow the method); `shift_phase(src, dst)`, only while the flag is set, ends `src`'s turn with `end_turn`, puts `dst` at the head, adds `dst.name` to `shifted_in`, adds `src` to `phase_shift_set` and clears the flag. The shifted-to member keeps their normal turn too (matches the game), so while they act out of turn they appear twice in `turn_order`. `end_turn(actor)` is the only way a Character's turn ends: it re-queues the actor at the back unless their name is in `shifted_in` (then it just removes them from it, since their normal entry is still queued). This keeps `turn_order` at one entry per actor, plus one for the member currently acting out of turn, which is what keeps the state space finite. Re-queuing a shifted-in member made the queue grow by one per Shift and made uniform-cost search/A* run forever on 0-SP states. `shifted_in` holds **names**, not Characters: the protagonist's hash changes when he switches persona, which would break a set of objects. `phase_shift_set` (`is_in_phase_shift`, `clear_phase_shift_set`) stops a Shift chain from returning to someone who already shifted. `is_goal_state()` is true when every enemy is down. `is_dead_state()` is true when some enemy can't be knocked down by anyone. It uses `Character.can_ever_knock_down` (normal attack, or any of the character's personas, since switching is a legal action) → `Persona.can_knock_down` (any damaging skill) → `Shadow.is_weak_to` (only `"Weak"` counts). Don't use `Character.can_knock_down` here: it only checks the normal attack and the *equipped* persona ("what can this actor do right now"), which is what the heuristic wants but would wrongly mark battles solvable only by switching as dead. SP costs and current `down` flags are ignored, so it's a static solvability check, usable as a pruning test in search. `main.py` checks it before searching and, if dead, prints a notice and exits with status 1. A dead state isn't an `InputError`; keep it out of the Parser. Every class has a `__str__`; `State.__str__` composes them, ending with the turn order.

- **`heuristic.py`**: `Heuristic.evaluate(state)` is the A* `h`, in SP. For each **standing** enemy it takes the cheapest knockdown by anyone (`Character.cheapest_knockdown(enemy, enemies)`), then takes the largest of those values (0 when nothing is standing).
  - `cheapest_knockdown` returns 0 if the normal attack hits a weakness. Otherwise it takes the cheapest damaging skill of **every** persona (not just the equipped one) that can knock this enemy down. A multi-target skill's cost is divided by how many standing enemies it would knock down.
  - Admissible: every win must knock down the most expensive enemy, and no one can do it cheaper. Verified against uniform-cost search (h = 0) on all `battles/` and 120 random battles, with 0 mismatches.
  - Keep it admissible. Don't count downed enemies (their cost is `inf` or meaningless and inflates `h`), and don't restrict it to the equipped persona or to options usable *right now*: the protagonist can switch for 0 SP on any later turn, so leaving options out overestimates. Including options that aren't immediately usable only lowers `h`, which is always safe. Both mistakes were made and caught: they gave more expensive results on some battles.
  - `h` depends only on which enemies are down (personas, skills and the party are fixed during a search), so it can be cached per `tuple(e.is_down() for e in enemies)` if speed matters. A cache must be cleared per search. `Heuristic.tie_breaker_value(state)` estimates in *standing enemies*: if a Shadow acts next, standing enemies +1 if it is down (it gets back up); otherwise standing enemies minus how many the next actor can knock down right now (`can_knock_down`). It only orders states with equal `f`, so it guides the search without affecting optimality.
- **`search.py`**: `SearchNode(state, data, cost, wasted, parent)` (action description `data`, accumulated `g`, `h`, `f`). `SearchAlgorithm(init_state).search()` is A*.
  - **Costs are lexicographic, encoded as one integer:** `step = sp_cost * SP_WEIGHT (100000) + ACTION_WEIGHT (100) + (1 if wasted)`. This minimizes SP first, then actions (valid up to 999 per path), then wasted attacks (up to 99). `h` is scaled by `SP_WEIGHT` too.
  - The tie-breakers must live in `g`, not only in the heap order: the closed set keeps the first `g` seen per state, so an equal-SP but longer path found first would otherwise block the shorter one.
  - `reconstruct_path` reports SP as `g // SP_WEIGHT`. Skill SP costs are integers, so `g` stays exact. Only `h` can be fractional (shared multi-target costs). The heap holds `(f, h, tie_breaker_value, counter, node)`; the counter keeps `heapq` from ever comparing nodes. `best_g_seen` lets it skip outdated heap entries, the closed set maps state → g and allows re-opening on a cheaper g. It returns `(path_descriptions, total_sp)`, or `None` if the open set runs out. `expended_counter` / `generated_counter` count expansions and generated nodes (read via `get_expanded_node_count()` / `get_generated_node_count()`).

### Copying states for search

Search branches with `State.clone()`, not `copy.deepcopy`. A state is defined by enemy `down` flags, the protagonist's equipped persona and `can_switch_persona`, `turn_order`, the One More flag, `phase_shift_set` and `shifted_in`. `clone()` makes new `Shadow`s (`Shadow.clone()`) and a new protagonist (`Character.clone()`), and copies `turn_order`, `phase_shift_set` and `shifted_in`. The `party` dict, party-member `Character`s and all `Persona`/`Skill` objects are shared between clones and must stay immutable during search. Any new per-state field needs to be copied in `clone()`.

Every per-state object must be the clone's own object wherever the clone refers to it: `State.__str__` labels sides by identity (`actor in self.enemies`), and successors mutate the actors they reach through `turn_order`. `clone()` remaps `turn_order` and `phase_shift_set` through an `id(old) → new` dict covering the enemies and the protagonist; party members aren't in the map and pass through shared. `shifted_in` holds names, so it's just copied. Keep this remap if `clone()` changes.

Inside `Character` handlers, `self` belongs to the state *before* the handler's own `state.clone()`. Anything put into a copy (`apply_1_more`, `end_turn`, `shift_phase`) must use `self._in(copy)`, which returns `copy.protagonist` for the protagonist and `self` for party members.

The protagonist may switch persona once per turn (`switch_persona`, one node per persona; he is pushed to the front and acts again). `can_switch_persona` resets when his turn ends: a hit without a knockdown, or a Shift away. Switching currently calls `clear_1_more()`, so a switch during a One More cancels it (no Shift afterwards); README documents this behavior.

States compare and hash by value (`State.__eq__` / `__hash__`, built on value-based `__eq__`/`__hash__` in `Shadow`, `Character`, `Persona`, `Skill`), so `State`s can be used directly as dict/set keys in the search's open and closed sets. Every field that defines a state must be in both `State.__eq__` and `State.__hash__`, and the protagonist's mutable fields (`equipped_persona`, `can_switch_persona`) must be in `Character.__eq__`/`__hash__`; a missing field makes the closed set merge different states and can lose the cheapest path. Never mutate a state after it has been used as a key.

## Data and input

- `data/enemy-data.json`: dict keyed by enemy name; `resists` is a 10-char string in `ELEMENTS` order, `ailments` is 6 chars (Charm, Poison, Distress, Confuse, Fear, Rage).
- `data/skill-data.json`: dict keyed by skill ID (see Parser above).
- `battles/{easy,medium,hard}/*.json`: example inputs in the same format, all valid, not dead and solved by the current search. The README's "Example battles" table lists the expected best SP, number of actions, and nodes expanded for uniform-cost search (h = 0) and for A*, so use it as a regression check: `tests/test_battles.py` and `tests/test_optimality.py` automate this. After changing the search or heuristic, SP and actions must not change unless the rules or the cost order did. A new heuristic must never give a higher SP than uniform-cost search; `test_optimality.py` compares by setting `Heuristic.evaluate` to `lambda state: 0`. `medium_3` is a copy of `bin/input.json`. Party stats are estimates (~3 stat points per level from the persona's base stats); everything else is real game data.
- `bin/input.json` (the default input; any file in this format can be passed as the argument): `personas` (1–12, each `{name, stats[5], skills[≤8]}`), `party` (≤3, each `{name, persona, stats[5], skills[≤8]}`), `enemies` (1–5 names), `advantage` (`1` SEES / `0` none / `-1` Shadow). Names must match the data files exactly. Full format is in `README.md`; keep it in sync when input rules change.
