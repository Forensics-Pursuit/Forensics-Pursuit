# for Picking Items from Toolboxes
default selected_evidence = None # evidence we are collections
default selected_tool = None # inventory tool
default object_selected = False
default advance_step = False
default selected_item = None # scene items
default can_wash = False
default display_image = ""

# for player UI
default collected_all_evidence = False

# for Nina prompts
default prompted_to_clear_area = False
default prompted_to_collect_evidence = False
default prompted_to_clear_area_again = False
default prompted_to_take_picture_after_clearing_area = False
default prompted_to_wash_area = False

# for analysis
default picked_carpet = False
default picked_flooring = False
default picked_walls = False
default lighter_given_to_ED = False

init 10 python:

    config.overlay_screens.append("marker_cursor")

    import renpy.store as store

    def load_process_items(filename: str):
        """
        This function is used to load items from a json file. It returns a
        dictionary of item names to their respective Item objects.
        """

        with renpy.file(filename) as item_file:
            item_data = json.loads(item_file.read().decode("utf-8"))
        
        for item in item_data:
            process = []
            for step in item["process"]:
                process.append(Process(tool=step["tool"], target=step.get("target", ""), image=step.get("image", ""), description=step.get("state_description", "")))
            
            new_item = CrimeSceneItem(item["name"], item["description"], item["image_name"], item["cut_image"], process)
            crime_scene.add_to_evidence_list(new_item)

    def Check_Phase():
        if crime_scene.scene_photo_taken:
            crime_scene.set_phase(1)
        
        if crime_scene.scene_photo_taken and crime_scene.removed_scene_items:
            crime_scene.set_phase(2)
        
        if crime_scene.scene_photo_taken and crime_scene.removed_scene_items and crime_scene.collected_evidences:
            crime_scene.set_phase(3)
        
        if crime_scene.washed_down_floor and crime_scene.washed_floor_photo_taken:
            crime_scene.set_phase(4)
        
        if crime_scene.scene_photo_taken and crime_scene.collected_evidences and crime_scene.washed_down_floor and crime_scene.washed_floor_photo_taken and crime_scene.check_scene_items_put_back():
            crime_scene.set_phase(5)
    
    def Check_Wash_Phase():
        # Check_Phase()
        
        if SootManager.check_all_soot_uncleaned():
            use_water_hose()
        elif SootManager.check_all_soot_washed():
            use_towel()
        elif SootManager.check_all_soot_dried() and SootManager.check_all_soot_cleaned():
            if crime_scene.crime_scene_evidence_items["Floor"].collected:
                crime_scene.set_image("washed_crime_scene_with_hole.png")
            else:
                crime_scene.set_image("washed_crime_scene_without_hole.webp")
            crime_scene.washed_down_floor = True
            Check_Phase()

    def Cancel_Object():
        if store.selected_tool is not None:
            store.object_selected = False
            renpy.restart_interaction()


    def drop_tool(Evidence_Selected : str, Target : str):
        
        chosen_evidence = crime_scene.crime_scene_evidence_items[Evidence_Selected]
        step = chosen_evidence.check_next_step()

        if store.selected_tool is None or step is None:
            return

        if step is not None and store.selected_tool is not None and step.tool != store.selected_tool.name:
            Crime_Scene_Player.player_used_wrong_tool()
            store.game_message = f"This is the wrong tool"
            renpy.show_screen("game_message_popup")
            store.object_selected = False
            return

        if step is not None and step.target != "" and step.target != Target:
            store.game_message = f"Using Item in the wrong target"
            renpy.show_screen("game_message_popup")
            return
        
        if store.selected_tool.name == "Saw" or store.selected_tool.name == "Trauma Sheer":
            chosen_evidence.cut = True
            crime_scene_evidence.add_to_inventory(tools[store.selected_evidence.name + " Sample"])
            store.game_message = f"Sample added to evidence inventory"
            renpy.show_screen("game_message_popup")
        
        if store.selected_tool.name == "Evidence Marker":
            chosen_evidence.marked = True
        
        chosen_evidence.advance_process(store.selected_tool.name)
        store.object_selected = False

        # if no next step, check if the evidence is collected
        # if it is collected, add evidence to inventory and return to next scene
        if not chosen_evidence.collected and (chosen_evidence.current_position == len(chosen_evidence.process) - 1):
            store.collected_evidence_list.append(chosen_evidence.name + " Sample")
            chosen_evidence.set_collected()
            evids = load_items("jsons/evidence.json")
            crime_scene_evidence.add_to_inventory(evids[store.selected_evidence.name + " Packaged"])
            store.game_message = f"Yay you finished packaging an evidence"
            renpy.show_screen("game_message_popup")
            if player_equip.wearing_gloves:
                player_equip.gloves_contaminated = True
            store.selected_evidence = None
            crime_scene.increment_crime_scene_marker()
            tools["Evidence Marker"].set_image_name("images/Toolbox Items/marker " + str(crime_scene.marker_num) + ".png")
            toolbox.refresh_visible_inventory()
            renpy.restart_interaction()

        
        Check_Phase()

    def place_scene_item():

        if store.selected_item is None:
            return

        mx, my = renpy.get_mouse_pos()

        if store.selected_item.can_place_at(mx, my):
            store.selected_item.spawned = True
            store.selected_item.removed = False
            store.object_selected = False

        else:
            store.game_message = "This does not look like the correct spot."
            renpy.show_screen("game_message_popup")
            store.object_selected = False
    
    def Phase_Four_Inventory():
        tools = load_items("jsons/toolbox.json")
        toolbox.reset_inventory()
        if not crime_scene.scene_items["Carpet"].spawned:
            if not crime_scene.crime_scene_evidence_items["Carpet"].collected:
                tools["Carpet"].set_image_name("images/Toolbox Items/Burned_Carpet.png")
                toolbox.refresh_visible_inventory()
                toolbox.add_to_inventory(tools["Carpet"])
            else:
                tools["Carpet"].set_image_name("images/Toolbox Items/Burned_Cut_Carpet.png")
                toolbox.refresh_visible_inventory()
                toolbox.add_to_inventory(tools["Carpet"])
    
    def Restart_Evidence_Collection():
        # evidence collection purposes
        store.selected_evidence = None
        store.can_open_map = False
        store.selected_evidence = None # evidence we are collections
        store.selected_tool = None # inventory tool
        store.object_selected = False
        store.advance_step = False
        store.selected_item = None # scene items
        store.can_wash = False
        store.collected_all_evidence = False

        # crime_scene_manager
        crime_scene.reset_crime_manager()

        # soot manager
        SootManager.reset_all_soots()

        # mistakes
        Crime_Scene_Player.reset_mistakes()

        # prompts
        store.prompted_to_clear_area = False
        store.prompted_to_collect_evidence = False
        store.prompted_to_clear_area_again = False
        store.prompted_to_take_picture_after_clearing_area = False
        store.prompted_to_wash_area = False
        store.collected_evidence_list = []
        
        # for analysis
        store.picked_carpet = False
        store.picked_flooring = False
        store.picked_walls = False

        store.display_image = ""

        Check_Phase()
        crime_scene_evidence.reset_inventory()

        player_equip.wearing_gloves = False
    
    def Check_Display_Img():
        if crime_scene.crime_scene_evidence_items["Floor"].cut:
            store.display_image = "images/Evidence/Zoomedin_Cut_Floor_No_Carpet.png"
            crime_scene.crime_scene_image = "crime_scene_with_hole.png"

        # instantiating crime scene manager which keeps track of our crime scene collection
    crime_scene = CrimeSceneManager()
    load_process_items("jsons/evidenceProcess.json")

    Carpet = SceneItem("Carpet", "A burned carpet found in the scene", "Burned_Carpet.png", "Cut_Burned_Carpet.png", 240, 20)

    crime_scene.add_to_scene_item_list(Carpet)

    SootManager = SootManager()
    SootObject1 = SootObject(200, 850)
    SootObject2 = SootObject(1400, 850)
    SootManager.add_soot_object(SootObject1)
    SootManager.add_soot_object(SootObject2)

    Crime_Scene_Player = Evidence_Collection_Player()

