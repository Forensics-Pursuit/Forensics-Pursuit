init python:
    import json
    from typing import List

    class Evidence:
        name: str
        image: str
        description: str
        truth_base: List[str]

        def __init__(self, name: str, description: str, image: str, truth_base: List[str]) -> None:
            self.name = name
            self.image = image
            self.description = description
            self.truth_base = truth_base

        def display(self) -> None:
            print("Evidence:")
            print("  Name:", self.name)
            print("  Image:", self.image)
            print("  Description:", self.description)
            print("  Truth Base:")
            for item in self.truth_base:
                print("   -", item)

    class Specialty:
        name: str
        case_points: List[str]
        evidence: List[Evidence]

        def __init__(self, name: str, case_points: List[str], evidence: List[Evidence]) -> None:
            self.name = name
            self.case_points = case_points
            self.evidence = evidence
    
        def display(self) -> None:
            print("Specialty:", self.name)
            print("Case Points:")
            for point in self.case_points:
                print(" -", point)
            print("Evidence List:")
            for ev in self.evidence:
                ev.display()
                print("")
    

    def get_specialty(specialty_name: str) -> Specialty:
        global specialties_list
        for specialty in specialties_list:
            if specialty_name.lower() == specialty.name.lower():
                return specialty
        print(f"Specialty '{specialty_name}' not found.")
        return None


    def get_evidence(evidence_name: str) -> Evidence:
        global evidence_list
        for evidence in evidence_list:
            if evidence_name.lower() == evidence.name.lower():
                return evidence
        print(f"Evidence '{evidence_name}' not found.")

    
    def get_evidence_by_image(image_name: str) -> Evidence:
        global evidence_list
        for evidence in evidence_list:
            if evidence.image.lower() == image_name.lower():
                return evidence
        print(f"Evidence with image '{image_name}' not found.")


    def create_all_truths_set(specialty_name):
        """Create a set of all truth bases for a given specialty"""
        specialty = get_specialty(specialty_name)
        all_truths = set()
        
        for evidence in specialty.evidence:
            for truth in evidence.truth_base:
                all_truths.add(truth.lower())
        
        return all_truths

    
    def enable_evidence(specialty: Specialty) -> None:
        global crime_scene_evidence

        # TODO: Replace the description below with your case details. Do not change the name of the evidence
        # as the AI fetches the details from here when writing the report card.
        crime_scene_evidence.add_to_inventory(
            Item(
                name="Casefile",
                image_name="casefile",
                description="On June 15th, 2026, Andy Brian was found deceased \
                inside an abandoned residence at 796 Richmond Street, Toronto, ON, B0H 1R0. \
                A neighbour contacted emergency services at approximately 13:17 hours after noticing \
                a fire at the property next door. Although the residence was abandoned, it was known \
                that people experiencing homelessness sometimes used the building for shelter. \
                During fire suppression and the initial scene assessment, Andy Brian was located \
                inside and pronounced deceased. Several observations raised concerns that the fire may \
                have been suspicious, and a full fire scene investigation was requested to determine the \
                origin and cause of the fire."
                )
        )

        if specialty is None or specialty.evidence == []:
            # renpy.error( f"Could not find specialty: {persistent.specialty}")
            return

        if player_game_mode.game_mode == Mode.EASY:
            for ev in specialty.evidence:
                description = "No description set." if ev.description == None or ev.description == "" else ev.description
                item = Item(
                    name=ev.name,
                    image_name=ev.image,
                    description=description
                )
                crime_scene_evidence.add_to_inventory(item)
        
        elif player_game_mode.game_mode == Mode.HARD:
            if specialty.name == "Fire Investigation":
                for ev in specialty.evidence:
                    print("checking:", ev.name)
                    if ev.name in store.collected_evidence_list:
                        print("collected:", ev.name)
                        description = "No description set." if ev.description == None or ev.description == "" else ev.description
                        item = Item(
                            name=ev.name,
                            image_name=ev.image,
                            description=description
                        )
                        crime_scene_evidence.add_to_inventory(item)
            else:
                for ev in specialty.evidence:
                    description = "No description set." if ev.description == None or ev.description == "" else ev.description
                    item = Item(
                        name=ev.name,
                        image_name=ev.image,
                        description=description
                    )
                    crime_scene_evidence.add_to_inventory(item)
    

    def load_court_room_data() -> None:
        global specialties_list
        global evidence_list

        # Load courtroom data from JSON
        file_path = renpy.loader.transfn("jsons/courtroom.json")
        with open(file_path, "r") as f:
            courtroom_data = json.load(f)

        specialties_list = []
        evidence_list = []

        # Load courtroom data from JSON
        file_path = renpy.loader.transfn("jsons/courtroom.json")
        with open(file_path, "r") as f:
            courtroom_data = json.load(f)

        specialties_list = []
        evidence_list = []

        if player_game_mode.game_mode == Mode.EASY:
            for specialty_data in courtroom_data:
                specialty_name = specialty_data["specialty"]
                specialty_case_points = specialty_data.get("case_points", [])
                specialty_evidence = []

                for evidence_data in specialty_data["evidence"]:
                    evidence = Evidence(
                        name = evidence_data["name"],
                        description = evidence_data["description"],
                        image = evidence_data["image"],
                        truth_base = evidence_data.get("truth_base", []))
                    
                    specialty_evidence.append(evidence)
                    evidence_list.append(evidence)
                
                specialty = Specialty(
                    name = specialty_name,
                    case_points = specialty_case_points, 
                    evidence = specialty_evidence)
                
                specialties_list.append(specialty)


        elif player_game_mode.game_mode == Mode.HARD:
            for specialty_data in courtroom_data:
                specialty_name = specialty_data["specialty"]
                specialty_case_points = specialty_data.get("case_points", [])
                specialty_evidence = []

                if specialty_name == "Fire Investigation":

                    for evidence_data in specialty_data["evidence"]:

                        # Only add evidence that was actually collected
                        if evidence_data["name"] in store.collected_evidence_list:

                            evidence = Evidence(
                                name=evidence_data["name"],
                                description=evidence_data["description"],
                                image=evidence_data["image"],
                                truth_base=evidence_data.get("truth_base", [])
                            )

                            specialty_evidence.append(evidence)
                            evidence_list.append(evidence)
                    
                    specialty = Specialty(
                        name = specialty_name,
                        case_points = specialty_case_points,
                        evidence = specialty_evidence)
                    
                    specialties_list.append(specialty)

                else:

                    for evidence_data in specialty_data["evidence"]:
                        evidence = Evidence(
                            name = evidence_data["name"],
                            description = evidence_data["description"],
                            image = evidence_data["image"],
                            truth_base = evidence_data.get("truth_base", [])
                        )
                    
                        specialty_evidence.append(evidence)
                        evidence_list.append(evidence)
                    
                    specialty = Specialty(
                        name = specialty_name,
                        case_points = specialty_case_points, 
                        evidence = specialty_evidence
                    )

                    specialties_list.append(specialty)
        
    

