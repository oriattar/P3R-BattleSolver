import sys
import time
from tracemalloc import start

from parser import Parser, InputError
from loader import Loader
import search
from search import SearchAlgorithm


def main():
    parser = Parser("data/enemy-data.json", "data/skill-data.json")
    try:
        loader = Loader(parser)
    except InputError as e:
        print(e, file=sys.stderr)
        sys.exit(1)

    # Input is valid past this point; any other exception is a bug and keeps its traceback.
    state = loader.create_init_state()
    if state.is_dead_state():
        print("Dead state reached, at least one shadow cannot be knocked down with the current setup.")
        sys.exit(1)
    
    search =SearchAlgorithm(state)

    start_time = time.perf_counter()
    res = search.search()
    elapsed = time.perf_counter() - start_time

    path, cost = res[0], res[1] if res else ([], 0)

    if path == []:
        print("No solution found.")
        sys.exit(1)
    
    print_search_result(path, cost)
    print("\nPerformance Notes\n===============:")
    print("Node generated:", search.get_generated_node_count())
    print("Node expanded:", search.get_expanded_node_count())
    print("Search time:", elapsed)

def print_search_result(path,cost):
    for step in path:
        print(step)
    print("Total cost:", str(cost) + " SP.")
if __name__ == "__main__":
    main()
    