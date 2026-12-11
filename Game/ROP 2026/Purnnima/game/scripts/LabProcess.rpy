init 5 python:

    class LabProcess:

        def __init__(self, actor: str, target: str, animation: str, image: str, holding_tool: str, dialogue: str):
            self.actor = actor
            self.target = target
            self.animation = animation
            self.image = image
            self.dialogue = dialogue
            self.holding_tool = holding_tool

    
    class LabSceneItem():
        def __init__(self, name: str, description: str, image_name: str, process: list[LabProcess]) -> None:
            self.name = name
            self.description = description
            self.image_name = image_name
            self.process = process
            self.current_position = 0

            self.items = {"VialOne": "images/Toolbox Items/small_vial.png", "VialTwo": "images/Toolbox Items/small_vial.png", \
            "VialThree": "images/Toolbox Items/small_vial.png", "Oven": "images/Oven.png"}

        
        def advance_process(self) -> None:            
            if self.current_position >= len(self.process):
                return
            
            self.current_position += 1
    
        def current_step(self) -> Process|None:
            if self.current_position < 0 or self.current_position >= len(self.process):
                return None
            return self.process[self.current_position]

        def check_next_step(self) -> Process|None:
            if self.current_position + 1 >= len(self.process):
                return None
            return self.process[self.current_position + 1]

        def reset_labscene_item(self):
            self.current_position = 0
            self.items = {"VialOne": "images/Toolbox Items/small_vial.png", "VialTwo": "images/Toolbox Items/small_vial.png", \
            "VialThree": "images/Toolbox Items/small_vial.png", "Oven": "images/Oven.png"}
            

            
    
