import sys

from parser import Parser, InputError
from loader import Loader


def main():
    parser = Parser("data/enemy-data.json", "data/skill-data.json")
    try:
        loader = Loader(parser)
    except InputError as e:
        print(e, file=sys.stderr)
        sys.exit(1)

    # Input is valid past this point; any other exception is a bug and keeps its traceback.
    state = loader.create_init_state()
    print(state)
    if state.is_dead_state():
        print("Dead state reached, at least one shadow cannot be knocked down with the current setup.")


if __name__ == "__main__":
    main()
    