screen crime_scene_get_ready():
    # waiting to get ready
    textbutton "I am Ready":
        xpos 1400
        ypos 300
        background Frame("#550000AA", 30, 30)
        hover_background Frame("#9f3f3f80", 30, 30)
        text_color "#FFFFFF"
        action [Hide("crime_scene_get_ready"), Hide("inventory"), Return(), Play("sound", "audio/click.mp3")]

label crime_scene:

    $ Restart_Evidence_Collection()
    $ store.display_image = "Zoomedin.webp"

    scene expression im.Scale(crime_scene.crime_scene_image, config.screen_width, config.screen_height)

    hide screen wait_for_map
    hide screen world_map

    show screen pre_excavation_crime_scene(interactive=False) # visual only

    $ tools = load_items("jsons/toolbox.json")
    $ toolbox.add_to_inventory(tools["Cut Proof Gloves"])
    $ toolbox.add_to_inventory(tools["Clothes"])
    $ toolbox.add_to_inventory(tools["Safety Helmet"])
    $ toolbox.add_to_inventory(tools["Steel Toe shoes"])
    $ toolbox.add_to_inventory(tools["Respirator"])

    play music "audio/crime_scene_music.mp3" fadein 1.0 fadeout 1.0 loop 

    $ Nina.icon_image = "images/Sprites/side nina normal1.png"
    $ Nina.show_mood(Mood.TALK)
    Nina.character "Fire services and police have responded to the scene. During suppression and the initial scene assessment, one deceased victim was located inside the residence."
    Nina.character "Several circumstances observed at the scene suggest that this may be a suspicious fire. As a result, a full fire scene investigation is required."
    Nina.character "Other investigators are examining different areas of the house. You are assigned to examine this room more closely."

    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "Your task is to document this room, assess the fire pattern, and identify the area of origin and ignition source to determine where and how the fire started."

    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina normal1.png"
    Nina.character "Before we proceed, let’s make sure you are wearing the appropriate personal protective equipment. Fire scenes can contain sharp debris, unstable materials, soot, and other potential hazards. "

    show screen inventory
    call screen crime_scene_get_ready

    $ Nina.icon_image = "images/Sprites/side nina happy2.png"

    # instantiating inventory items
    $ import json

    $ tools = load_items("jsons/toolbox.json")
    $ toolbox.reset_inventory()
    $ toolbox.add_to_inventory(tools["Cut Proof Gloves"])
    $ toolbox.add_to_inventory(tools["Nitro Gloves"])
    $ toolbox.add_to_inventory(tools["Camera"])
    $ toolbox.add_to_inventory(tools["Mason Jar"])
    $ toolbox.add_to_inventory(tools["Evidence Marker"])
    $ toolbox.add_to_inventory(tools["Trauma Sheer"])
    $ toolbox.add_to_inventory(tools["Saw"])
    $ toolbox.add_to_inventory(tools["Evidence Tape"])
    $ toolbox.add_to_inventory(tools["Nylon Bag"])

    Nina.character "Looks like you are ready now. Don’t worry, the fire has been extinguished and the scene has been cleared for entry. I’ll guide you along the way."

    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina normal2.png"
    Nina.character " This is the room you are assigned to. You may begin your scene examination. Remember to take photographs as you move through the investigation."
    $ Nina.hide_character()

    hide screen pre_excavation_crime_scene # hide visual

    show screen inventory
    show screen marker_cursor
    # need to show inventory for scene items as well
    call screen pre_excavation_crime_scene(interactive=True) # player need to take picture

    hide screen inventory
    hide screen marker_cursor
    hide screen pre_excavation_crime_scene

    show screen pre_excavation_crime_scene(interactive=False) # visual only

    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "Great photo! Overall photographs help document the condition of the room before anything is moved or disturbed."
    Nina.character "Do you think this room contains the area of origin"
    
    call Area_Of_Origin from _call_Area_Of_Origin

    Nina.character "Now, let's identify the potential fuel load in this room. Which items could have acted as fuel by igniting, burning, and contributing heat to the fire?"
    call Pick_Fuel_Loads_Menu from _call_Pick_Fuel_Loads_Menu

    $ Nina.show_mood(Mood.TALK, center)
    $ Nina.icon_image = "images/Sprites/side nina normal2.png"
    Nina.character "Fires can involve solid, liquid, or gaseous fuels. There are no gas appliances in this room; we can eliminate the possibility of gas."
    Nina.character "There are solid fuel loads in the room. However, the solid fuels that could ignite and be consumed by the fire still haven't released the full amount of energy that they could."
    Nina.character "Now let's think what about the cause of the fire?"

    call Cause_Of_Fire from _call_Cause_Of_Fire

    $ Nina.hide_character()
    hide screen pre_excavation_crime_scene # hide visual

    show screen inventory
    show screen marker_cursor
    call screen pre_excavation_crime_scene(interactive=True) # player can remove items from scene

    hide screen inventory
    hide screen marker_cursor
    hide screen pre_excavation_crime_scene

    show screen pre_excavation_crime_scene(interactive=False) # visual only

    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "You can start excavation and sample collection, remember to take photos!"
    Nina.character "Use the tools from the inventory to help you"
    $ Nina.hide_character()
    hide screen pre_excavation_crime_scene

    show screen inventory
    show screen marker_cursor
    call screen pre_excavation_crime_scene(interactive=True)

    hide screen inventory
    hide screen marker_cursor
    hide screen pre_excavation_crime_scene

    if not crime_scene.check_scene_items_removed():
        show screen pre_excavation_crime_scene(interactive=False) # visual only
        $ Nina.show_mood(Mood.TALK)
        $ Nina.icon_image = "images/Sprites/side nina normal3.png"
        Nina.character "Good job collecting the evidence."
        Nina.character "Your colleague has collected a negative control for you."
        Nina.character "You can remove the carpet; we need to wash down the floor to see the fire pattern better"
        $ Nina.hide_character()
        hide screen pre_excavation_crime_scene
        $ Cancel_Object()
        show screen inventory
        show screen marker_cursor
        call screen pre_excavation_crime_scene(interactive=True)

    hide screen inventory
    hide screen marker_cursor
    hide screen pre_excavation_crime_scene

    show screen pre_excavation_crime_scene(interactive=False) # visual only
    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "Let's take a picture of the area we just cleared before we start washing the floor"
    $ Nina.hide_character()
    $ Cancel_Object()
    hide screen pre_excavation_crime_scene
    show screen inventory
    show screen marker_cursor
    call screen pre_excavation_crime_scene(interactive=True)

    hide screen inventory
    hide screen marker_cursor
    hide screen pre_excavation_crime_scene

    $ Check_Display_Img()
    scene expression im.Scale(crime_scene.crime_scene_image, config.screen_width, config.screen_height)
    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "It's time to wash down the floor. We have called the fire department to help us with this task. They connected us to a water hose to wash down the floor."
    $ Nina.hide_character()

    $ Cancel_Object()
    # show screen inventory
    show screen marker_cursor
    $ store.can_wash = True
    call screen water_hose_splash

    # hide screen inventory
    scene expression im.Scale(crime_scene.crime_scene_image, config.screen_width, config.screen_height)
    hide screen marker_cursor
    hide screen water_hose_splash
    $ Cancel_Object()

    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "Now that the floor is washed. Let's take a picture of the area"
    $ Nina.hide_character()
    show screen inventory
    show screen marker_cursor
    call screen pre_excavation_crime_scene(interactive=True)

    hide screen inventory
    hide screen marker_cursor
    hide screen pre_excavation_crime_scene
    $ Phase_Four_Inventory()
    $ Cancel_Object()
    $ store.selected_tool = None
    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina happy2.png"
    Nina.character "Now that we have collected our evidence, let's put all items back to it's original space now"
    Nina.character "The pattern on the wooden floor may help you during this process"
    $ Nina.hide_character()
    show screen inventory
    show screen marker_cursor
    call screen put_items_back_scene
    
    hide screen marker_cursor
    show screen put_items_back_scene
    hide screen inventory

    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina happy2.png"
    Nina.character "Great job! We have finished putting all the items back to their original space"
    Nina.character "Before we finish evidence collection, your colleagues found a lighter in another room."
    Nina.character "There are no electrical appliances in this room, so the lighter may be relevant to the ignition sequence. Since it could be connected to the fire cause, what should we do? "
    call Found_Lighter from _call_Found_Lighter

    # hide screen put_items_back_scene
    $ Nina.icon_image = "images/Sprites/side nina laugh.png"
    Nina.character "Great job! We have finished tackling the evidence collection process"
    Nina.character "Let's hand over the evidence"

    stop music fadeout 3.0
    $ Nina.icon_image = "images/Sprites/side nina happy2.png"
    Nina.character "Let's see how you did then!"
    $ Nina.hide_character()
    $ store.can_open_map = True
    $ player_game_mode.completed_evidence_collection = True
    show screen wait_for_map
    hide screen inventory
    call screen player_mistake



