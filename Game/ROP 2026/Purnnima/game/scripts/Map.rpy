screen world_map():

    modal True

    add "map.png"

    vbox:
        xpos 1050
        ypos 500

        imagebutton:
            idle im.Scale("images/map_icon.png", 350, 350)
            hover im.Scale(im.MatrixColor("images/map_icon.png", im.matrix.brightness(0.2)), 350, 350)
            focus_mask True
            action If(player_game_mode.game_mode == Mode.EASY or (player_game_mode.game_mode == Mode.HARD and not player_game_mode.completed_evidence_collection),
            [Hide("world_map"), Hide("GCMS"), Hide("game_over"), Hide("evaluation_screen"), Hide("ending_0"),  SetVariable("scene", "CrimeScene"), Jump("crime_scene")],
            If(player_game_mode.completed_evidence_collection, [SetVariable("game_message", "You already completed the evidence collection scene"), Show("game_message_popup")]))
        
        text "{b}Crime Scene{/b}":
            size 25
            color "#0e0b0b"
            xpos 90
            ypos -200
    
    vbox:
        xpos 450
        ypos 250
    
        imagebutton:
            idle im.Scale("images/map_icon.png", 350, 350)
            hover im.Scale(im.MatrixColor("images/map_icon.png", im.matrix.brightness(0.2)), 350, 350)
            focus_mask True
            action If(player_game_mode.game_mode == Mode.EASY or (player_game_mode.game_mode == Mode.HARD and player_game_mode.completed_evidence_collection and not player_game_mode.completed_lab),
            [Hide("world_map"), Hide("put_items_back_scene"), Hide("GCMS"), Hide("game_over"), Hide("evaluation_screen"), Hide("ending_0"), SetVariable("scene", "Lab"), Jump("lab")], If(not player_game_mode.completed_evidence_collection,
            [SetVariable("game_message", "You have not completed the evidence collection"), Show("game_message_popup")],
            If(player_game_mode.completed_lab, [SetVariable("game_message", "You already completed the Lab"), Show("game_message_popup")], NullAction())))
        
        text "{b}Lab{/b}":
            size 25
            color "#0e0b0b"
            xpos 150
            ypos -200

    vbox:
        xpos 920
        ypos 5

        imagebutton:
            idle im.Scale("images/map_icon.png", 350, 350)
            hover im.Scale(im.MatrixColor("images/map_icon.png", im.matrix.brightness(0.2)), 350, 350)
            focus_mask True
            action If(player_game_mode.game_mode == Mode.EASY or (player_game_mode.game_mode == Mode.HARD and player_game_mode.completed_evidence_collection and player_game_mode.completed_lab and not player_game_mode.completed_court_scene),
            [Hide("world_map"), Hide("put_items_back_scene"), Hide("GCMS"), Hide("game_over"), Hide("evaluation_screen"), Hide("ending_0"), SetVariable("scene", "CourtScene"), Jump("courtroom_start")], If(not player_game_mode.completed_lab,
            [SetVariable("game_message", "You have not completed the lab section"), Show("game_message_popup")],
            If(player_game_mode.completed_court_scene, [SetVariable("game_message", "You already completed the court scene"), Show("game_message_popup")], NullAction())))
        
        text "{b}Court Scene{/b}":
            size 25
            color "#0e0b0b"
            xpos 90
            ypos -200

    key "K_p" action Hide("world_map")