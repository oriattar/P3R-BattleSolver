from shadow import Shadow

class Heuristic:
    @staticmethod

    def tie_breaker_value(state):
        enemies = state.enemies
        enemies_down = sum(1 for enemy in enemies if enemy.is_down())

        currentActor = state.turn_order[0]

        standing = len(enemies) - enemies_down
        if isinstance(currentActor, Shadow):
            return standing + (1 if currentActor.is_down() else 0)

        can_knock_count = 0
        for enemy in enemies:
            if not enemy.is_down() and currentActor.can_knock_down(enemy):
                can_knock_count += 1
        
        return standing - can_knock_count

    def evaluate(state):
        return 0