label Pick_Fuel_Loads_Menu:

    $ Nina.show_mood(Mood.THINK, left)

    menu:
        "Select the potential fuel loads:"

        "[('{color=#00ff00} The carpet{/color}' if picked_carpet else 'The carpet')]":
            $ picked_carpet = not picked_carpet
            jump Pick_Fuel_Loads_Menu

        "[('{color=#00ff00} The flooring{/color}' if picked_flooring else 'The flooring')]":
            $ picked_flooring = not picked_flooring
            jump Pick_Fuel_Loads_Menu

        "[('{color=#00ff00} The walls{/color}' if picked_walls else 'The walls')]":
            $ picked_walls = not picked_walls
            jump Pick_Fuel_Loads_Menu

        "I'm done selecting":

            if picked_carpet and picked_flooring and not picked_walls:

                $ Nina.show_mood(Mood.TALK, center)
                $ Nina.icon_image = "images/Sprites/side nina normal3.png"
                Nina.character "That's correct! The carpet, flooring, and other combustible materials in the room may all have contributed to the fire."

                return

            else:
                $ Nina.show_mood(Mood.TALK, center)

                if not picked_carpet:
                    $ Crime_Scene_Player.player_had_wrong_answers()
                    $ Nina.icon_image = "images/Sprites/side nina normal2.png"
                    Nina.character "The carpet can ignite and contribute additional fuel to the fire."

                if not picked_flooring:
                    $ Crime_Scene_Player.player_had_wrong_answers()
                    $ Nina.icon_image = "images/Sprites/side nina normal2.png"
                    Nina.character "The flooring is also combustible and should be considered part of the fuel load."

                if picked_walls:
                    $ Crime_Scene_Player.player_had_wrong_answers()
                    $ Nina.icon_image = "images/Sprites/side nina normal2.png"
                    Nina.character "The soot on the walls indicates fire damage, but the walls themselves are not one of the primary fuel loads we're looking for."


                Nina.character "Take another look and identify all of the potential fuel loads."

                jump Pick_Fuel_Loads_Menu

