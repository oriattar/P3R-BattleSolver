import json
import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))   # the project uses flat imports (from parser import Parser)

from parser import Parser  # noqa: E402
from loader import Loader  # noqa: E402
import search  # noqa: E402

ENEMY_DATA = str(ROOT / "data" / "enemy-data.json")
SKILL_DATA = str(ROOT / "data" / "skill-data.json")


def load_state(input_path):
    """Build the initial State for an input file, exactly as main.py does."""
    random.seed(0)   # Shadow turns pick random targets; keep runs repeatable
    return Loader(Parser(ENEMY_DATA, SKILL_DATA, str(input_path))).create_init_state()


def solve(state):
    """Run the search. Returns (sp, number_of_actions, path, algorithm)."""
    alg = search.SearchAlgorithm(state)
    result = alg.search()
    assert result is not None, "search found no solution"
    path, sp = result
    return sp, len(path) - 1, path, alg   # path[0] is the "Battle begins" header


@pytest.fixture
def make_state(tmp_path):
    """Build a State from an input dict (written to a temporary file and loaded normally)."""
    def _make(data):
        path = tmp_path / "input.json"
        path.write_text(json.dumps(data))
        return load_state(path)
    return _make


@pytest.fixture
def write_input(tmp_path):
    """Write an input dict to a temporary file and return its path."""
    def _write(data):
        path = tmp_path / "input.json"
        path.write_text(json.dumps(data))
        return path
    return _write


@pytest.fixture
def base_input():
    """A fresh copy of bin/input.json, safe to modify."""
    return json.loads((ROOT / "bin" / "input.json").read_text())


# ---- small builders for hand-made battles ----

def persona(name, skills, stats=(10, 10, 10, 10, 10)):
    return {"name": name, "stats": list(stats), "skills": list(skills)}


def member(name, persona_name, skills, stats=(5, 5, 5, 5, 5)):
    return {"name": name, "persona": persona_name, "stats": list(stats), "skills": list(skills)}


def battle(personas, enemies, party=(), advantage=1):
    return {"personas": list(personas), "party": list(party), "enemies": list(enemies), "advantage": advantage}


def find(neighbors, *words):
    """The single neighbor whose description contains all the given words."""
    matches = [n for n in neighbors if all(w in n[0] for w in words)]
    assert len(matches) == 1, f"expected one action matching {words}, got {[m[0] for m in matches]}"
    return matches[0]


def enemy(state, name):
    return next(e for e in state.enemies if e.name == name)
