default picked = False
default lab_tool = None
default lab_processes = {}
default picked_evidence = None
default image_evidence = ""
default selected_lab_tool = False
default current_lab_screen = ""
default next_lab_screen = ""
default next_holding_tool = ""
default dialogue = ""

default holding = False
default hovered_object_name = ""
default play_animation = ""
default playing_anim = False
default show_graph = False

# knowledge
default fire_dynamics_answer = "__________"
default fuel_load_answer = "__________"
default ignition_sequence_answer = "__________"

# Oven stuff
default oven_time = ""
default oven_temperature = ""
default oven_time_set = False
default oven_temperature_set = False

init 10 python:

    config.overlay_screens.append("tool_cursor")
    
    syringe_extract_anim = Animation(
    "images/Toolbox Items/syringe_01.png", 1.0,
    "images/Toolbox Items/syringe_02.png", 1.0,
    "images/Toolbox Items/syringe_03.png", 1.0,
    repeat=False, Loop=False)

    syringe_pump_animation = Animation(
    "images/Toolbox Items/syringe_06.png", 1.0,
    "images/Toolbox Items/syringe_05.png", 1.0,
    "images/Toolbox Items/syringe_04.png", 1.0,
    repeat=False, Loop=False)

    def lab_phase():
        return

    def Drop_Lab_Tool():
        if not store.holding:
            store.selected_lab_tool = False
            store.lab_tool = None
        else:
            store.game_message = "Cannot discard held item"
            renpy.show_screen("lab_game_message_popup")
    
    def Check_Evidence_In_Inventory(name: str) -> bool:
        # for items in evidence.
        return False

    def finish_oven_process():

        store.picked_evidence.items["Oven"] = "images/Toolbox Items/open_oven.png"

        store.game_message = "Vial one is done incubating and is put back in the fume hood!"
        renpy.show_screen("lab_game_message_popup")

        store.picked_evidence.items["VialOne"] = "images/Toolbox Items/baked_vial.png"
        store.picked_evidence.items["Oven"] = "Oven.png"

    def complete_lab_step(clicked_target: str):

        step = picked_evidence.current_step()

        if step is None:
            return

        if store.lab_tool is None and step.actor != "":
            return


        # Check tool
        if step.actor != "" and not store.selected_lab_tool or (store.lab_tool is not None and store.lab_tool.name != step.actor):
            Crime_Scene_Player.player_used_wrong_tool()
            store.game_message = "Wrong tool!"
            renpy.show_screen("lab_game_message_popup")
            Drop_Lab_Tool()
            return

        if step.actor == "" and store.selected_lab_tool and store.lab_tool is not None:
            store.game_message = "Maybe you should not use a tool!"
            renpy.show_screen("lab_game_message_popup")
            Drop_Lab_Tool()
            return

        # Check target
        if clicked_target != step.target:
            Crime_Scene_Player.player_used_toolds_at_wrong_object()
            store.game_message = "This is not the correct target to use this object!"
            renpy.show_screen("lab_game_message_popup")
            return
        
        if clicked_target in store.picked_evidence.items:
            store.picked_evidence.items[clicked_target] = step.image
        
        if store.holding and step.holding_tool == "":
            store.selected_lab_tool = False
            store.lab_tool = None
            store.holding = False
        
        if step.animation != "":
            store.play_animation = step.animation
            store.playing_anim = True
            renpy.restart_interaction()
        

        picked_evidence.advance_process()

        Drop_Lab_Tool()
        
        store.dialogue = step.dialogue
        store.next_holding_tool = step.holding_tool

        if step.dialogue != "":
            store.game_message = step.dialogue
        
        # no animation you can show dialogue right away
        if step.animation == "":
            renpy.show_screen("lab_game_message_popup")

        if store.picked_evidence.current_position < 0 or store.picked_evidence.current_position >= len(store.picked_evidence.process):
            renpy.hide_screen("Main_Lab_Scene")
            renpy.hide_screen("Fume_Hood_Scene")
            renpy.jump("show_graph")

    def player_holding(holding: bool):
        if store.next_holding_tool != "":
            store.selected_lab_tool = True
            store.lab_tool = tools[store.next_holding_tool]
            store.holding = holding

    def load_process_lab_items(filename: str):
        """
        This function is used to load items from a json file. It returns a
        dictionary of item names to their respective Item objects.
        """

        with renpy.file(filename) as item_file:
            item_data = json.loads(item_file.read().decode("utf-8"))
        
        for item in item_data:

            process = []
            for step in item["process"]:
                process.append(LabProcess(actor=step["actor"], target=step["target"], animation=step.get("animation", ""), image=step.get("image", ""), holding_tool=step.get("holding_tool", ""), dialogue=step.get("dialogue", "")))
            
            new_item = LabSceneItem(item["name"], item["description"], item["image_name"], process)

            store.lab_processes[item["name"]] = new_item
    
    def Reset_Lab_Scene():
        store.picked = False
        store.lab_tool = None
        store.lab_processes = {}
        if store.picked_evidence is not None:
            store.picked_evidence.reset_labscene_item()
        store.picked_evidence = None
        store.image_evidence = ""
        store.selected_lab_tool = False
        store.current_lab_screen = ""
        store.next_lab_screen = ""
        store.next_holding_tool = ""
        store.dialogue = ""

        store.holding = False
        store.hovered_object_name = ""
        store.play_animation = ""
        store.playing_anim = False
        store.show_graph = False

        player_equip.wearing_gloves = False
        player_equip.gloves_type = ""
        player_equip.gloves_contaminated = False

        # Oven stuff
        store.oven_time = ""
        store.oven_temperature = ""
        store.oven_time_set = False
        store.oven_temperature_set = False

        store.fire_dynamics_answer = "__________"
        store.fuel_load_answer = "__________"
        store.ignition_sequence_answer = "__________"

        # mistakes
        Crime_Scene_Player.reset_mistakes()

    def check_forensic_answers():

        correct = True

        if store.fire_dynamics_answer != "living room":
            correct = False

        if store.fuel_load_answer != "ignitable liquid":
            correct = False

        if store.ignition_sequence_answer != "application of an open flame to a fuel load in the area of origin":
            correct = False

        if correct:
            store.game_message = "All answers are correct!"
            renpy.show_screen("lab_game_message_popup")
            renpy.hide_screen("forensic_fill_blanks")
            renpy.jump("Lab_Errors")

        else:
            store.game_message = "Some answers are incorrect. Try again."
            renpy.show_screen("lab_game_message_popup")

