init -5 python:

    evids = load_items("jsons/evidence.json")


    def Can_Camera_Be_Used() -> bool:

        # Phase 0 = Initial photo of room and entry time
        # Phase 1 = Remove Items from room
        # Phase 2 = Collect Evidence
        # Phase 3 = Wash down the floor
        # Phase 4 = Put Items back in correct position

        if  crime_scene.phase == 0 and not crime_scene.scene_photo_taken:
            store.current_photo_description = "Picture of the crime scene"
            # took initial crime scene picture
            crime_scene.set_scene_photo_taken(True)
            return True
        elif crime_scene.phase == 2 and store.selected_evidence is not None:
            step = selected_evidence.check_next_step() #step.tool == store.selected_tool.name
            if step is not None and step.tool == "Camera":
                store.current_photo_description = step.state_description
                store.selected_tool = tools["Camera"]
                drop_tool(store.selected_evidence.name, "")
                return True
            else:
                return False
        elif crime_scene.phase == 3 and not crime_scene.washed_down_floor and not crime_scene.excavation_photo_taken and crime_scene.check_scene_items_removed():
            # take picture after removing everything from scene
            store.current_photo_description = "Crime Scene Photo after clearing area"
            crime_scene.excavation_photo_taken = True
            return True
        elif crime_scene.phase == 3 and crime_scene.washed_down_floor and crime_scene.excavation_photo_taken and not crime_scene.washed_floor_photo_taken:
            # take picture after removing everything from scene
            store.current_photo_description = "Washed Crime Scene Photo"
            crime_scene.washed_floor_photo_taken = True
            return True
            #  store.current_photo_description = "Crime Scene Photo after putting everything back after excavation"
        return False

    def use_camera():
        if crime_scene.phase <= 4 and Can_Camera_Be_Used():
            renpy.play("audio/camera.wav")

            photo = Item(
            "A Photo",
            "images/Evidence/picture.png",
            current_photo_description,
            False,
            None)

            crime_scene_evidence.add_to_inventory(photo)
            crime_scene_evidence.refresh_visible_inventory()            
            store.game_message = f"Added picture evidence: {current_photo_description}"
            renpy.show_screen("game_message_popup")
        else:
            Crime_Scene_Player.player_used_tools_at_wrong_time()
            store.game_message = f"This does not look right"
            renpy.show_screen("game_message_popup")

    def use_mason_jar():
        if crime_scene.phase == 2 and not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type != "nitro_gloves":
            Crime_Scene_Player.player_wearing_wrong_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves:
            store.object_selected = True
            store.selected_tool = tools["Mason Jar"]
            renpy.restart_interaction()
        else:
            Crime_Scene_Player.player_used_tools_at_wrong_time()
            store.game_message = f"This does not look right"
            renpy.show_screen("game_message_popup")

    def use_evidence_marker():
        if crime_scene.phase == 2 and not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type != "nitro_gloves":
            Crime_Scene_Player.player_wearing_wrong_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves:
            store.object_selected = True
            store.selected_tool = tools["Evidence Marker"]
        else:
            Crime_Scene_Player.player_used_tools_at_wrong_time()
            store.game_message = f"This does not look right"
            renpy.show_screen("game_message_popup")
    
    def use_trauma_sheer():
        if crime_scene.phase == 2 and not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear cut proof gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type != "cut_proof_gloves":
            Crime_Scene_Player.player_wearing_wrong_gloves()
            store.game_message = f"You need to wear cut proof gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type == "cut_proof_gloves":
            store.object_selected = True
            store.selected_tool = tools["Trauma Sheer"]
        else:
            Crime_Scene_Player.player_used_tools_at_wrong_time()
            store.game_message = f"This does not look right"
            renpy.show_screen("game_message_popup")
    
    def use_saw():
        if crime_scene.phase == 2 and not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear cut proof gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type != "cut_proof_gloves":
            Crime_Scene_Player.player_wearing_wrong_gloves()
            store.game_message = f"You need to wear cut proof gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type == "cut_proof_gloves":
            store.object_selected = True
            store.selected_tool = tools["Saw"]
        else:
            Crime_Scene_Player.player_used_tools_at_wrong_time()
            store.game_message = f"This does not look right"
            renpy.show_screen("game_message_popup")
    
    def use_carpet_sample():
        if crime_scene.phase == 2 and not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type != "nitro_gloves":
            Crime_Scene_Player.player_wearing_wrong_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves:
            store.game_message = f"You collected a carpet sample"
            renpy.show_screen("game_message_popup")
            store.object_selected = True
            store.selected_tool = tools["Carpet Sample"]
        else:
            Crime_Scene_Player.player_used_tools_at_wrong_time()
            store.game_message = f"This does not look right"
            renpy.show_screen("game_message_popup")
    
    def use_floor_sample():
        if crime_scene.phase == 2 and not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type != "nitro_gloves":
            Crime_Scene_Player.player_wearing_wrong_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves:
            store.game_message = f"You collected a floor sample"
            renpy.show_screen("game_message_popup")
            store.object_selected = True
            store.selected_tool = tools["Floor Sample"]
        else:
            Crime_Scene_Player.player_used_tools_at_wrong_time()
            store.game_message = f"This does not look right"
            renpy.show_screen("game_message_popup")
    
    def use_couch_sample():
        if crime_scene.phase == 2 and not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type != "nitro_gloves":
            Crime_Scene_Player.player_wearing_wrong_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves:
            store.game_message = f"You collected a couch sample"
            renpy.show_screen("game_message_popup")
            store.object_selected = True
            store.selected_tool = tools["Couch Sample"]
        else:
            Crime_Scene_Player.player_used_tools_at_wrong_time()
            store.game_message = f"This does not look right"
            renpy.show_screen("game_message_popup")

    def use_nylon_bag():
        if crime_scene.phase == 2 and not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type != "nitro_gloves":
            Crime_Scene_Player.player_wearing_wrong_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves:
            store.object_selected = True
            store.selected_tool = tools["Nylon Bag"]
        else:
            Crime_Scene_Player.player_used_tools_at_wrong_time()
            store.game_message = f"This does not look right"
            renpy.show_screen("game_message_popup")
    
    def use_evidence_tape():
        if crime_scene.phase == 2 and not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves and player_equip.gloves_type != "nitro_gloves":
            Crime_Scene_Player.player_wearing_wrong_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 2 and player_equip.wearing_gloves:
            store.object_selected = True
            store.selected_tool = tools["Evidence Tape"]
        else:
            Crime_Scene_Player.player_used_tools_at_wrong_time()
            store.game_message = f"This does not look right"
            renpy.show_screen("game_message_popup")

