"""The heuristic must never overestimate: A* has to find exactly what uniform-cost search (h = 0) finds."""
import glob
import json
import random

import pytest

from conftest import ROOT, load_state, solve
from heuristic import Heuristic

EASY_AND_MEDIUM = sorted(glob.glob(str(ROOT / "battles" / "easy" / "*.json")) +
                         glob.glob(str(ROOT / "battles" / "medium" / "*.json")))
HARD = sorted(glob.glob(str(ROOT / "battles" / "hard" / "*.json")))


def best(state_factory):
    sp, actions, _, alg = solve(state_factory())
    return (sp, actions), alg.get_expanded_node_count()


def compare(path, monkeypatch):
    astar, astar_expanded = best(lambda: load_state(path))
    with monkeypatch.context() as m:
        m.setattr(Heuristic, "evaluate", staticmethod(lambda state: 0))
        ucs, ucs_expanded = best(lambda: load_state(path))
    assert astar == ucs
    assert astar_expanded <= ucs_expanded


@pytest.mark.parametrize("path", EASY_AND_MEDIUM, ids=lambda p: p.split("battles/")[1])
def test_astar_matches_uniform_cost(path, monkeypatch):
    compare(path, monkeypatch)


@pytest.mark.slow
@pytest.mark.parametrize("path", HARD, ids=lambda p: p.split("battles/")[1])
def test_astar_matches_uniform_cost_hard(path, monkeypatch):
    compare(path, monkeypatch)


def test_goal_state_has_zero_estimate():
    state = load_state(ROOT / "bin" / "input.json")
    for e in state.enemies:
        e.down = True
    assert Heuristic.evaluate(state) == 0


@pytest.mark.parametrize("path", EASY_AND_MEDIUM + HARD, ids=lambda p: p.split("battles/")[1])
def test_start_estimate_is_at_most_best_cost(path):
    """Cheap admissibility check at the start state, using the known best SP."""
    from test_battles import EXPECTED
    name = path.split("battles/")[1][:-5]
    state = load_state(path)
    assert Heuristic.evaluate(state) <= EXPECTED[name][0]


@pytest.mark.slow
def test_random_battles_match_uniform_cost(make_state, monkeypatch):
    """Random battles built from the example battles' personas, party members and enemies."""
    personas, party, enemies = {}, {}, set()
    for f in glob.glob(str(ROOT / "battles" / "*" / "*.json")):
        data = json.loads(open(f).read())
        personas.update({p["name"]: p for p in data["personas"]})
        party.update({m["name"]: m for m in data["party"]})
        enemies.update(data["enemies"])
    personas, party, enemies = list(personas.values()), list(party.values()), sorted(enemies)

    rng = random.Random(1)   # fixed: the same battles every run
    checked = 0
    while checked < 20:
        data = {
            "personas": rng.sample(personas, rng.randint(2, 4)),
            "party": rng.sample(party, rng.randint(0, 2)),
            "enemies": rng.sample(enemies, rng.randint(1, 3)),
            "advantage": rng.choice([1, 0, -1]),
        }
        if make_state(data).is_dead_state():
            continue
        checked += 1
        astar = solve(make_state(data))[:2]
        with monkeypatch.context() as m:
            m.setattr(Heuristic, "evaluate", staticmethod(lambda state: 0))
            ucs = solve(make_state(data))[:2]
        assert astar == ucs, data