screen lab_scene_get_ready():
    # waiting to get ready
    textbutton "I am Ready":
        xpos 1400
        ypos 300
        background Frame("#550000AA", 30, 30)
        hover_background Frame("#9f3f3f80", 30, 30)
        text_color "#FFFFFF"
        action [Play("sound", "audio/click.mp3"), Hide("lab_scene_get_ready"), Hide("inventory"), Return()]

label lab:

    $ store.can_open_map = False
    hide screen wait_for_map
    hide screen world_map

    $ Reset_Lab_Scene()

    $ load_process_lab_items("jsons/lab_evidence.json")
    $ import json

    $ character_data[Nina.name] = Nina
        

    $ Crime_Scene_Player.gloves_contaminated = False
    $ Crime_Scene_Player.wearing_gloves = False
    $ Crime_Scene_Player.gloves_type = ""

    $ tools = load_items("jsons/toolbox.json")
    $ toolbox.reset_inventory()
    $ toolbox.add_to_inventory(tools["Nitro Gloves"])
    $ toolbox.add_to_inventory(tools["Safety Goggles"])
    $ toolbox.add_to_inventory(tools["Lab Coat"])

    scene expression im.Scale("lab_scene_bg.png", config.screen_width, config.screen_height)

    play music "audio/lab_audio.mp3" fadein 1.0 fadeout 1.0 loop 

    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "We are at the lab now."
    Nina.character " Let’s make sure you are wearing the appropriate personal protective equipment before entering the lab."

    show screen inventory
    call screen lab_scene_get_ready

    Nina.character "Looks like you are ready now."

    if player_game_mode.game_mode == Mode.EASY:
        $ evids = load_items("jsons/evidence.json")
        $ crime_scene_evidence.reset_inventory()
        $ store.collected_evidence_list = ["Floor Sample", "Carpet Sample", "Negative Control"]
    elif player_game_mode.game_mode == Mode.HARD:
        $ store.collected_evidence_list.append("Negative Control")

    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "During the evidence scene we collected evidences and are now going to analyze them in the GCMS machine"
    Nina.character "Before we proceed, let's pick the correct GCMS machine to use."

    jump Pick_Machine