label Area_Of_Origin:

    $ Nina.show_mood(Mood.THINK, left)

    menu:
        "Do you think this room is the area of origin of the fire?"

        "Yes":
            $ Nina.show_mood(Mood.TALK, center)
            $ Nina.icon_image = "images/Sprites/side nina normal3.png"
            Nina.character "Great! Look's like you analyzed the fire patterns in the room correctly!"
            return
        
        "No":
            $ Crime_Scene_Player.player_had_wrong_answers()
            $ Nina.show_mood(Mood.TALK, center)
            $ Nina.icon_image = "images/Sprites/side nina normal2.png"
            Nina.character "Not quite. Look around the fire pattern in the walls and objects closely"
            jump Area_Of_Origin

label Cause_Of_Fire:
    
    $ Nina.show_mood(Mood.THINK, left)

    menu:
        "What do you think is the cause of the fire?"

        "Solids":
            $ Crime_Scene_Player.player_had_wrong_answers()
            $ Nina.show_mood(Mood.TALK, center)
            $ Nina.icon_image = "images/Sprites/side nina normal2.png"
            Nina.character "Not quite. Although there are solid fuel loads in the room and near the origin of fire, they have not been fully consumed by the fire"
            jump Cause_Of_Fire
        
        "Ignitable Liquid":
            $ Nina.show_mood(Mood.TALK, center)
            $ Nina.icon_image = "images/Sprites/side nina normal3.png"
            Nina.character "Great! Before starting our evidence collection process let's clear some items from the scene
            and keep only those items that you think will be necessary to collect items from"
            return
        
        "Gas":
            $ Crime_Scene_Player.player_had_wrong_answers()
            $ Nina.show_mood(Mood.TALK, center)
            $ Nina.icon_image = "images/Sprites/side nina normal2.png"
            Nina.character "There are no gas appliances in this room; we can eliminate the possibility of gas. "
            Nina.character "Let's think about it again."
            jump Cause_Of_Fire

    return


