"""The example battles must keep their best solutions (README, "Example battles")."""
import pytest

from conftest import ROOT, load_state, solve

# battle -> (best SP, number of actions)
EXPECTED = {
    "easy/easy_1": (0, 1),
    "easy/easy_2": (7, 4),
    "easy/easy_3": (7, 6),
    "medium/medium_1": (10, 6),
    "medium/medium_2": (15, 10),
    "medium/medium_3": (18, 7),
    "medium/medium_4": (18, 3),
    "hard/hard_1": (21, 15),
    "hard/hard_2": (18, 11),
    "hard/hard_3": (14, 16),
}


def _params():
    for name, expected in EXPECTED.items():
        marks = [pytest.mark.slow] if name.startswith("hard") else []
        yield pytest.param(name, expected, id=name, marks=marks)


@pytest.mark.parametrize("name, expected", list(_params()))
def test_best_solution(name, expected):
    state = load_state(ROOT / "battles" / f"{name}.json")
    assert not state.is_dead_state()
    sp, actions, path, _ = solve(state)
    assert (sp, actions) == expected


def test_bin_input_matches_medium_3():
    sp, actions, _, _ = solve(load_state(ROOT / "bin" / "input.json"))
    assert (sp, actions) == EXPECTED["medium/medium_3"]


def test_bin_input_solution_has_no_wasted_attacks():
    """The best path for bin/input.json chains Shifts instead of filler attacks."""
    _, _, path, _ = solve(load_state(ROOT / "bin" / "input.json"))
    actions = path[1:]
    assert all("WEAK!" in a or " shifts to " in a for a in actions), actions