label Pick_Machine:
    
    window hide

    $ choice = renpy.call_screen("choose_machine")

    if choice == "GCMS":
        $ Nina.show_mood(Mood.TALK, center)
        $ Nina.icon_image = "images/Sprites/side nina normal3.png"
        Nina.character "Great! Seems like you know what you are doing"
        jump Pick_Evidence_Scene
        
    
    $ Crime_Scene_Player.player_had_wrong_answers()
    $ Nina.show_mood(Mood.TALK, center)
    $ Nina.icon_image = "images/Sprites/side nina normal2.png"
    Nina.character "Not quite."
    Nina.character "Let's think about it again."
    jump Pick_Machine

screen choose_machine():

    add im.Scale("green_bg.jpg", config.screen_width, config.screen_height)


    text "Pick the correct GCMS Machine to Use":
        xalign 0.5
        ypos 50
        size 50
        color "#FFFFFF"

    # GCMS
    imagebutton:
        idle "GCMS1.png"
        hover im.MatrixColor("GCMS1.png", im.matrix.brightness(0.2))

        xpos 200
        ypos 300

        action Return("GCMS")

    # LCMS
    imagebutton:
        idle "LCMS1.png"
        hover im.MatrixColor("LCMS1.png", im.matrix.brightness(0.2))

        xpos 1100
        ypos 350

        action Return("LCMS")

screen choose_evidence():

    add im.Scale("green_bg.jpg", config.screen_width, config.screen_height)


    text "Pick any one evidence to analyze":
        xalign 0.5
        ypos 50
        size 50
        color "#FFFFFF"
    
    if "Carpet Sample" in store.collected_evidence_list:
        # carpet sample
        imagebutton:
            idle "images/Evidence/lab_carpet_jar.png"
            hover im.MatrixColor("images/Evidence/lab_carpet_jar.png", im.matrix.brightness(0.2))

            xpos 400
            ypos 350

            action [Function(use_carpet_sample_evidence), Return()]

        text "Carpet Sample":
            xpos 400
            ypos 600
            size 30
            color "#FFFFFF"
    
    if "Floor Sample" in store.collected_evidence_list:
        # Floor Sample
        imagebutton:
            idle "images/Evidence/lab_floor_sample_jar.png"
            hover im.MatrixColor("images/Evidence/lab_floor_sample_jar.png", im.matrix.brightness(0.2))

            xpos 900
            ypos 350

            action [Function(use_floor_sample_evidence), Return()]
        
        text "Floor Sample":
            xpos 900
            ypos 600
            size 30
            color "#FFFFFF"

    # negative control sample
    imagebutton:
        idle "images/Toolbox Items/empty_mason_jar.png"
        hover im.MatrixColor("images/Toolbox Items/empty_mason_jar.png", im.matrix.brightness(0.2))

        xpos 1400
        ypos 350

        action [Function(use_negative_control_evidence), Return()]
    
    text "Negative Control":
        xpos 1400
        ypos 600
        size 30
        color "#FFFFFF"

label Pick_Evidence_Scene:

    hide screen choose_machine

    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "Now let's pick one evidence to work with."

    $ Nina.show_mood(Mood.THINK, right)
    call screen choose_evidence

    # hide screen inventory
    hide screen choose_evidence

    $ Nina.show_mood(Mood.TALK, center)
    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "Now that you have picked your evidence let's start"
    $ toolbox.reset_inventory()
    $ toolbox.add_to_inventory(tools["Nitro Gloves"])
    $ toolbox.add_to_inventory(tools["Syringe"])
    $ toolbox.add_to_inventory(tools["Charcoal Strip"])
    $ toolbox.add_to_inventory(tools["Tweezer"])
    $ toolbox.add_to_inventory(tools["PipetteTips"])
    $ toolbox.add_to_inventory(tools["PipetteWithNoTips"])
    $ crime_scene_evidence.reset_inventory()
    window hide

    $ selected_inventory = toolbox
    show screen inventory
    call screen Main_Lab_Scene


