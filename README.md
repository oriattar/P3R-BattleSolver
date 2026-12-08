# Persona 3 Reload Battle Puzzle Solver

This project turns the battle system of *Persona 3 Reload* into a puzzle and builds an AI that solves it with heuristic search.

## The puzzle

In Persona 3 Reload, hitting an enemy with an element it is weak to knocks it down. Once every enemy on the field is down, the party can launch an **All-Out Attack**.

The puzzle treats a battle as a sequence of states:

- **Start state:** the protagonist, the party and the enemies as given in the input. Every enemy is standing.
- **Actions:** on each turn, a character uses a skill or a normal attack against the enemies. The protagonist can also switch to another of their personas to gain access to different skills.
- **Goal state:** every enemy is down, so the All-Out Attack is available.

A solution is a sequence of actions that leads from the start state to the goal state.

## Battle rules

Characters act one at a time in the turn order (see [`advantage`](#advantage)). When a SEES member acts, they can:

- **Normal attack** one enemy, using their normal-attack element.
- **Use a damaging skill** of their equipped persona. A single-target skill (`1 foe`) hits one chosen enemy. A multi-target skill (`All foes`) hits every enemy at once. Non-damaging skills (healing, support, ailments, passives) are never used, because they can't knock anything down.
- **Shift** to another SEES member, only during a One More (see below).
- **Switch persona** (protagonist only), see below.

**Knockdowns and One More.** Hitting an enemy with an element it is `Weak` to knocks it down, and the attacker immediately acts again: a **One More**. Hitting an enemy that is already down does not grant a One More. A multi-target skill that knocks down several enemies still grants only one One More. If an action knocks nothing down, the character's turn ends and they go to the back of the turn order.

**Shift.** During a One More, a character can pass the action to another SEES member instead of acting again. The receiving member acts immediately and keeps their normal place in the turn order: after the extra action they are not added to the back again, and they still act at their usual turn later. The character who shifted goes to the back. A Shift chain can't return to anyone who has already shifted in it, and a character can't shift to themselves.

**Persona switching.** The protagonist can switch to another of his personas once per turn. Switching costs nothing, and he then acts again with the new persona's skills. The switch becomes available again once his turn ends. Switching during a One More cancels that One More, so he can no longer Shift afterwards.

**Shadow turns.** A Shadow that is down gets back up on its turn. Shadow attacks don't affect the puzzle.

**Cost.** Each action costs the SP of the skill used. Physical skills, which cost HP in the game, count as 0, and so do normal attacks, Shift and persona switching.

**What counts as the best solution.** Solutions are compared in this order:

1. **Least total SP.**
2. Among those, **fewest actions**.
3. Among those, **fewest wasted attacks**: attacks or skills that knock nothing down. Sometimes a wasted attack is the only way to pass a turn so that a cheaper chain lines up later, so it isn't always zero. When a Shift would do the same job, the Shift is preferred.

## The AI

The AI uses A* search to find the **best** sequence of actions (see [what counts as the best solution](#battle-rules)) that brings a battle from its starting position to an All-Out Attack.

- **Ordering states.** States are ordered by the cost so far plus an estimate of the SP still needed. For each standing enemy, the estimate takes the cheapest way anyone could knock it down: a normal attack, or a skill of any persona, since switching is free. A multi-target skill's cost is shared among the enemies it would knock down. The estimate is the largest of these per-enemy costs.
- **Why the result is guaranteed best.** Every win has to knock down the most expensive enemy, and no one can do that more cheaply than its cheapest option, so the estimate never overestimates. The first win the search finds is therefore guaranteed to be the best one. This was also checked against uniform-cost search on the example battles and on 120 random battles.
- **Ties.** When several states are equally good, the search prefers the one closest to the goal: fewer standing enemies, and a next actor who can hit more of their weaknesses.

For the example battle in `bin/input.json`, the best win costs 18 SP over 7 actions, with no wasted attacks.

## Development process

The project was built in four stages. Each one built on the previous one, and some problems only showed up once the next stage ran.

### 1. Problem modeling

The first step was to turn the game's battle system into a well-defined search problem.

- **Data.** The enemy and skill data use compact, game-specific formats: skills are keyed by ID, resistances are stored as one letter per element, and SP and HP costs share a single number. A parser decodes them into simple structures, and it is the only part of the program that knows these formats. All input rules are checked there, before anything is built.
- **State.** A state holds what can change during a battle: which enemies are down, the turn order, whether a One More is active, the current Shift chain, and the protagonist's equipped persona and whether he can still switch this turn. Everything else (party members, personas and skills) is fixed and shared between states.
- **Actions.** Each character generates the possible next states for their turn: normal attacks, skills, Shift and persona switching. These follow the game's rules: a One More only for a new knockdown, multi-target skills, Shadows getting back up.
- **Copying and comparing states.** States are copied cheaply (only the parts that change) and compared by value, so the search can recognize a state it has already seen. Getting this right took several fixes. One example: copied states at first still pointed to the original enemies in the turn order, so a change in one branch leaked into others.

### 2. Search

With states and actions in place, the next step was A* search with an open set (a priority queue) and a closed set, minimizing total SP.

- **A state space that never ended.** The first runs never finished. Because a Shift lets the receiver keep their normal turn, every Shift added an extra entry to the turn order. Free actions could therefore produce endless new states, and the search never reached states that cost SP. The fix tracks members acting out of turn, so the turn order keeps one entry per actor and the state space is finite.
- **Correct comparisons.** Every part of a state must be included when two states are compared. When the protagonist's "can switch" flag was left out, different states were wrongly treated as the same one.
- **Better-looking solutions.** The cheapest solutions sometimes contained pointless free attacks. Since only SP was minimized, the search had no reason to avoid them. The cost now ranks solutions by SP, then by number of actions, then by number of wasted attacks, all encoded in one number. These tie-breakers had to be part of the path cost itself: ordering alone wasn't enough, because the closed set keeps the first route it finds to a state.

### 3. Heuristics

The estimate of the SP still needed went through several versions. Each was checked against uniform-cost search (the same search with the estimate set to 0), which is guaranteed to find the best solution.

- **Counting enemies** guided the search well, but it isn't measured in SP, so it was kept only as a tie-breaker.
- **Each character's cheapest knockdown, taking the largest** expanded far fewer nodes but returned more expensive solutions on 4 of the 9 example battles. It overestimated: not every character needs to act, and a character who can't hit anything made the estimate infinite.
- **Each enemy's cheapest knockdown, taking the largest** was the right structure. Two more bugs still made it overestimate: it included enemies that were already down, and it only looked at the protagonist's equipped persona, although he can switch for free. Random tests found the second bug, because none of the example battles triggered it.
- **The final version** gives the same results as uniform-cost search on all example battles and 120 random ones, and expands 31–49% fewer nodes.

### 4. Refactoring (in progress)

With the behavior settled and the example battles as a regression check, the current stage is cleaning up the code:

- removing unused imports and helpers left over from earlier stages
- consistent naming, and clearer public methods where classes currently call each other's internal (`_`-prefixed) methods
- caching the heuristic: it depends only on which enemies are down, so each value can be computed once per search
- turning the checks used during development into `pytest` tests: battle rules, a finite state space, and comparing A* with uniform-cost search

## Running

Run the program from the project root (it needs Python 3.10 or later):

```bash
python src/main.py                              # uses bin/input.json
python src/main.py battles/hard/hard_1.json     # any other input file
```

The optional argument is the path to the input file, relative to the project root. Without it, the program uses `bin/input.json`.

The program checks the input, searches for the cheapest way to knock every enemy down, and prints that sequence of actions with its total SP cost. A "Performance Notes" section follows, with the number of search nodes generated and expanded and the search time in seconds. For `bin/input.json`:

```
Battle begins:
=============
Junpei uses Agi (Hermes, Fire) on Maniacal Book. WEAK! Maniacal Book is down. One More!
Junpei shifts to Makoto.
Makoto uses Bufula (High Pixie, Ice) on Jealous Cupid. WEAK! Jealous Cupid is down. One More!
Makoto shifts to Akihiko.
Akihiko uses Zio (Polydeuces, Elec) on Steel Gigas. WEAK! Steel Gigas is down. One More!
Akihiko shifts to Yukari.
Yukari uses Garu (Io, Wind) on Dark Eagle. WEAK! Dark Eagle is down. One More!
Total cost: 18 SP.

Performance Notes
===============:
Node generated: 10525
Node expanded: 844
Search time: 1.38156415200001
```

The search time depends on the machine. If the input file is missing or invalid, or the battle is a [dead state](#dead-states), the program prints why and exits with status 1 without searching. If the search runs out of states without reaching an All-Out Attack, it prints `No solution found.` and also exits with status 1.

## Example battles

`battles/` holds ready-made inputs in three difficulty levels. Enemies come from the same dungeon area and level range within each battle. Protagonist personas use their real base stats and skills. Party members get the skills their persona has learned by the battle's level, with estimated stats.

| Battle | Enemies | Setup | Best win | Expanded: uniform-cost | Expanded: A* |
|---|---|---|---|---|---|
| `easy/easy_1` | 1 | 1 persona, Junpei, SEES advantage | 0 SP, 1 action | 1 | 1 |
| `easy/easy_2` | 2 | 3 personas, Yukari, SEES advantage | 7 SP, 4 actions | 49 | 25 |
| `easy/easy_3` | 3 | 3 personas, Yukari and Junpei, no advantage | 7 SP, 6 actions | 216 | 115 |
| `medium/medium_1` | 3 | 3 personas, 2 party members, resistances | 10 SP, 6 actions | 221 | 128 |
| `medium/medium_2` | 4 | 3 personas, Akihiko and Mitsuru, Shadow advantage | 15 SP, 10 actions | 632 | 388 |
| `medium/medium_3` | 4 | same as `bin/input.json` | 18 SP, 7 actions | 1,590 | 844 |
| `hard/hard_1` | 5 | 7 personas, full party, Shadow advantage | 21 SP, 15 actions | 6,462 | 4,476 |
| `hard/hard_2` | 5 | 6 personas, Akihiko and Aigis, enemies that drain elements | 18 SP, 11 actions | 2,421 | 1,496 |
| `hard/hard_3` | 5 | 12 personas, full party, Shadow advantage | 14 SP, 16 actions | 12,440 | 6,581 |

"Uniform-cost" is the same search with the estimate set to 0. Both find the same best solutions, and the estimate cuts the number of expanded nodes by 31–49%. To try a battle, pass its path, for example `python src/main.py battles/medium/medium_2.json`.

## Input

The program reads its input from the file given on the command line, or from `bin/input.json` if none is given. Paths are relative to the project root, so run the program from there.

## Input format

The input is a JSON object with four keys: `personas`, `party`, `enemies` and `advantage`.

### `personas`

A list of **1 to 12** personas belonging to the protagonist, Makoto. The first persona in the list starts as the equipped one. Each persona is an object with:

| Field    | Type             | Description                                      |
|----------|------------------|--------------------------------------------------|
| `name`   | string           | The persona's name.                              |
| `stats`  | list of 5 numbers | `[STR, MAG, END, AGI, LUC]`, in this order.     |
| `skills` | list of strings  | Up to **8** skill names.                         |

### `party`

A list of **up to 3** party members. Each member is an object with:

| Field     | Type            | Description                              |
|-----------|-----------------|------------------------------------------|
| `name`    | string          | The party member's name. See the allowed names below. |
| `persona` | string          | The name of the member's persona.        |
| `stats`   | list of 5 numbers | `[STR, MAG, END, AGI, LUC]`, in this order. |
| `skills`  | list of strings | Up to **8** skill names.                 |

The party member `name` must be one of the following. Each one sets the element of that member's normal attack:

| Name       | Normal attack |
|------------|---------------|
| `Yukari`   | Pierce        |
| `Junpei`   | Slash         |
| `Mitsuru`  | Pierce        |
| `Akihiko`  | Strike        |
| `Aigis`    | Pierce        |
| `Koromaru` | Slash         |
| `Ken`      | Pierce        |
| `Shinjiro` | Slash         |

`Makoto` is the protagonist and must **not** appear in `party`. The protagonist always takes part in battle, uses the personas from `personas`, and has a Slash normal attack.

### `enemies`

A list of **1 to 5** enemy names (strings).

### `advantage`

Which side has the advantage at the start of the battle. Must be one of these integers:

| Value | Meaning          |
|-------|------------------|
| `1`   | SEES advantage   |
| `0`   | No advantage     |
| `-1`  | Shadow advantage |

The advantage decides the turn order:

- **SEES advantage:** every SEES member acts first, fastest (highest AGI) first, then every Shadow, fastest first.
- **No advantage:** everyone acts in a single order by AGI, from highest to lowest.
- **Shadow advantage:** every Shadow acts first, then every SEES member, each side fastest first.

A SEES member's AGI comes from their equipped persona's `stats`. A Shadow's AGI comes from `data/enemy-data.json`.

## Name rules

Names must match the data files exactly, including capitalization and spacing:

- Skill names must match a skill's name in `data/skill-data.json`, for example `"Agi"` or `"Power Slash"`.
- Enemy names must match a key in `data/enemy-data.json`, for example `"Steel Gigas"`.

## Dead states

For the puzzle to be solvable, every enemy needs at least one weakness that some skill or normal attack in the input can hit. A state where that is not true is a **dead state**: at least one enemy can never be knocked down, so the goal (every enemy down) can't be reached from it.

An enemy counts as knockable if any SEES member can hit one of its weaknesses with:

- their normal attack, or
- a damaging skill of **any** of their personas (for the protagonist, all personas in `personas`, not just the equipped one).

Only `Weak` resistances count as weaknesses. Non-damaging skills (ailment, recovery, support, special, passive) never count. SP costs are not considered.

Some enemies, such as `"Adamant Beetle"`, have no weaknesses at all, so any input that includes them is always a dead state.

A dead state is not an input error: the input itself is valid, but there is nothing to search for. The program prints the following and exits with status 1 without running the search:

```
Dead state reached, at least one shadow cannot be knocked down with the current setup.
```

## Example

```json
{
  "personas": [
    {
      "name": "High Pixie",
      "stats": [11, 20, 10, 13, 13],
      "skills": ["Arrow Rain", "Mabufu", "Media", "Bufula"]
    },
    {
      "name": "Hua Po",
      "stats": [8, 21, 13, 17, 11],
      "skills": ["Maragi", "Agilao", "Fire Boost"]
    }
  ],
  "party": [
    {
      "name": "Yukari",
      "persona": "Io",
      "stats": [14, 22, 7, 14, 14],
      "skills": ["Garu", "Dia", "Magaru"]
    },
    {
      "name": "Junpei",
      "persona": "Hermes",
      "stats": [22, 7, 14, 22, 7],
      "skills": ["Power Slash", "Agi", "Bash"]
    },
    {
      "name": "Akihiko",
      "persona": "Polydeuces",
      "stats": [17, 14, 13, 16, 10],
      "skills": ["Zio", "Sonic Punch", "Mazio"]
    }
  ],
  "enemies": ["Steel Gigas", "Jealous Cupid", "Maniacal Book", "Dark Eagle"],
  "advantage": 1
}
```

## Errors

The whole input is checked as soon as it is read, before anything is built. If it breaks any of these rules (including an unknown skill, enemy or party member name, or a party member listed twice), the program prints an `Invalid input: ...` message that names the entry and the rule that was broken (for example `party[1].skills[2]: skill 'Agii' not found in the skill data.`), then exits with status 1.
