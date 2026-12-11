init -1000 python:

    from enum import Enum
    class Mood(Enum):
        NORMAL = 1
        TALK = 2
        THINK = 3
        WRITE = 4
    
    class PlayerCharacter():
        def __init__(self, name : str, color : str, dialogue_image_name: str = None, mood_images: dict = None):
            self.name = name
            self.color = color
            self.character = Character(name, color=color)
            self.mood_images = mood_images
            self.dialogue_image_name = dialogue_image_name
            self.icon_image = ""
        
        def show_mood(self, mood: Mood, at=None):
            renpy.show(self.mood_images[mood], tag=self.name, at_list=[at] if at else [], zorder=10)
        
        def hide_character(self):
            renpy.hide(self.name)
        