screen Main_Lab_Scene():

    add im.Scale("empty_space.webp", config.screen_width, config.screen_height)

    key "mouseup_1" action Function(Drop_Lab_Tool)
    key "mouseup_2" action Function(Drop_Lab_Tool)
    key "mouseup_3" action Function(Drop_Lab_Tool)

    text "The Chemistry Table":
        xalign 0.5
        ypos 50
        size 50
        color "#FFFFFF"

    # GCMS
    imagebutton:
        idle "GCMS1.png"
        hover im.MatrixColor("GCMS1.png", im.matrix.brightness(0.2))
        focus_mask True
        xpos 240
        ypos 120
        hovered SetVariable("hovered_object_name", "GCMS Machine")
        unhovered SetVariable("hovered_object_name", "")
        action [Function(complete_lab_step, "GCMS")]

    # Oven
    if store.picked_evidence.items["Oven"] != "":
        imagebutton:
            # target = "Oven"
            idle store.picked_evidence.items["Oven"]
            hover im.MatrixColor(store.picked_evidence.items["Oven"] , im.matrix.brightness(0.2))
            focus_mask True
            xpos 850
            ypos 200
            hovered SetVariable("hovered_object_name", "Oven")
            unhovered SetVariable("hovered_object_name", "")
            action If(store.picked_evidence.items["Oven"] != "images/Toolbox Items/filled_oven.png",
            Function(complete_lab_step, "Oven"), Show("OvenScene"))
    
    imagebutton:
        idle "images/UI/right_arrow.png"
        hover "images/UI/right_arrow_hover.png"
        focus_mask True
        xpos 1600
        ypos 850
        action [Show("Fume_Hood_Scene"), Hide("Main_Lab_Scene")]
    
    $ mx, my = renpy.get_mouse_pos()

    if hovered_object_name != "":
        frame:
            xpos mx
            ypos my - 20
            xanchor 0.5
            yanchor 1.0

            text hovered_object_name:
                size 32
                color "#FFFFFF"
    
    imagebutton:
        idle im.Scale("notebook_icon.png", 80, 80)
        hover im.Scale("notebook_icon_hover.png", 80, 80)
        xpos 1800
        ypos 0
        action [Show("Lab_Scene_Manual")]

