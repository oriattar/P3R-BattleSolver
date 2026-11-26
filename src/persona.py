
import skill


STR = 0
MAG = 1
END = 2
AGI = 3
LUC = 4

class Persona:
    def __init__(self, name,stats,skills):
        self.name = name
        self.stats = stats
        self.skills = skills

    def get_stat(self, stat):
        if stat not in [STR, MAG, END, AGI, LUC]:
            raise ValueError(f"Invalid stat: {stat}")
        return self.stats[stat]

    def get_skills(self):
        return self.skills

    def get_agility(self): #should be used to determine turn order in battle
        return self.get_stat(AGI)
    
    def can_knock_down(self, target):
        for skill in self.skills:
            if skill.is_damaging() and target.is_weak_to(skill.get_element()):
                return True
        return False

    def __eq__(self, value):
        if not isinstance(value, Persona):
            return False
        return (self.name == value.name and
                self.stats == value.stats and
                self.skills == value.skills)

    def __hash__(self):
        return hash((self.name, tuple(self.stats), tuple(self.skills)))
    
    def __str__(self):
        labels = ["STR", "MAG", "END", "AGI", "LUC"]
        stats = " ".join(f"{label} {value}" for label, value in zip(labels, self.stats))
        lines = [f"{self.name}  [{stats}]"]
        lines += [f"  - {skill}" for skill in self.skills]
        return "\n".join(lines)

   
        