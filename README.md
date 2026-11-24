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

**Shift.** During a One More, a character can pass the action to another SEES member instead of acting again. The receiving member acts immediately and keeps their normal place in the turn order. The character who shifted goes to the back. A Shift chain can't return to anyone who has already shifted in it, and a character can't shift to themselves.

**Persona switching.** The protagonist can switch to another of his personas once per turn. Switching costs nothing, and he then acts again with the new persona's skills. The switch becomes available again once his turn ends. Switching during a One More cancels that One More, so he can no longer Shift afterwards.

**Shadow turns.** A Shadow that is down gets back up on its turn. Shadow attacks don't affect the puzzle.

**Cost.** Each action costs the SP of the skill used. Physical skills, which cost HP in the game, count as 0, and so do normal attacks, Shift and persona switching.

## The AI

The AI uses heuristic search to find a sequence of actions that brings a battle from its starting position to an All-Out Attack. It uses each character's skills and each enemy's weaknesses and resistances to decide which actions to explore first.

## Running

Run the program from the project root (it needs Python 3.10 or later):

```bash
python src/main.py
```

It reads the input from `bin/input.json`, checks it, and prints the starting state of the battle: the protagonist and their personas, the party, the enemies with their weaknesses and resistances, the advantage, and the turn order. The search itself is still being built.

## Input

The program reads its input from `bin/input.json`. The path is relative, so run the program from the project root.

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

A dead state is not an input error: the input is still accepted and the initial state is printed. After it, the program prints:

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