screen Fume_Hood_Scene():

    key "mouseup_3" action Function(Drop_Lab_Tool)

    text "Fume Hood":
        xalign 0.5
        ypos 50
        size 50
        color "#FFFFFF"

    add im.Scale("fume hood.jpg", config.screen_width, config.screen_height)
    # Vortex Mixer
    imagebutton:
        # target = "Vortex Mixer"
        idle "VortexMixer.png"
        hover im.MatrixColor("VortexMixer.png", im.matrix.brightness(0.2))
        focus_mask True
        xpos 500
        ypos 650
        hovered SetVariable("hovered_object_name", "Vortex Mixer")
        unhovered SetVariable("hovered_object_name", "")
        action [Function(complete_lab_step, "Vortex Mixer")]
    
    imagebutton:
        # target = "DCM bottle"
        idle "images/Toolbox Items/Dichloromethane.png"
        hover im.MatrixColor("images/Toolbox Items/Dichloromethane.png", im.matrix.brightness(0.2))
        xpos 750
        ypos 550
        hovered SetVariable("hovered_object_name", "Dichloromethane")
        unhovered SetVariable("hovered_object_name", "")
        action Function(complete_lab_step, "DCM Bottle")

    # Vials
    if store.picked_evidence.items["VialOne"] != "":
        imagebutton:
            idle store.picked_evidence.items["VialOne"]
            hover im.MatrixColor(store.picked_evidence.items["VialOne"], im.matrix.brightness(0.2))
            focus_mask True
            xpos 800
            ypos 800
            hovered SetVariable("hovered_object_name", "Vial #1")
            unhovered SetVariable("hovered_object_name", "")
            action If(
                store.picked_evidence.items["VialOne"] == "images/Toolbox Items/baked_vial.png",
                [
                    Function(complete_lab_step, "VialOne"),
                    Function(player_holding, True)
                ],
                If(
                    store.picked_evidence.items["VialOne"] == "images/Toolbox Items/air_filled_vial.png",
                    [
                        SetDict(store.picked_evidence.items, "VialOne", ""),
                        Function(use_air_filled_vial)
                    ],
                    Function(complete_lab_step, "VialOne")
                )
            )
    
    if store.picked_evidence.items["VialTwo"] != "":
        imagebutton:
            idle store.picked_evidence.items["VialTwo"]
            hover im.MatrixColor(store.picked_evidence.items["VialTwo"], im.matrix.brightness(0.2))
            focus_mask True
            xpos 950
            ypos 800
            hovered SetVariable("hovered_object_name", "Vial #2")
            unhovered SetVariable("hovered_object_name", "")
            action If(store.picked_evidence.items["VialTwo"] == "images/Toolbox Items/vial_with_charcoal_and_DCM.png",
            [SetDict(store.picked_evidence.items, "VialTwo", ""),  Function(use_filled_vial_two)], Function(complete_lab_step, "VialTwo"))
            
    if store.picked_evidence.items["VialThree"] != "":
        imagebutton:
            idle store.picked_evidence.items["VialThree"] 
            hover im.MatrixColor(store.picked_evidence.items["VialThree"] , im.matrix.brightness(0.2))
            focus_mask True
            xpos 1100
            ypos 800
            hovered SetVariable("hovered_object_name", "Vial #3")
            unhovered SetVariable("hovered_object_name", "")
            action If(store.picked_evidence.items["VialThree"] == "images/Toolbox Items/Vial_liquid.png",
            [SetDict(store.picked_evidence.items, "VialThree", ""),  Function(use_filled_vial_three)
            ], Function(complete_lab_step, "VialThree"))

    # Evidence jar
    if store.picked_evidence.image_name != "":
        imagebutton:
            idle store.picked_evidence.image_name
            hover im.MatrixColor(store.picked_evidence.image_name, im.matrix.brightness(0.2))
            focus_mask True
            xpos 1350
            ypos 750
            hovered SetVariable("hovered_object_name", "Evidence Jar")
            unhovered SetVariable("hovered_object_name", "")
            action [Function(complete_lab_step, "EvidenceJar")]
    
    imagebutton:
        idle "images/UI/left_arrow.png"
        hover "images/UI/left_arrow_hover.png"
        xpos 250
        ypos 850
        action If (not store.playing_anim, [Show("Main_Lab_Scene"), Hide("Fume_Hood_Scene")])
    
    $ mx, my = renpy.get_mouse_pos()

    if hovered_object_name != "":
        frame:
            xpos mx
            ypos my - 20
            xanchor 0.5
            yanchor 1.0

            text hovered_object_name:
                size 32
                color "#FFFFFF"
    
    imagebutton:
        idle im.Scale("notebook_icon.png", 80, 80)
        hover im.Scale("notebook_icon_hover.png", 80, 80)
        xpos 1800
        ypos 0
        action [Show("Lab_Scene_Manual")]


screen OvenScene():

    add im.Scale("images/oven/oven_interface_bg.png", config.screen_width, config.screen_height)

    # Adjust Time button
    imagebutton:
        idle im.Scale("images/oven/oven_adjust_time_button_idle.png", 600, 400)
        hover im.Scale("images/oven/oven_adjust_time_button_hover.png", 600, 400)
        xpos 700
        ypos 170
        action Show("AdjustTime")


    # Only show temperature button after time is set
    imagebutton:
        idle im.Scale("images/oven/oven_adjust_temperature_button_idle.png", 600, 400)
        hover im.Scale("images/oven/oven_adjust_temperature_button_hover.png", 600, 400)
        xpos 700
        ypos 500
        action Show("AdjustTemperature")


    # Show start only when both are correct
    if oven_time_set and oven_temperature_set:
        imagebutton:
            idle "images/oven/oven_start_button_idle.png"
            hover "images/oven/oven_start_button_idle.png"
            action [Hide("OvenScene"), SetDict(store.picked_evidence.items, "Oven", "images/Toolbox Items/closed_oven.png"), Show("oven_heating_timer")]


