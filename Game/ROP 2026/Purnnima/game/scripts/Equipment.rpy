init -5 python:
    class Equipment:

        def __init__(self):
            self.wearing_gloves = False
            self.wearing_clothes = False
            self.wearing_respirator = False
            self.wearing_safety_helmet = False
            self.wearing_boots = False
            self.gloves_type = ""
            self.wearing_lab_coat = False
            self.wearing_safety_goggles = False

            self.gloves_contaminated = False
            self.gloves_changed_correctly = 0
        
        def change_gloves(self):
            if not self.wearing_gloves:
                self.wearing_gloves = True
            elif self.wearing_gloves and self.gloves_type == "nitro_gloves" and self.gloves_contaminated:
                self.gloves_changed_correctly += 1
                self.gloves_contaminated = False
