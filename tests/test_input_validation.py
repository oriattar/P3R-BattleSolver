"""Input rules (README, "Input format" and "Errors"). Every violation must raise InputError naming the problem."""
import pytest

from conftest import ENEMY_DATA, SKILL_DATA
from loader import Loader
from parser import InputError, Parser


def load(path):
    return Loader(Parser(ENEMY_DATA, SKILL_DATA, str(path)))


def rejects(write_input, data, message):
    with pytest.raises(InputError) as err:
        load(write_input(data))
    assert str(err.value).startswith("Invalid input:")
    assert message in str(err.value)


def test_example_input_is_valid(write_input, base_input):
    load(write_input(base_input))


@pytest.mark.parametrize("key", ["personas", "party", "enemies", "advantage"])
def test_missing_key(write_input, base_input, key):
    del base_input[key]
    rejects(write_input, base_input, f"missing required key '{key}'")


def test_unknown_skill(write_input, base_input):
    base_input["party"][1]["skills"][1] = "Agii"
    rejects(write_input, base_input, "party[1].skills[1]: skill 'Agii' not found")


def test_unknown_enemy(write_input, base_input):
    base_input["enemies"][0] = "Not A Shadow"
    rejects(write_input, base_input, "enemies[0]: enemy 'Not A Shadow' not found")


def test_unknown_party_member(write_input, base_input):
    base_input["party"][0]["name"] = "Fuuka"
    rejects(write_input, base_input, "unknown party member 'Fuuka'")


def test_protagonist_in_party(write_input, base_input):
    base_input["party"][0]["name"] = "Makoto"
    rejects(write_input, base_input, "is the protagonist and must not be in 'party'")


def test_duplicate_party_member(write_input, base_input):
    base_input["party"][1]["name"] = base_input["party"][0]["name"]
    rejects(write_input, base_input, "appears in 'party' more than once")


def test_too_many_party_members(write_input, base_input):
    base_input["party"].append(dict(base_input["party"][0], name="Mitsuru"))
    rejects(write_input, base_input, "'party' must be a list of up to 3 members")


def test_too_many_enemies(write_input, base_input):
    base_input["enemies"] = ["Steel Gigas"] * 6
    rejects(write_input, base_input, "'enemies' must be a list of 1 to 5 enemy names")


def test_no_personas(write_input, base_input):
    base_input["personas"] = []
    rejects(write_input, base_input, "'personas' must be a list of 1 to 12 personas")


def test_wrong_number_of_stats(write_input, base_input):
    base_input["personas"][0]["stats"] = [1, 2, 3]
    rejects(write_input, base_input, "personas[0].stats must be a list of 5 numbers")


def test_too_many_skills(write_input, base_input):
    base_input["personas"][0]["skills"] = ["Agi"] * 9
    rejects(write_input, base_input, "personas[0].skills must be a list of up to 8 skill names")


@pytest.mark.parametrize("value", [2, "1", True, None])
def test_bad_advantage(write_input, base_input, value):
    base_input["advantage"] = value
    rejects(write_input, base_input, "'advantage' must be 1 (SEES), 0 (none) or -1 (Shadow)")


def test_missing_file(tmp_path):
    with pytest.raises(InputError, match="not found"):
        load(tmp_path / "does-not-exist.json")


def test_invalid_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{ not json")
    with pytest.raises(InputError, match="is not valid JSON"):
        load(path)
