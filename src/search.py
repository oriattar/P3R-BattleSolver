import heapq
import itertools
import heuristic

SP_WEIGHT = 100000
ACTION_WEIGHT = 100
class SearchNode:
    def __init__(self, state,data, cost,wasted, parent=None):
        self.data = data
        self.state = state
        self.parent = parent

        step = cost * SP_WEIGHT + ACTION_WEIGHT + (1 if wasted else 0)
        self.g = (parent.g if parent else 0) + step
        self.h = heuristic.Heuristic.evaluate(state) * SP_WEIGHT
        self.f = self.g + self.h

    def __lt__(self, other):
        return self.f < other.f or (self.f == other.f and self.h < other.h)

    def __eq__(self, value):
        return self.state == value.state and self.g == value.g and self.h == value.h and self.f == value.f and self.data == value.data and self.parent == value.parent

    def __hash__(self):
        return hash((self.state, self.g, self.h, self.f, self.data, self.parent))

class SearchAlgorithm:
    def __init__(self,init_state):
        self.generated_counter = 0
        self.expanded_counter = 0
        self.init_state = init_state
        self.counter = itertools.count()
    def create_open_set(self):
        return {"heap": [], "best_g_seen": {}}

    def create_closed_set(self):
        return {}  

    def add_to_open(self, node, open_set):
        open_set["best_g_seen"][node.state] = node.g
        heapq.heappush(open_set["heap"], (node.f, node.h,heuristic.Heuristic.tie_breaker_value(node.state), next(self.counter), node))

    def open_not_empty(self, open_set):
        return len(open_set["best_g_seen"]) > 0

    def get_best(self, open_set):
        while True:
            _, _, _, _, node = heapq.heappop(open_set["heap"])
            if open_set["best_g_seen"].get(node.state) == node.g:  # otherwise it's an outdated copy
                del open_set["best_g_seen"][node.state]
                return node
    def add_to_closed(self, node, closed_set):
        closed_set[node.state] = node.g

    def duplicate_in_open(self, node, open_set):
        g = open_set["best_g_seen"].get(node.state)
        return g is not None and g <= node.g

    def duplicate_in_closed(self, node, closed_set):
        g = closed_set.get(node.state)
        return g is not None and g <= node.g
    def get_generated_node_count(self):
        return self.generated_counter

    def get_expanded_node_count(self):
        return self.expanded_counter
    
    def search(self):
        open = self.create_open_set()
        closed = self.create_closed_set()
        starting_node= SearchNode(self.init_state,"Battle begins:\n=============", 0, False, None)

        self.add_to_open(starting_node, open)

        while self.open_not_empty(open):
            current = self.get_best(open)
            if(current.state.is_goal_state()):
                return self.reconstruct_path(current)
            
            self.add_to_closed(current, closed)
            self.expanded_counter += 1

            for data,child_state,cost,wasted in current.state.generate_neighbors():
                child_node = SearchNode(child_state, data, cost, wasted, current)
                self.generated_counter += 1
                if not self.duplicate_in_closed(child_node, closed) and not self.duplicate_in_open(child_node, open):
                    self.add_to_open(child_node, open)

    def reconstruct_path(self, node):
        path = []
        found = node
        while node:
            path.append(node.data)
            node = node.parent
        path.reverse()
        return (path, found.g // SP_WEIGHT)