screen pre_excavation_crime_scene(interactive=False):
    layer "master"
    zorder 0

    text "Phase: [crime_scene.phase]"

    add im.Scale(crime_scene.crime_scene_image, config.screen_width, config.screen_height)

    key "mouseup_3" action Function(Cancel_Object)

    # this is for prompts
    if crime_scene.phase == 1 and crime_scene.scene_photo_taken and not store.prompted_to_clear_area:
        timer 0.1 action SetVariable("prompted_to_clear_area", True), Return() # hinting to remove the items in the scene
    elif crime_scene.phase == 2 and crime_scene.removed_scene_items and not store.prompted_to_collect_evidence:
        timer 0.1 action SetVariable("prompted_to_collect_evidence", True) #hinting to collect the evidence in the scene
    elif crime_scene.phase == 3 and crime_scene.check_scene_items_removed() and not store.prompted_to_take_picture_after_clearing_area:
        timer 0.1 action SetVariable("prompted_to_take_picture_after_clearing_area", True), Return() # hinting to take picture of the cleared area
    elif crime_scene.phase == 3 and crime_scene.excavation_photo_taken and not crime_scene.washed_down_floor and not store.prompted_to_wash_area:
        timer 0.1 action SetVariable("prompted_to_wash_area", True), Return() # hinting to wash down the floor
    elif crime_scene.phase == 4 and crime_scene.excavation_photo_taken and crime_scene.washed_down_floor and crime_scene.washed_floor_photo_taken:
        timer 0.1 action Return() # hinting to wash down the floor
    
    $ Check_Phase()

    if SootObject1.image != "":
        imagebutton:
            idle SootObject1.image
            xpos SootObject1.xpos
            ypos SootObject1.ypos
    
    if SootObject2.image != "":
        imagebutton:
            idle SootObject2.image
            xpos SootObject2.xpos
            ypos SootObject2.ypos

    if interactive and crime_scene.phase == 1 and crime_scene.scene_photo_taken and store.prompted_to_clear_area:
        textbutton "Done Removing Items":
            xpos 1400
            ypos 100
            background Frame("#550000AA", 10, 10)
            hover_background Frame("#AA0000CC", 10, 10)
            text_color "#FFFFFF"
            action [SetField(crime_scene, "removed_scene_items", True), Return()] # return prompts to collect evidences
    
    if interactive and crime_scene.phase == 2 and store.prompted_to_collect_evidence and store.selected_evidence is None:
        textbutton "Done Collecting Evidences":
            xpos 1400
            ypos 100
            background Frame("#550000AA", 10, 10)
            hover_background Frame("#AA0000CC", 10, 10)
            text_color "#FFFFFF"
            action If(not crime_scene.check_at_least_one_evidence_collected(), [SetVariable("game_message", "Collect at least 1 evidence"),
            Show("game_message_popup")],
            [If(crime_scene.check_scene_items_removed(), SetVariable("prompted_to_take_picture_after_clearing_area", True), NullAction()),
            SetField(crime_scene, "collected_evidences", True), Return()]) # return prompts to clear area again or take a picture
            
    # allow interaction with scene items (removing them) only in Phase 1 or Phase 2
    # carpet
    if not Carpet.removed:
        if not crime_scene.crime_scene_evidence_items["Carpet"].collected:
            imagebutton:
                sensitive interactive and ((crime_scene.phase == 1) or (crime_scene.phase == 2) or (crime_scene.phase == 3))
                idle Carpet.image_name
                hover im.MatrixColor(Carpet.image_name, im.matrix.brightness(0.2))
                focus_mask True
                xpos Carpet.xpos
                ypos Carpet.ypos
                action If(crime_scene.phase == 1 or crime_scene.phase == 3, 
                [SetVariable("selected_item", crime_scene.scene_items["Carpet"]), Show("remove_object")],
                [Hide("pre_excavation_crime_scene"), Show("ZoomedInScene")])
        else:
            imagebutton:
                sensitive interactive and ((crime_scene.phase == 1) or (crime_scene.phase == 2) or (crime_scene.phase == 3))
                idle Carpet.cut_image
                hover im.MatrixColor(Carpet.cut_image, im.matrix.brightness(0.2))
                focus_mask True
                xpos Carpet.xpos
                ypos Carpet.ypos
                action If(crime_scene.phase == 1 or crime_scene.phase == 3, 
                [SetVariable("selected_item", crime_scene.scene_items["Carpet"]), Show("remove_object")],
                [Hide("pre_excavation_crime_scene"), Show("ZoomedInScene")])
    
    # floor 
    if crime_scene.phase == 2 and interactive and store.prompted_to_collect_evidence:
        button:
            xpos 915
            ypos 655
            xysize (100, 100)
            background Solid("#2e202040")
            hover_background Solid("#ff000040")
            action [Hide("pre_excavation_crime_scene"), Show("ZoomedInScene")]
    
    if interactive and store.prompted_to_collect_evidence:
        imagebutton:
            idle im.Scale("notebook_icon.png", 80, 80)
            hover im.Scale("notebook_icon_hover.png", 80, 80)
            xpos 1800
            ypos 0
            action [Show("Crime_Scene_Manual")]


