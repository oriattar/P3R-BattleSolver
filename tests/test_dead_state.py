"""Dead states (README, "Dead states")."""
from conftest import ROOT, battle, load_state, member, persona, solve


def test_example_input_is_not_dead():
    assert not load_state(ROOT / "bin" / "input.json").is_dead_state()


def test_enemy_without_weakness_is_dead(make_state, base_input):
    base_input["enemies"].append("Adamant Beetle")   # has no weaknesses at all
    assert make_state(base_input).is_dead_state()


def test_nobody_can_hit_the_weakness_is_dead(make_state):
    data = battle([persona("High Pixie", ["Bufula"])], ["Maniacal Book"],   # weak to Fire only
                  party=[member("Yukari", "Io", ["Garu"])])
    assert make_state(data).is_dead_state()


def test_weakness_reachable_only_by_switching_is_not_dead(make_state):
    """Only the unequipped Hua Po can hit Maniacal Book, which is enough because switching is a legal action."""
    data = battle([persona("High Pixie", ["Bufula"]), persona("Hua Po", ["Agilao"])], ["Maniacal Book"],
                  party=[member("Yukari", "Io", ["Garu"])])
    state = make_state(data)
    assert not state.is_dead_state()
    _, _, path, _ = solve(state)
    assert any("switches to Hua Po" in step for step in path)
