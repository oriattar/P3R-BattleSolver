"""Battle rules from README.md ("Battle rules"), checked on small hand-made battles.

With SEES advantage and an empty party, Makoto (the protagonist) always acts first.
"""
from conftest import battle, enemy, find, member, persona


def actor_names(state):
    return [a.name for a in state.turn_order]


# ---------------- knockdowns and One More ----------------

def test_new_knockdown_grants_one_more(make_state):
    state = make_state(battle([persona("Hua Po", ["Agilao"])], ["Maniacal Book", "Steel Gigas"]))
    desc, child, cost = find(state.generate_neighbors(), "Agilao", "Maniacal Book")
    assert "One More!" in desc
    assert child.is_in_1_more()
    assert child.turn_order[0] is child.protagonist
    assert enemy(child, "Maniacal Book").is_down()
    assert cost > 0 and not child.is_wasted()


def test_hitting_a_downed_enemy_grants_no_one_more(make_state):
    state = make_state(battle([persona("Hua Po", ["Agilao"])], ["Maniacal Book", "Steel Gigas"]))
    enemy(state, "Maniacal Book").down = True
    desc, child, _ = find(state.generate_neighbors(), "Agilao", "Maniacal Book")
    assert "One More!" not in desc
    assert not child.is_in_1_more()
    assert child.turn_order[-1] is child.protagonist   # turn over: back of the queue
    assert child.is_wasted()


def test_miss_ends_turn_and_is_wasted(make_state):
    state = make_state(battle([persona("Hua Po", ["Agilao"])], ["Maniacal Book", "Steel Gigas"]))
    desc, child, cost = find(state.generate_neighbors(), "Agilao", "Steel Gigas")
    assert "WEAK!" not in desc
    assert not child.is_in_1_more()
    assert child.turn_order[-1] is child.protagonist
    assert child.is_wasted()


def test_normal_attack_costs_nothing(make_state):
    state = make_state(battle([persona("Hua Po", ["Agilao"])], ["Cowardly Maya"]))   # weak to Slash
    desc, child, cost = find(state.generate_neighbors(), "attacks Cowardly Maya")
    assert cost == 0 and "One More!" in desc and not child.is_wasted()


# ---------------- skills ----------------

def test_multi_target_skill_is_one_action_with_one_one_more(make_state):
    state = make_state(battle([persona("High Pixie", ["Mabufu"])],
                              ["Jealous Cupid", "Merciless Maya", "Steel Gigas"]))   # first two weak to Ice
    mabufu = [n for n in state.generate_neighbors() if "Mabufu" in n[0]]
    assert len(mabufu) == 1
    desc, child, _ = mabufu[0]
    assert "on all foes" in desc and desc.count("One More!") == 1
    assert enemy(child, "Jealous Cupid").is_down() and enemy(child, "Merciless Maya").is_down()
    assert not enemy(child, "Steel Gigas").is_down()
    assert child.is_in_1_more() and actor_names(child).count("Makoto") == 1
    assert not child.is_wasted()


def test_non_damaging_skills_are_never_used(make_state):
    state = make_state(battle([persona("High Pixie", ["Media", "Tarukaja", "Bufula"])], ["Jealous Cupid"]))
    descs = [n[0] for n in state.generate_neighbors()]
    assert not any("Media" in d or "Tarukaja" in d for d in descs)
    assert any("Bufula" in d for d in descs)


# ---------------- Shift ----------------

def shift_setup(make_state):
    data = battle([persona("Hua Po", ["Agilao"], stats=(10, 10, 10, 20, 10))],   # Makoto is fastest
                  ["Maniacal Book", "Dark Eagle"],
                  party=[member("Yukari", "Io", ["Garu"])])
    state = make_state(data)
    _, one_more, _ = find(state.generate_neighbors(), "Agilao", "Maniacal Book")
    return state, one_more


def test_no_shift_without_one_more(make_state):
    state, _ = shift_setup(make_state)
    assert not any(" shifts to " in n[0] for n in state.generate_neighbors())


def test_shift_offered_during_one_more_but_not_to_self(make_state):
    _, one_more = shift_setup(make_state)
    shifts = [n[0] for n in one_more.generate_neighbors() if " shifts to " in n[0]]
    assert shifts == ["Makoto shifts to Yukari."]


def test_shifted_member_acts_now_and_keeps_normal_turn(make_state):
    state, one_more = shift_setup(make_state)
    actors = len(state.turn_order)
    _, shifted, cost = find(one_more.generate_neighbors(), "shifts to Yukari")
    assert cost == 0 and not shifted.is_wasted()
    assert shifted.turn_order[0].name == "Yukari"
    assert actor_names(shifted).count("Yukari") == 2          # acting now + her normal entry
    assert shifted.turn_order[-1] is shifted.protagonist      # the shifter goes to the back
    assert len(shifted.turn_order) == actors + 1
    assert shifted.shifted_in == {"Yukari"}

    # Yukari's extra action ends without a knockdown: she is NOT re-queued (her normal entry remains)
    _, after, _ = find(shifted.generate_neighbors(), "Yukari attacks Dark Eagle")
    assert actor_names(after).count("Yukari") == 1
    assert len(after.turn_order) == actors
    assert after.shifted_in == set()


# ---------------- persona switching ----------------

def switch_setup(make_state):
    return make_state(battle([persona("High Pixie", ["Bufula"]), persona("Hua Po", ["Agilao"])],
                             ["Maniacal Book"]))   # weak to Fire: only Hua Po can knock it down


def test_switch_offers_every_other_persona(make_state):
    state = switch_setup(make_state)
    switches = [n[0] for n in state.generate_neighbors() if " switches to " in n[0]]
    assert switches == ["Makoto switches to Hua Po."]


def test_after_switching_protagonist_acts_again_with_new_persona(make_state):
    state = switch_setup(make_state)
    _, switched, cost = find(state.generate_neighbors(), "switches to Hua Po")
    assert cost == 0 and not switched.is_wasted()
    assert switched.turn_order[0] is switched.protagonist
    assert switched.protagonist.equipped_persona.name == "Hua Po"
    assert not switched.protagonist.can_switch_persona
    assert state.protagonist.equipped_persona.name == "High Pixie"   # original state untouched
    neighbors = switched.generate_neighbors()
    assert not any(" switches to " in n[0] for n in neighbors)       # once per turn
    assert any("Agilao" in n[0] for n in neighbors)


def test_switch_available_again_after_turn_ends(make_state):
    state = switch_setup(make_state)
    _, switched, _ = find(state.generate_neighbors(), "switches to Hua Po")
    _, ended, _ = find(switched.generate_neighbors(), "Makoto attacks Maniacal Book")   # Slash: no knockdown
    assert ended.protagonist.can_switch_persona


# ---------------- Shadows ----------------

def test_downed_shadow_gets_back_up_on_its_turn(make_state):
    state = make_state(battle([persona("Hua Po", ["Agilao"])], ["Maniacal Book"], advantage=-1))
    assert state.turn_order[0].name == "Maniacal Book"   # Shadow advantage: the Shadow acts first
    enemy(state, "Maniacal Book").down = True
    (desc, child, cost), = state.generate_neighbors()
    assert "gets back up" in desc
    assert not enemy(child, "Maniacal Book").is_down()
    assert cost == 0 and not child.is_wasted()