screen AdjustTime():

    modal True

    imagebutton:
        idle im.Scale("notebook_icon.png", 80, 80)
        hover im.Scale("notebook_icon_hover.png", 80, 80)
        xpos 1800
        ypos 0
        action Show("Lab_Scene_Manual")

    frame:
        xalign 0.5         # Move the whole keypad to the right
        yalign 0.5
        padding (30, 30)

        vbox:
            spacing 20

            text "Set Time":
                size 40
                xalign 0.5
            
            text "Minutes":
                size 40
                xpos 140
                ypos 20

            text "[oven_time]":
                size 60
                xalign 0.5

            grid 3 4:
                spacing 40

                for i in range(1, 10):

                    textbutton "[i]":
                        xsize 120
                        ysize 120

                        background Solid("#c97f7f")
                        hover_background Solid("#DDDDDD")

                        text_color "#000000"
                        text_xalign 0.5
                        text_yalign 0.5
                        action If(len(oven_time) < 2, SetVariable("oven_time", oven_time + str(i)))

                textbutton "Del":
                    xsize 120
                    ysize 120

                    background Solid("#c97f7f")
                    hover_background Solid("#DDDDDD")
                    text_color "#000000"
                    text_xalign 0.5
                    text_yalign 0.5

                    action SetVariable("oven_time", oven_time[:-1])

                textbutton "0":
                    xsize 120
                    ysize 120

                    background Solid("#c97f7f")
                    hover_background Solid("#DDDDDD")
                    text_color "#000000"
                    text_xalign 0.5
                    text_yalign 0.5
                    action If(len(oven_time) < 2, SetVariable("oven_time", oven_time + "0"))

                textbutton "Enter":
                    xsize 120
                    ysize 120

                    background Solid("#c97f7f")
                    hover_background Solid("#DDDDDD")
                    text_color "#000000"
                    text_xalign 0.5
                    text_yalign 0.5

                    action If(oven_time == "60", [SetVariable("oven_time_set", True), Hide("AdjustTime")], Function(renpy.notify, "Incorrect time"))


screen AdjustTemperature():

    modal True

    imagebutton:
        idle im.Scale("notebook_icon.png", 80, 80)
        hover im.Scale("notebook_icon_hover.png", 80, 80)
        xpos 1800
        ypos 0
        action Show("Lab_Scene_Manual")

    frame:
        xalign 0.5         # Move the whole keypad to the right
        yalign 0.5
        padding (30, 30)

        vbox:
            spacing 20

            text "Set Temperature":
                size 40
                xalign 0.5

            text "Degrees Celsius":
                size 40
                xpos 65
                ypos 20

            text "[oven_temperature]":
                size 60
                xalign 0.5

            grid 3 4:
                spacing 40

                for i in range(1, 10):

                    textbutton "[i]":
                        xsize 120
                        ysize 120

                        background Solid("#c97f7f")
                        hover_background Solid("#DDDDDD")

                        text_color "#000000"
                        text_xalign 0.5
                        text_yalign 0.5
                        action If(len(oven_temperature) < 2, SetVariable("oven_temperature", oven_temperature + str(i)))

                textbutton "Del":
                    xsize 120
                    ysize 120

                    background Solid("#c97f7f")
                    hover_background Solid("#DDDDDD")
                    text_color "#000000"
                    text_xalign 0.5
                    text_yalign 0.5

                    action SetVariable("oven_temperature", oven_temperature[:-1])

                textbutton "0":
                    xsize 120
                    ysize 120

                    background Solid("#c97f7f")
                    hover_background Solid("#DDDDDD")
                    text_color "#000000"
                    text_xalign 0.5
                    text_yalign 0.5
                    action If(len(oven_temperature) < 2, SetVariable("oven_temperature", oven_temperature + "0"))

                textbutton "Enter":
                    xsize 120
                    ysize 120

                    background Solid("#c97f7f")
                    hover_background Solid("#DDDDDD")
                    text_color "#000000"
                    text_xalign 0.5
                    text_yalign 0.5

                    action If(oven_temperature == "60", [SetVariable("oven_temperature_set", True), Hide("AdjustTemperature")], Function(renpy.notify, "Incorrect temperature"))

screen oven_heating_timer():

    add im.Scale("images/timer.gif", 340, 300):
        xpos 950
        ypos 70

    text "Incubating Vial #1":
        xpos 1200
        ypos 190
        size 30
        color "#FFFFFF"

    timer 5.0 action [Play("sound", "audio/Timer.mp3"), Function(finish_oven_process), Hide("oven_heating_timer")]


