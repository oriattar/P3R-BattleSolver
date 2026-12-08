"""Copying, comparing and the finiteness of states (CLAUDE.md, "Copying states for search")."""
from collections import Counter, deque

import pytest

from conftest import ROOT, load_state
from shadow import Shadow


@pytest.fixture
def state():
    return load_state(ROOT / "bin" / "input.json")


def test_clone_is_equal_and_hashes_equal(state):
    clone = state.clone()
    assert clone == state and hash(clone) == hash(state)


def test_clone_has_its_own_enemies_and_protagonist(state):
    clone = state.clone()
    clone.enemies[0].down = True
    clone.protagonist.can_switch_persona = False
    assert not state.enemies[0].is_down()
    assert state.protagonist.can_switch_persona


def test_clone_turn_order_points_to_its_own_objects(state):
    clone = state.clone()
    for actor in clone.turn_order:
        if isinstance(actor, Shadow):
            assert any(actor is e for e in clone.enemies)
            assert not any(actor is e for e in state.enemies)
        elif actor.name == clone.protagonist.name:
            assert actor is clone.protagonist


def test_party_is_shared_between_clones(state):
    clone = state.clone()
    assert clone.party is state.party


def test_states_differing_only_in_switch_flag_are_different(state):
    a, b = state.clone(), state.clone()
    b.protagonist.can_switch_persona = False
    assert a != b and hash(a) != hash(b)


def test_states_differing_only_in_down_flags_are_different(state):
    a, b = state.clone(), state.clone()
    b.enemies[0].down = True
    assert a != b


@pytest.mark.slow
def test_state_space_is_finite_with_one_entry_per_actor(state):
    """Explore every reachable state. Each actor appears once in the turn order,
    plus one extra entry only for a member acting out of turn after a Shift."""
    actors = Counter(a.name for a in state.turn_order)
    seen, queue = {state}, deque([state])
    while queue:
        current = queue.popleft()
        names = Counter(a.name for a in current.turn_order)
        extra = names - actors
        assert not (actors - names), "an actor disappeared from the turn order"
        assert set(extra) == current.shifted_in and all(v == 1 for v in extra.values())
        if current.is_goal_state():
            continue
        for _, child, _, _ in current.generate_neighbors():
            if child not in seen:
                seen.add(child)
                queue.append(child)
        assert len(seen) < 10_000, "state space keeps growing"
    assert len(seen) > 100   # sanity check: the exploration actually ran
