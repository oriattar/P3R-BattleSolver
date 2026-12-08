
FIRST_PERSONA = 0
PHASE_SHIFT_COST = 0
PERSONA_SWITCH_COST = 0
class Character:
    def __init__(self, name, personas,normal_attack,is_protagonist):
        self.name = name
        self.personas = personas
        self.equipped_persona = personas[FIRST_PERSONA]
        self.normal_attack = normal_attack
        self.can_switch_persona = True
        self.is_protagonist = is_protagonist

    def clone(self):
        clone = Character(self.name, self.personas, self.normal_attack, self.is_protagonist)
        clone.equipped_persona = self.equipped_persona
        clone.can_switch_persona = self.can_switch_persona
        return clone

    def get_equipped_persona(self):
        return self.equipped_persona

    def get_agility(self):
        return self.equipped_persona.get_agility()

    def get_normal_attack(self):
        return self.normal_attack

    def can_knock_down(self, target):
        if target.is_weak_to(self.normal_attack.get_element()):
            return True
        
        return self.equipped_persona.can_knock_down(target)

    def can_ever_knock_down(self, target):
        if target.is_weak_to(self.normal_attack.get_element()):
            return True
        return any(p.can_knock_down(target) for p in self.personas)
    
    def take_turn(self, state):
        return self.handle_basic_attack(state) +self.handle_phase_shift(state) + self.handle_persona_usage(state) + self.switch_persona(state)

    def _in(self, state):
        return state.protagonist if self.is_protagonist else self

    def switch_persona(self, state):
        nodes = []
        if self.is_protagonist:
            for persona in self.personas:
                if persona is not self.equipped_persona and self.can_switch_persona:
                    copy = state.clone()
                    copy_protag = copy.protagonist
                    copy_protag.equipped_persona = persona
                    copy.clear_1_more()
                    copy_protag.can_switch_persona = False
                    copy.push_front_to_turn_order(copy_protag)
                    nodes.append((f"{self.name} switches to {persona.name}.", copy, PERSONA_SWITCH_COST,False))
        return nodes
    
    def handle_basic_attack(self,state):
        n = len(state.enemies)
        nodes = []
        wasted = False
        for i in range(n):
            copy = state.clone()
            target = copy.enemies[i]
            was_down = target.is_down()

            desc = f"{self.name} attacks {target.name} ({self.normal_attack.get_element()})."
            target.hit_enemy(self.normal_attack)

            if(target.is_down() and not was_down):
                desc += self._describe_knockdown([target])
                copy.apply_1_more(self._in(copy))
            else:
                copy.end_turn(self._in(copy))
                wasted = True
                copy.clear_1_more()
                copy.clear_phase_shift_set()
                if self.is_protagonist:
                    copy.protagonist.can_switch_persona = True
            nodes.append((desc, copy, self.normal_attack.get_cost(), wasted))

        return nodes

    def handle_phase_shift(self, state):
        nodes = []
        if state.is_in_1_more():
            for member in list(state.party.values()) + [state.protagonist]:
                if not state.is_in_phase_shift(member) and member is not self._in(state):
                    copy = state.clone()
                    copy_member = copy.protagonist if member is state.protagonist else member
                    copy.shift_phase(self._in(copy), copy_member)
                    if self.is_protagonist:
                        copy.protagonist.can_switch_persona = True  # shifting away ends his turn
                    nodes.append((f"{self.name} shifts to {member.name}.", copy, PHASE_SHIFT_COST, False))
        return nodes
    
    def handle_persona_usage(self, state):
        n = len(state.enemies)
        nodes = []
        
        for skill in self.equipped_persona.get_skills():
            if not skill.is_damaging():
                continue

            if skill.is_single_target():
                for i in range(n):
                    copy = state.clone()
                    target = copy.enemies[i]
                    was_down = target.is_down()
                    target.hit_enemy(skill)
                    wasted = False
                    desc = self._describe_skill(skill, target.name)
                    if(target.is_down() and not was_down):
                        copy.apply_1_more(self._in(copy))
                        desc += self._describe_knockdown([target])
                    else:
                        copy.end_turn(self._in(copy))
                        copy.clear_1_more()
                        copy.clear_phase_shift_set()
                        wasted = True
                        if self.is_protagonist:
                            copy.protagonist.can_switch_persona = True

                    nodes.append((desc, copy, skill.get_cost(), wasted))
            else:
                copy = state.clone()
                desc = self._describe_skill(skill, "all foes")
                wasted = False
                hit_weakness = False
                knocked_down = []

                for i in range(n):
                    target = copy.enemies[i]
                    was_down = target.is_down()
                    target.hit_enemy(skill)
                    if(target.is_down() and not was_down):
                        if(not hit_weakness):
                            hit_weakness = True
                            copy.apply_1_more(self._in(copy))

                        knocked_down.append(target)

                if knocked_down:
                    desc += self._describe_knockdown(knocked_down)

                if not hit_weakness:
                    copy.end_turn(self._in(copy))
                    copy.clear_1_more()
                    copy.clear_phase_shift_set()
                    wasted = True
                    if self.is_protagonist:
                        copy.protagonist.can_switch_persona = True

                nodes.append((desc, copy, skill.get_cost(), wasted))
                
        return nodes

    def cheapest_knockdown(self, enemy, enemies):

        if enemy.can_knockdown(self.normal_attack):
            return 0
        cheapest = float('inf')
        for persona in self.personas:
            for skill in persona.skills:
                if skill.is_single_target():
                    if enemy.can_knockdown(skill):
                        cheapest = min(cheapest, skill.get_cost())
                else:
                    if enemy.can_knockdown(skill):
                        knockable = sum(1 for e in enemies if e.can_knockdown(skill))
                        if knockable > 0:
                            cheapest = min(cheapest, skill.get_cost()/knockable)

        return cheapest
            
    def __eq__(self, other):
        if not isinstance(other, Character):
            return False
        return (self.name == other.name and
                self.normal_attack == other.normal_attack and
                self.personas == other.personas and
                self.equipped_persona == other.equipped_persona and
                self.can_switch_persona == other.can_switch_persona)  # part of the state for the protagonist

    def __hash__(self):
        return hash((self.name, self.normal_attack, tuple(self.personas), self.equipped_persona,
                     self.can_switch_persona))
    
    def __str__(self):
        lines = [f"{self.name}  (Normal Attack: {self.normal_attack.element})"]
        for persona in self.personas:
            marker = "* " if persona is self.equipped_persona else "  "
            # indent every line of the persona's own string under the character
            lines += ["  " + marker + line if i == 0 else "    " + line
                      for i, line in enumerate(str(persona).split("\n"))]
        return "\n".join(lines)

    # Action descriptions, e.g. "Junpei uses Agi (Hermes, Fire) on Maniacal Book. WEAK! Maniacal Book is down. One More!"
    def _describe_skill(self, skill, target_name):
        return f"{self.name} uses {skill.get_name()} ({self.equipped_persona.name}, {skill.get_element()}) on {target_name}."

    # One sentence for every enemy a single action knocked down, e.g.
    # " WEAK! Jealous Cupid and Dark Eagle are down. One More!"
    @staticmethod
    def _describe_knockdown(targets):
        names = [t.name for t in targets]
        if len(names) == 1:
            return f" WEAK! {names[0]} is down. One More!"
        listed = ", ".join(names[:-1]) + " and " + names[-1]
        return f" WEAK! {listed} are down. One More!"