# PPE Equipment ==== START HERE =====
    
    def use_nitro_gloves():
        if not player_equip.wearing_gloves:
            player_equip.wearing_gloves = True
            player_equip.gloves_type = "nitro_gloves"
            store.game_message = f"You put on nitro gloves"
        elif player_equip.wearing_gloves and player_equip.gloves_type != "nitro_gloves":
            player_equip.gloves_type = "nitro_gloves"
            store.game_message = f"You changed gloves to nitro gloves"
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and not player_equip.gloves_contaminated:
            store.game_message = f"Your gloves are clean"
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            player_equip.change_gloves()
            store.game_message = f"You changed to new nitro Gloves"
        
        renpy.show_screen("game_message_popup")
        renpy.restart_interaction()
    
    def use_cut_proof_gloves():
        if not player_equip.wearing_gloves:
            player_equip.wearing_gloves = True
            player_equip.gloves_type = "cut_proof_gloves"
            store.game_message = f"You put on cut proof gloves"
        elif player_equip.wearing_gloves and player_equip.gloves_type != "cut_proof_gloves":
            player_equip.gloves_type = "cut_proof_gloves"
            store.game_message = f"You changed gloves to cut proof gloves"
        elif player_equip.wearing_gloves and player_equip.gloves_type == "cut_proof_gloves":
            store.game_message = f"You are already wearing cut proof gloves"
        
        renpy.show_screen("game_message_popup")
        renpy.restart_interaction()
    
    def use_towel():
        if crime_scene.phase == 3 and not player_equip.wearing_gloves:
            store.game_message = f"You need to wear gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 3 and player_equip.wearing_gloves:
            store.object_selected = True
            store.selected_tool = tools["Towel"]
    
    def use_couch():        
        if crime_scene.phase == 4 and not player_equip.wearing_gloves:
            store.game_message = f"You need to wear gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 4 and player_equip.wearing_gloves:
            store.object_selected = True
            store.selected_item = crime_scene.scene_items["Couch"]
    
    def use_carpet():
        if crime_scene.phase == 4 and not player_equip.wearing_gloves:
            store.game_message = f"You need to wear gloves"
            renpy.show_screen("game_message_popup")
            return
        elif crime_scene.phase == 4 and player_equip.wearing_gloves:
            store.object_selected = True
            if not crime_scene.crime_scene_evidence_items["Carpet"].collected:
                crime_scene.scene_items["Carpet"].set_image_name("images/Toolbox Items/Big_Burned_Carpet.png")
            else:
                crime_scene.scene_items["Carpet"].set_image_name("images/Toolbox Items/Big_Burned_Cut_Carpet.png")
            
            store.selected_item = crime_scene.scene_items["Carpet"]

    def use_respirator():
        if not player_equip.wearing_respirator:
            player_equip.wearing_respirator = True
            store.game_message = f"You put on a respirator"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()
        else:
            store.game_message = f"You already put on a respirator"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()

    def use_safety_helmet():
        if not player_equip.wearing_safety_helmet:
            player_equip.wearing_safety_helmet = True
            store.game_message = f"You put on a safety helmet"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()
        else:
            store.game_message = f"You already put on a safety helmet"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()
    
    def use_steal_tote_boots():
        if not player_equip.wearing_boots:
            player_equip.wearing_boots = True
            store.game_message = f"You put on steal tote boots"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()
        else:
            store.game_message = f"You already put on steal tote boots"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()
    
    def use_clothes():
        if not player_equip.wearing_clothes:
            player_equip.wearing_clothes = True
            store.game_message = f"You put on full sleeve clothes"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()
        else:
            store.game_message = f"You already put on clothes"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()

    def use_water_hose():
        if crime_scene.phase == 3 and store.can_wash:
            store.object_selected = True
            store.selected_tool = tools["Water Hose"]
    
    def use_safety_goggles():
        if not player_equip.wearing_safety_goggles:
            player_equip.wearing_safety_goggles = True
            store.game_message = f"You put on safety goggles"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()
        else:
            store.game_message = f"You already put on safety goggles"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()
    
    def use_lab_coat():
        if not player_equip.wearing_lab_coat:
            player_equip.wearing_lab_coat = True
            store.game_message = f"You put on a lab coat"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()
        else:
            store.game_message = f"You already put on a lab coat"
            renpy.show_screen("game_message_popup")
            renpy.restart_interaction()