screen remove_object():

    modal True
    zorder 2000

    frame:
        xalign 0.5
        yalign 0.5
        padding (30, 20)

        vbox:
            spacing 20

            text "Remove this object?"

            textbutton "Yes":
                action [SetField(selected_item, "removed", True), SetVariable("selected_item", None), Function(Check_Phase), Hide("remove_object"), Show("pre_excavation_crime_scene", interactive=True)]

            textbutton "No":
                action [SetVariable("selected_item", None), Function(Check_Phase), Hide("remove_object")]

screen ZoomedInScene():

    add im.Scale(store.display_image, config.screen_width, config.screen_height)

    key "mouseup_3" action Function(Cancel_Object)

    $ Check_Display_Img()
    
    # carpet image imbedded with floor image
    if not Carpet.removed:
        if not crime_scene.crime_scene_evidence_items["Carpet"].cut:
            imagebutton:
                sensitive (store.selected_evidence is None) or (store.selected_evidence is not None and store.selected_evidence.name == "Carpet")
                idle im.Scale(crime_scene.crime_scene_evidence_items["Carpet"].image_name, 1800, 1200)
                hover im.Scale(im.MatrixColor(crime_scene.crime_scene_evidence_items["Carpet"].image_name, im.matrix.brightness(0.2)), 1800, 1200)
                focus_mask True
                xpos 35
                ypos -55
                action If(crime_scene.crime_scene_evidence_items["Carpet"].collected,
                [SetVariable("game_message", "You already collected this evidence"), Show("game_message_popup")],
                If (store.selected_evidence is None, [SetVariable("selected_evidence", crime_scene.crime_scene_evidence_items["Carpet"]), Function(drop_tool, "Carpet", "Carpet")], 
                If (store.selected_evidence is not None, [Function(drop_tool, "Carpet", "Carpet")])))
        else:
            imagebutton:
                sensitive (store.selected_evidence is None) or (store.selected_evidence is not None and store.selected_evidence.name == "Carpet")
                idle im.Scale(crime_scene.crime_scene_evidence_items["Carpet"].cut_image, 1800, 1200)
                hover im.Scale(im.MatrixColor(crime_scene.crime_scene_evidence_items["Carpet"].cut_image, im.matrix.brightness(0.2)), 1800, 1200)
                focus_mask True
                xpos 65
                ypos -55
                action If(crime_scene.crime_scene_evidence_items["Carpet"].collected,
                [SetVariable("game_message", "You already collected this evidence"), Show("game_message_popup")],
                If (store.selected_evidence is None, [SetVariable("selected_evidence", crime_scene.crime_scene_evidence_items["Carpet"]), Function(drop_tool, "Carpet", "Carpet")], 
                If (store.selected_evidence is not None, [Function(drop_tool, "Carpet", "Carpet")])))
    
    # floor
    button:
        sensitive (store.selected_evidence is None) or (store.selected_evidence is not None and store.selected_evidence.name == "Floor")
        xpos 830
        ypos 430
        xysize (230, 230)
        background Solid("#2e202040")
        hover_background Solid("#ff000040")
        focus_mask True
        action If(crime_scene.crime_scene_evidence_items["Floor"].collected,
        [SetVariable("game_message", "You already collected this evidence"), Show("game_message_popup")],
        If (store.selected_evidence is None, [SetVariable("selected_evidence", crime_scene.crime_scene_evidence_items["Floor"]), Function(drop_tool, "Floor", "Floor")],
        If (store.selected_evidence is not None, [Function(drop_tool, "Floor", "Floor")])))
    
    # mason jar
    if store.selected_evidence is not None and store.selected_evidence.current_step() is not None and store.selected_evidence.current_step().image != "":
        imagebutton:
            idle im.Scale(store.selected_evidence.current_step().image, 500, 400)
            hover im.Scale(im.MatrixColor(store.selected_evidence.current_step().image, im.matrix.brightness(0.2)), 500, 400)
            focus_mask True
            xpos 1400
            ypos 700
            action If (store.selected_evidence is not None,
            [Function(drop_tool, store.selected_evidence.name, "MasonJar")])
    
    # evidence marker
    if store.selected_evidence is not None and store.selected_evidence.marked:
        imagebutton:
            idle im.Scale(tools["Evidence Marker"].image_name, 250, 250)
            xpos 1710
            ypos 850

    imagebutton:
        idle im.Scale("notebook_icon.png", 80, 80)
        hover im.Scale("notebook_icon_hover.png", 80, 80)
        xpos 1800
        ypos 0
        action [Show("Crime_Scene_Manual")]
    
    if store.selected_evidence is None:
        imagebutton:
            idle "images/UI/left_arrow.png"
            hover "images/UI/left_arrow_hover.png"
            xpos 250
            ypos 850
            action If (not store.playing_anim, [Show("pre_excavation_crime_scene", interactive=True), Hide("ZoomedInScene")])
    
    if store.selected_evidence is None:
        text "Click on evidence or use tools to choose evidence to collect":
            xpos 500
            ypos 0
            size 30
            color "#FFFFFF"
    else:
        text "Selected Evidence to collect: [store.selected_evidence.name]":
            xpos 700
            ypos 0
            size 30
            color "#FFFFFF"