screen PipetteScene():
    zorder 900
    modal True

    key "mouseup_1" action Function(Drop_Lab_Tool)
    key "mouseup_2" action Function(Drop_Lab_Tool)
    key "mouseup_3" action Function(Drop_Lab_Tool)

    imagebutton:
        idle "images/Toolbox Items/Holding_Pipette.png"
        hover im.MatrixColor("images/Toolbox Items/Holding_Pipette.png", im.matrix.brightness(0.2))
        xalign 0.5
        yalign 0.5
        action If(store.selected_lab_tool and store.lab_tool.name == "PipetteTips",
        [Function(complete_lab_step, "Pipette"), Hide("PipetteScene"), Function(player_holding, True)],
        [SetVariable("game_message", "You selected the wrong tool for this step!"), 
        Show("lab_game_message_popup"), Function(Drop_Lab_Tool)])
    
    imagebutton:
        idle im.Scale("notebook_icon.png", 80, 80)
        hover im.Scale("notebook_icon_hover.png", 80, 80)
        xpos 1800
        ypos 0
        action [Show("Lab_Scene_Manual")]


transform vortex_mix:
    anchor (0.5, 0.5)

    block:
        linear 0.05 rotate -15 xoffset -3
        linear 0.05 rotate 15 xoffset 3
        repeat

screen GCMS():

    add im.Scale("computer_screen_interface.png", config.screen_width, config.screen_height)

    if store.show_graph:
        imagebutton:
            idle im.Scale("carpet_graph.webp", 1170, 620)
            xpos 375
            ypos 70
    else:
        # loading icon
        imagebutton:
            idle "loading.png"
            xpos 770
            ypos 200


label show_graph():

    show screen GCMS

    hide screen inventory

    $ Nina.show_mood(Mood.TALK, center)
    $ Nina.icon_image = "images/Sprites/side nina normal3.png"
    Nina.character "The GC-MS is now analyzing the sample."
    play sound "audio/GCMS_Processing.mp3"
    Nina.character "The computer will compare the results to known reference patterns to determine whether an ignitable liquid residue is present."
    
    $ store.show_graph = True
    Nina.character "The GC-MS is now done analyzing the sample."

    show screen gcms_results
    
    Nina.character "From the graph we can determine that the evidence collected from the crime scene is indeed from the same source as the reference sample."
    
    hide screen gcms_results
    hide screen inventory

    Nina.character "Now that we have completed the lab analysis, let's answer some questions about the fire investigation."
    call screen forensic_fill_blanks


screen tool_cursor():
    zorder 10000
    if store.selected_lab_tool and not store.playing_anim:

        timer 0.01 repeat True action Function(renpy.restart_interaction)

        $ mx, my = renpy.get_mouse_pos()

        if store.lab_tool is not None:
            if store.lab_tool.image_name != "":
                $ w, h = renpy.image_size(store.lab_tool.image_name)
                if w != None and h != None:
                    $ x = int(mx - w / 2)
                    $ y = int(my - h / 2)
                if x != None and y != None:
                    add store.lab_tool.image_name:
                        xpos x
                        ypos y
        
    if store.play_animation == "syringe_extract":
        add syringe_extract_anim:
            xpos 1350
            ypos 450
        timer 3.0 action [SetVariable("play_animation", ""), SetVariable("playing_anim", False), Function(player_holding, True), Show("lab_game_message_popup")]             
    elif store.play_animation == "syringe_pump":
        add syringe_pump_animation:
            xpos 750
            ypos 500
        timer 3.0 action [SetVariable("play_animation", ""), SetVariable("playing_anim", False), Show("lab_game_message_popup")]
    elif store.play_animation == "vortex_mixer":
        # Vial shaking on the mixer
        on "show" action Play("sound", "audio/mixer.mp3")
        add "images/Toolbox Items/vial_with_charcoal_and_DCM.png" at vortex_mix:
            xpos 605
            ypos 750
        timer 3.0 action [Stop("sound"), SetVariable("play_animation", ""), SetVariable("playing_anim", False), SetDict(store.picked_evidence.items, "VialTwo", "images/Toolbox Items/vial_with_charcoal.png"), Show("lab_game_message_popup")]

screen gcms_results():

    frame:
        xpos 500
        ypos 100
        padding (30, 30)

        vbox:
            spacing 20

            text "GC-MS Results":
                size 40
                xalign 0.5

            grid 2 5:
                spacing 15

                text "{b}Sample{/b}"
                text "{b}Result{/b}"

                if "Floor Sample" in store.collected_evidence_list:
                    text "Floor Sample"
                    text "Light to Medium Distillate"

                if "Carpet Sample" in store.collected_evidence_list:
                    text "Carpet Sample"
                    text "Light to Medium Distillate"

                if "Negative Control" in store.collected_evidence_list:
                    text "Negative Control"
                    text "N/A"