# lab tools ==== START HERE =====
    
    def use_air_filled_vial():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            store.selected_lab_tool = True
            store.lab_tool = tools["air_filled_vial"]
            store.holding = True
    
    def use_filled_vial_two():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            store.selected_lab_tool = True
            store.lab_tool = tools["filledVialTwo"]
            store.holding = True
    
    def use_filled_vial_three():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            store.selected_lab_tool = True
            store.lab_tool = tools["filledVialThree"]
            store.holding = True

    def use_syringe():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            store.selected_lab_tool = True
            store.lab_tool = tools["Syringe"]
    
    def use_filled_syringe():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            store.selected_lab_tool = True
            store.lab_tool = tools["filled_Syringe"]
    
    def use_charcoal_strip():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            store.selected_lab_tool = True
            store.lab_tool = tools["Single Charcoal Strip"]
    
    def use_tweezer():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            store.selected_lab_tool = True
            store.lab_tool = tools["Tweezer"]
    
    def use_tweezer_with_strip():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            store.selected_lab_tool = True
            store.lab_tool = tools["TweezerWithStrip"]
            store.holding = True
    
    def use_pipette():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            store.selected_lab_tool = True
            store.lab_tool = tools["PipetteWithTip"]
    
    def use_pipette_tips():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            store.selected_lab_tool = True
            store.lab_tool = tools["PipetteTips"]
    
    def use_pipette_no_tip():
        if not player_equip.wearing_gloves:
            Crime_Scene_Player.player_with_no_gloves()
            store.game_message = f"You need to wear nitro gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        elif player_equip.wearing_gloves and player_equip.gloves_type == "nitro_gloves" and player_equip.gloves_contaminated:
            Crime_Scene_Player.player_contaminated_evidence()
            store.game_message = f"You have contaminated evidence change your gloves"
            renpy.show_screen("lab_game_message_popup")
            return
        else:
            step = store.picked_evidence.current_step()
            print(step.target)
            if step is None:
                store.game_message = f"Not the correct time to use it"
                renpy.show_screen("lab_game_message_popup")
                return
            if step.target == "" or step.target != "Pipette":
                store.game_message = f"Not the correct time to use it"
                renpy.show_screen("lab_game_message_popup")
                return

            print(step.target)
            if step.target == "Pipette":
                store.game_message = f"Let's prepare the Pipette for use"
                renpy.show_screen("lab_game_message_popup")
                renpy.show_screen("PipetteScene")
        
    def use_floor_sample_evidence():
        store.picked_evidence = store.lab_processes["Floor"]
        store.picked = True
    
    def use_carpet_sample_evidence():
        store.picked_evidence = store.lab_processes["Carpet"]
        store.picked = True
    
    def use_couch_sample_evidence():
        store.picked_evidence = store.lab_processes["Couch"]
        store.picked = True
    
    def use_negative_control_evidence():
        store.picked_evidence = store.lab_processes["Negative Control"]
        store.picked = True
    



