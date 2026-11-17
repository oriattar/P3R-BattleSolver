# Persona 3 Reload Battle Puzzle Solver

This project turns the battle system of *Persona 3 Reload* into a puzzle and builds an AI that solves it with heuristic search.

## The puzzle

In Persona 3 Reload, hitting an enemy with an element it is weak to knocks it down. Once every enemy on the field is down, the party can launch an **All-Out Attack**.

The puzzle treats a battle as a sequence of states:

- **Start state:** the protagonist, the party and the enemies as given in the input. Every enemy is standing.
- **Actions:** on each turn, a character uses a skill or a normal attack against the enemies. The protagonist can also switch to another of their personas to gain access to different skills.
- **Goal state:** every enemy is down, so the All-Out Attack is available.

A solution is a sequence of actions that leads from the start state to the goal state.

## The AI

The AI uses heuristic search to find a sequence of actions that brings a battle from its starting position to an All-Out Attack. It uses each character's skills and each enemy's weaknesses and resistances to decide which actions to explore first.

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

For the puzzle to be solvable, every enemy needs at least one weakness that some skill or normal attack in the input can hit. Some enemies, such as `"Adamant Beetle"`, have no weaknesses at all and can never be knocked down.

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

If the input breaks any of these rules, the program stops with a `ValueError` that says which rule was broken.
