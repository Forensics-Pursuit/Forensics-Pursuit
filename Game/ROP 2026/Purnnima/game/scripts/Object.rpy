init 0 python:

    from enum import Enum
    class SootState(Enum):
        UNCLEANED = 1
        WASHED = 2
        DRIED = 3

    
    class SootObject:
        def __init__(self, xpos: int, ypos: int):
            self.xpos = xpos
            self.ypos = ypos
            self.image = "soot.png"
            self.state = SootState.UNCLEANED
            self.cleaned = False
            self.cleaned_animation = Animation(
            "images/Toolbox Items/droplet0.png", 0.20,
            "images/Toolbox Items/droplet1.png", 0.20,
            "images/Toolbox Items/droplet2.png", 0.20,
            "images/Toolbox Items/droplet3.png", 0.20)
        
        def set_washed(self, washed: bool) -> None:
            if washed and self.state == SootState.UNCLEANED:
                self.state = SootState.WASHED
                self.image = self.cleaned_animation
                renpy.restart_interaction()
        
        def set_dried(self, dried: bool) -> None:
            if dried and self.state == SootState.WASHED:
                self.state = SootState.DRIED
                self.image = ""
                self.cleaned = True
        
        def is_cleaned(self) -> bool:
            return self.cleaned

        def reuse_sootobject(self):
            self.state = SootState.UNCLEANED
            self.image = "soot.png"
            self.cleaned = False
    
    class SootManager:
        def __init__(self):
            self.soot_objects = []
        
        def add_soot_object(self, soot_object: SootObject):
            self.soot_objects.append(soot_object)

        def check_all_soot_uncleaned(self):
            for soot_object in self.soot_objects:
                if not soot_object.state == SootState.UNCLEANED:
                    return False
            
            return True
        
        def check_all_soot_washed(self):
            for soot_object in self.soot_objects:
                if not soot_object.state == SootState.WASHED:
                    return False
            
            return True

        def check_all_soot_dried(self):
            for soot_object in self.soot_objects:
                if not soot_object.state == SootState.DRIED:
                    return False
            
            return True

        def check_all_soot_cleaned(self):
            for soot_object in self.soot_objects:
                if not soot_object.cleaned:
                    return False
            
            return True

        def reset_all_soots(self):
            for soot_object in self.soot_objects:
                soot_object.reuse_sootobject()