screen marker_cursor():
    zorder 10000
    if store.object_selected:

        timer 0.01 repeat True action Function(renpy.restart_interaction)

        $ mx, my = renpy.get_mouse_pos()

        if store.selected_tool is not None:
            if store.selected_tool.image_name != "":
                $ w, h = renpy.image_size(store.selected_tool.image_name)
                if w != None and h != None:
                    $ x = int(mx - w / 2)
                    $ y = int(my - h / 2)
                if x != None and y != None:
                    add store.selected_tool.image_name:
                        xpos x
                        ypos y
            elif store.object_selected and store.selected_tool is not None and store.selected_tool.name == "Water Hose":
                add Animation(
                    "images/Toolbox Items/hose0.png", 0.08,
                    "images/Toolbox Items/hose1.png", 0.08,
                    "images/Toolbox Items/hose2.png", 0.08,
                    "images/Toolbox Items/hose3.png", 0.08,
                    "images/Toolbox Items/hose4.png", 0.08,
                    "images/Toolbox Items/hose5.png", 0.08,
                    "images/Toolbox Items/hose6.png", 0.08,
                    "images/Toolbox Items/hose7.png", 0.08):
                    xpos mx
                    ypos my
                    anchor (0.5, 0.5)
                    rotate -90
        elif store.selected_item is not None:
            if store.selected_item.image_name != "":
                $ w, h = renpy.image_size(store.selected_item.image_name)
                if w != None and h != None:
                    $ x = int(mx - w / 2)
                    $ y = int(my - h / 2)
                if x != None and y != None:
                    add store.selected_item.image_name:
                        xpos x
                        ypos y

screen water_hose_splash():
    text "Phase: [crime_scene.phase]"

    if store.selected_tool is not None and store.selected_tool.name == "Water Hose":
        on "show" action Play("music", "audio/water_hose.mp3", loop=True)
    # elif selected_tool is not None and selected_tool.name == "Towel":
    #     on "call" action Stop("sound")
    
    # if SootManager.check_all_soot_washed():
    #     on "call" action Play("sound", "audio/Dripping.mp3")

    if not SootObject1.is_cleaned():
        if SootObject1.image != "":
            imagebutton:
                idle SootObject1.image
                xpos SootObject1.xpos
                ypos SootObject1.ypos
        mousearea:
            if selected_tool is not None:
                if selected_tool.name == "Water Hose" and SootObject1.state == SootState.UNCLEANED:
                    hovered Function(SootObject1.set_washed, True)
                elif selected_tool.name == "Towel" and SootObject1.state == SootState.WASHED:
                    hovered Function(SootObject1.set_dried, True)
            xpos SootObject1.xpos
            ypos SootObject1.ypos
            xsize 300
            ysize 300

    if not SootObject2.is_cleaned():
        if SootObject2.image != "":
            imagebutton:
                idle SootObject2.image
                xpos SootObject2.xpos
                ypos SootObject2.ypos
        mousearea:
            if selected_tool is not None:
                if selected_tool.name == "Water Hose" and SootObject2.state == SootState.UNCLEANED:
                    hovered Function(SootObject2.set_washed, True)
                elif selected_tool.name == "Towel" and SootObject2.state == SootState.WASHED:
                    hovered Function(SootObject2.set_dried, True)
            xpos SootObject2.xpos
            ypos SootObject2.ypos
            xsize 300
            ysize 300
        
    $ Check_Wash_Phase()

    if SootManager.check_all_soot_cleaned():
        timer 0.1 action Return()

    imagebutton:
        idle im.Scale("notebook_icon.png", 80, 80)
        hover im.Scale("notebook_icon_hover.png", 80, 80)
        xpos 1800
        ypos 0
        action [Show("Crime_Scene_Manual")]


