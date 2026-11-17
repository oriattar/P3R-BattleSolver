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

The input is a JSON object with three keys: `personas`, `party` and `enemies`.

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

## Name rules

Names must match the data files exactly, including capitalization and spacing:

- Skill names must match a skill's name in `data/skill-data.json`, for example `"Agi"` or `"Power Slash"`.
- Enemy names must match a key in `data/enemy-data.json`, for example `"Adamant Beetle"`.

## Example

```json
{
  "personas": [
    {
      "name": "Orpheus",
      "stats": [3, 2, 2, 2, 1],
      "skills": ["Agi", "Bash"]
    },
    {
      "name": "Pixie",
      "stats": [2, 4, 2, 3, 2],
      "skills": ["Zio", "Garu"]
    }
  ],
  "party": [
    {
      "name": "Yukari",
      "persona": "Io",
      "stats": [3, 5, 3, 4, 3],
      "skills": ["Garu"]
    },
    {
      "name": "Junpei",
      "persona": "Hermes",
      "stats": [5, 3, 4, 3, 3],
      "skills": ["Agi", "Power Slash"]
    },
    {
      "name": "Akihiko",
      "persona": "Polydeuces",
      "stats": [6, 3, 4, 4, 2],
      "skills": ["Zio", "Sonic Punch"]
    }
  ],
  "enemies": ["Adamant Beetle", "Venus Eagle"]
}
```

## Errors

If the input breaks any of these rules, the program stops with a `ValueError` that says which rule was broken.
