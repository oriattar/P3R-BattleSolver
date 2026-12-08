"""End-to-end: run `python src/main.py` like a user would (README, "Running")."""
import subprocess
import sys

from conftest import ROOT


def run(*args):
    return subprocess.run([sys.executable, "src/main.py", *args], cwd=ROOT,
                          capture_output=True, text=True, timeout=120)


def test_default_input():
    result = run()
    assert result.returncode == 0
    assert "Total cost: 18 SP." in result.stdout
    assert "Nodes expanded:" in result.stdout


def test_input_file_argument():
    result = run("battles/easy/easy_2.json")
    assert result.returncode == 0
    assert "Total cost: 7 SP." in result.stdout


def test_missing_input_file_exits_with_1():
    result = run("does-not-exist.json")
    assert result.returncode == 1
    assert "Invalid input: Input file 'does-not-exist.json' not found." in result.stderr


def test_dead_state_exits_with_1(write_input, base_input):
    base_input["enemies"].append("Adamant Beetle")
    result = run(str(write_input(base_input)))
    assert result.returncode == 1
    assert "Dead state reached" in result.stdout
    assert "Total cost" not in result.stdout
