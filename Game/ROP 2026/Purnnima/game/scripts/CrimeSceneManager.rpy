init 5 python:

    class CrimeSceneManager:
        """
        Phase 0 = Initial photo of room and entry time
        Phase 1 = Remove Items from room
        Phase 2 = Collect Evidence
        Phase 3 = + remove items + photo + Wash down the floor + photo
        Phase 4 = Put Items back in correct position
        Phase 5 = Handing over evidence + Analysis
        """

        def __init__(self):
            self.phase = 0
            self.scene_photo_taken = False
            self.excavation_photo_taken = False
            self.washed_floor_photo_taken = False
            self.put_items_back_photo = False
            self.removed_scene_items = False
            self.collected_evidences = False

            self.crime_scene_image = "crimescene.webp"

            self.washed_down_floor = False

            self.crime_scene_evidence_items = {}
            self.scene_items = {} # need to be removed
            self.marker_num = 1
        
        def set_phase(self, phase: int):
            self.phase = phase
        
        def set_scene_photo_taken(self, taken: bool):
            self.scene_photo_taken = taken
        
        def set_image(self, image: str):
            self.crime_scene_image = image

        def check_scene_items_put_back(self):
            # put back items after collecting evidence
            for item in self.scene_items.values():
                if item.removed and not item.spawned:
                    return False
            
            return True

        def check_scene_items_removed(self):
            for item in self.scene_items.values():
                if not item.removed:
                    return False

            return True

        def increment_crime_scene_marker(self):
            self.marker_num += 1

        def check_at_least_one_evidence_collected(self):
            # excavation is finished when at least 1 evidence is collected
            for evids in self.crime_scene_evidence_items.values():
                if evids.collected:
                    return True
            
            return False    

        def add_to_evidence_list(self, item: CrimeSceneItem) -> None:
            self.crime_scene_evidence_items[item.name] = item
        

        def add_to_scene_item_list(self, item: SceneItem) -> None:
            self.scene_items[item.name] = item
        
        def reset_crime_manager(self):
            self.phase = 0
            self.scene_photo_taken = False
            self.excavation_photo_taken = False
            self.washed_floor_photo_taken = False
            self.put_items_back_photo = False
            self.removed_scene_items = False
            self.collected_evidences = False
            self.crime_scene_image = "crimescene.webp"
            self.washed_down_floor = False
            self.marker_num = 1


            for evid_items in self.crime_scene_evidence_items.values():
                evid_items.reset_crimescene_item()
            
            for scene_items in self.scene_items.values():
                scene_items.reset_scene_items()



