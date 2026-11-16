from parser import Parser
import utils
from loader import Loader


def main():
    parser = Parser("data/enemy-data.json", "data/skill-data.json")
    loader = Loader(parser)
    state = loader.create_init_state()
    print(state)


if __name__ == "__main__":
    main()
    