screen Lab_Scene_Manual():

    zorder 2000

    modal True

    imagebutton:
        idle im.Scale("Chemistry_Manual.jpg", 1500, 800)
        xalign 0.5
        yalign 0.5
        
    imagebutton:
        idle "images/UI/left_arrow.png"
        hover "images/UI/left_arrow_hover.png"
        xpos 250
        ypos 850
        action [Hide("Lab_Scene_Manual")]

screen forensic_fill_blanks():

    $ Nina.show_mood(Mood.THINK, left)

    modal True

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1200
        ysize 850
        padding (50, 50)

        vbox:
            spacing 30

            text "Forensic Analysis":
                size 45
                bold True
                xalign 0.5

            # Question 1
            text "1) The fire dynamics refined the area of origin to the [fire_dynamics_answer].":
                size 30

            hbox:
                spacing 20

                textbutton "living room":
                    action SetVariable("fire_dynamics_answer", "living room")

                textbutton "kitchen":
                    action SetVariable("fire_dynamics_answer", "kitchen")

                textbutton "hallway":
                    action SetVariable("fire_dynamics_answer", "hallway")


            # Question 2
            text "2) The fuel load responsible for the initial fire spread was [fuel_load_answer].":
                size 30

            hbox:
                spacing 20

                textbutton "ignitable liquid":
                    action SetVariable("fuel_load_answer", "ignitable liquid")

                textbutton "upholstered furniture":
                    action SetVariable("fuel_load_answer", "upholstered furniture")

                textbutton "electrical wiring":
                    action SetVariable("fuel_load_answer", "electrical wiring")


            # Question 3
            text "3) The ignition sequence of the fire was potentially the [ignition_sequence_answer].":
                size 30
                xmaximum 1100

            textbutton "application of an open flame to a fuel load in the area of origin":
                xpos 0
                ypos -20
                action SetVariable(
                    "ignition_sequence_answer",
                    "application of an open flame to a fuel load in the area of origin"
                )

            textbutton "overheating of an electrical appliance near the area of origin":
                xpos 0
                ypos -30
                action SetVariable(
                    "ignition_sequence_answer",
                    "overheating of an electrical appliance near the area of origin"
                )

            textbutton "careless disposal of smoking materials near the area of origin":
                xpos 0
                ypos -40
                action SetVariable(
                    "ignition_sequence_answer",
                    "careless disposal of smoking materials near the area of origin"
                )


            textbutton "Submit":
                xalign 0.5
                ypos -60
                action Function(check_forensic_answers)

label Lab_Errors():
    $ Nina.icon_image = "images/Sprites/side nina laugh.png"
    Nina.character "Great job! You have successfully completed the lab analysis"

    stop music fadeout 3.0
    
    $ Nina.icon_image = "images/Sprites/side nina happy2.png"
    Nina.character "Let's see how you did then!"
    $ Nina.hide_character()
    $ store.can_open_map = True
    $ player_game_mode.completed_lab = True
    show screen wait_for_map
    hide screen inventory
    call screen lab_player_mistake

screen lab_player_mistake():
    zorder 2000
    
    frame:
        xalign 0.5
        yalign 0.5

        vbox:
            spacing 15

            text "Lab Mistakes"

            text "Wrong Tools Used: [Crime_Scene_Player.wrong_tools_used]"
            text "Wrong Knowledge answers: [Crime_Scene_Player.wrong_answers]"
            text "Correct Tool but used at the wrong object:  [Crime_Scene_Player.tools_used_at_wrong_object]"

            text "Total Mistakes: [Crime_Scene_Player.wrong_tools_used + Crime_Scene_Player.wrong_answers + \
            Crime_Scene_Player.tools_used_at_wrong_object]"

            if not player_equip.wearing_lab_coat:
                text "Did not wear protective lab coat"
            
            if not player_equip.wearing_safety_goggles:
                text "Did not wear protective goggles"

            text "Press P to open Map to continue when you are done" 


screen lab_game_message_popup():

    zorder 2000

    frame:
        xalign 0.5
        yalign 0.5
        padding (30, 20)

        text game_message:
            size 40

    timer 2.0 action Hide("lab_game_message_popup")

