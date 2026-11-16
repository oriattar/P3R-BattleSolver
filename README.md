# Persona 3 Reload Battle Input

The program reads its input from `bin/input.json`. The path is relative, so run the program from the project root.

## Input format

The input is a JSON object with three keys: `personas`, `party` and `enemies`.

### `personas`

A list of **1 to 12** personas. Each persona is an object with:

| Field    | Type             | Description                                      |
|----------|------------------|--------------------------------------------------|
| `name`   | string           | The persona's name.                              |
| `stats`  | list of 5 numbers | `[STR, MAG, END, AGI, LUC]`, in this order.     |
| `skills` | list of strings  | Up to **8** skill names.                         |

### `party`

A list of **up to 3** party members. Each member is an object with:

| Field     | Type            | Description                              |
|-----------|-----------------|------------------------------------------|
| `name`    | string          | The party member's name.                 |
| `persona` | string          | The name of the member's persona.        |
| `stats`   | list of 5 numbers | `[STR, MAG, END, AGI, LUC]`, in this order. |
| `skills`  | list of strings | Up to **8** skill names.                 |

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
