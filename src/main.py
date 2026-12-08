import sys
import time

from parser import Parser, InputError
from loader import Loader
from search import SearchAlgorithm

FILE_PATH_ARGUMENT = 1

def main():
    input_path = sys.argv[FILE_PATH_ARGUMENT] if len(sys.argv) > FILE_PATH_ARGUMENT else "bin/input.json"
    parser = Parser("data/enemy-data.json", "data/skill-data.json", input_path)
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

    if res is None:
        print("No solution found.")
        sys.exit(1)
        
    path, cost = res[0], res[1]

    
    
    print_search_result(path, cost)
    print("\nPerformance Notes\n===============:")
    print("Nodes generated:", search.get_generated_node_count())
    print("Nodes expanded:", search.get_expanded_node_count())
    print("Search time:", elapsed)

def print_search_result(path,cost):
    for step in path:
        print(step)
    print("Total cost:", str(cost) + " SP.")
if __name__ == "__main__":
    main()
    