screen put_items_back_scene():
    layer "master"
    zorder 0
    text "Phase: [crime_scene.phase]"
    
    key "mouseup_1" action Function(place_scene_item) # place item if selected and mouse is clicked

    $ Phase_Four_Inventory() # add scene items to inventory as long as it is not spawned

    # To spawn scene items

    if crime_scene.scene_items["Carpet"].spawned:
        if not crime_scene.crime_scene_evidence_items["Carpet"].collected:
            imagebutton:
                idle Carpet.image_name
                xpos Carpet.xpos
                ypos Carpet.ypos
        else:
            imagebutton:
                idle Carpet.cut_image
                xpos Carpet.xpos
                ypos Carpet.ypos
    
    if crime_scene.check_scene_items_put_back():
        timer 0.1 action Return()

    imagebutton:
        idle im.Scale("notebook_icon.png", 80, 80)
        hover im.Scale("notebook_icon_hover.png", 80, 80)
        xpos 1800
        ypos 0
        action [Show("Crime_Scene_Manual")]

label Found_Lighter:

    $ Nina.show_mood(Mood.THINK, left)

    menu:
        "What do you think we should do about the lighter found in the scene?"

        "Notify the Forensic Identification officer":
            $ Nina.show_mood(Mood.TALK, center)
            $ Nina.icon_image = "images/Sprites/side nina normal3.png"
            Nina.character "That's correct! The lighter may be relevant, but as fire investigators, we do not collect this type of physical evidence ourselves. We should notify the forensic identification officer so it can be properly documented and collected."
            $ store.lighter_given_to_ED = True
            return

        "Collect the Evidence":
            $ Nina.show_mood(Mood.TALK, center)
            $ Nina.icon_image = "images/Sprites/side nina dismayed1.png"
            Nina.character " Not quite. Although the lighter may be relevant, collecting this type of physical evidence is outside the fire investigator’s role and area of expertise. We should notify the forensic identification officer so it can be handled properly. "
            $ store.lighter_given_to_ED = False
            return

screen player_mistake():
    zorder 2000
    
    frame:
        xalign 0.5
        yalign 0.5

        vbox:
            spacing 15

            text "Investigation Mistakes"

            text "Wrong Tools Used: [Crime_Scene_Player.wrong_tools_used]"
            text "Wrong Answers / Missed Answers: [Crime_Scene_Player.wrong_answers]"
            text "Tools Used at Wrong Time: [Crime_Scene_Player.using_tools_at_wrong_time]"
            text "Contaminated Evidence: [Crime_Scene_Player.contaminated_evidence]"
            text "Attempted to touch evidence/tools with no gloves:  [Crime_Scene_Player.touching_evid_with_no_gloves]"
            text "Wrong Gloves Used: [Crime_Scene_Player.wrong_gloves]"

            text "Total Mistakes: [Crime_Scene_Player.wrong_tools_used + Crime_Scene_Player.wrong_answers + \
            Crime_Scene_Player.using_tools_at_wrong_time + Crime_Scene_Player.contaminated_evidence + Crime_Scene_Player.touching_evid_with_no_gloves + \
            Crime_Scene_Player.wrong_gloves]"

            if not player_equip.wearing_clothes:
                text "Did not wear full body covering"
            
            if not player_equip.wearing_boots:
                text "Did not wear protective boots"
            
            if not store.lighter_given_to_ED:
                text "Did not give the lighter to the Forensic Identification officer"

            text "Press P to open Map to continue when you are done"



screen game_message_popup():

    zorder 2000

    frame:
        xalign 0.5
        yalign 0.5
        padding (30, 20)

        text game_message:
            size 40

    timer 1.5 action Hide("game_message_popup")

screen Crime_Scene_Manual():

    zorder 2000

    modal True

    imagebutton:
        idle im.Scale("evidence_collection_Manual.jpg", 1200, 800)
        # hover im.Scale(im.MatrixColor("evidence_collection_Manual.jpg", im.matrix.brightness(0.2)), 350, 80)
        xalign 0.5
        yalign 0.5
        
    imagebutton:
        idle "images/UI/left_arrow.png"
        hover "images/UI/left_arrow_hover.png"
        xpos 250
        ypos 850
        action [Hide("Crime_Scene_Manual")]
