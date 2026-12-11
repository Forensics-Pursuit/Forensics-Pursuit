init 0 python:

    from enum import Enum
    class Mode(Enum):
        EASY = 1
        HARD = 2
    
    
    class GameMode:

        def __init__(self):
            self.game_mode = Mode.HARD
            self.completed_evidence_collection = False
            self.completed_lab = False
            self.completed_court_scene = False
    