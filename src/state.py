from collections import deque
import queue
import utils


class State:
    def __init__(self, protagonist, party, enemies, advantage):
        self.protagonist = protagonist
        self.party = party
        self.enemies = enemies
        self.advantage = advantage
        self.is_in_1_more = False

        self.turn_order = deque()
        players = [self.protagonist] + list(self.party.values())
        shadow_copy = self.enemies.copy()

        if advantage == "SEES advantage":
            while players:
                fastest = utils.find_fastest(players)
                self.turn_order.append(fastest)
            while shadow_copy:
                fastest = utils.find_fastest(shadow_copy)
                self.turn_order.append(fastest)
        elif advantage == "Shadow advantage":
            while shadow_copy:
                fastest = utils.find_fastest(shadow_copy)
                self.turn_order.append(fastest)
            while players:
                fastest = utils.find_fastest(players)
                self.turn_order.append(fastest)
        else:
            temp = players + shadow_copy #Combines the list to construct the turn order when there is no advantage
            while temp:
                fastest = utils.find_fastest(temp)
                self.turn_order.append(fastest)

    #state is defined by enemey status, turn order, and 1-more status, other values can use same ref.
    def clone(self):
        enemies_clone = [enemy.clone() for enemy in self.enemies]
        res = State(self.protagonist, self.party, enemies_clone, self.advantage)

        # Copy the turn order, replacing old enemy references with their clones
        mapping = {id(old): new for old, new in zip(self.enemies, enemies_clone)}
        res.turn_order = deque(mapping.get(id(a), a) for a in self.turn_order)
        res.is_in_1_more = self.is_in_1_more
        return res

    def is_goal_state(self):
        for enemy in self.enemies:
            if not enemy.is_down():
                return False
        return True

    #if an enemy cannot be knocked down by the protagonist or any party member, the state is considered dead
    def is_dead_state(self):
        knockable = 0
        for enemy in self.enemies:
            if self.protagonist.can_knock_down(enemy):
                knockable += 1
            else:
                for member in self.party.values():
                    if member.can_knock_down(enemy):
                        knockable += 1
                        break
        return knockable != len(self.enemies)

    def apply_1_more(self, member):
        self.turn_order.appendleft(member)
        self.is_in_1_more = True

    def shift_phase(self,dst):
        if self.is_in_1_more:
            self.turn_order.appendleft(dst)
            self.is_in_1_more = False
    
    def push_back_to_turn_order(self, actor):
        self.turn_order.append(actor)

    #neighbors will be return as a list of tuples (action(str), resulting_state,cost in sp)
    def generate_neighbors(self):
        neighbors = []
        currentActor = self.turn_order.popleft()    

    def __str__(self):
        lines = ["=== Protagonist ===  (* = equipped persona)"]
        lines.append(str(self.protagonist))

        lines.append("\n=== Party ===")
        lines += [str(character) for character in self.party.values()]

        lines.append("\n=== Enemies ===")
        lines += [str(e) for e in self.enemies]
        lines.append(f"\n=== Advantage ===\n{self.advantage}")

        lines.append("\n=== Turn Order ===")
        # .queue is the Queue's underlying deque; reading it doesn't remove anything
        for i, actor in enumerate(self.turn_order, start=1):
            side = "Shadow" if actor in self.enemies else "SEES"
            lines.append(f"{i}. {actor.name}  ({side}, AGI {actor.get_agility()})")
        return "\n".join(lines)
    