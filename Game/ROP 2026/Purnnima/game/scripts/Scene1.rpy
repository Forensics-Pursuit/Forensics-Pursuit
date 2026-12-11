default current_textbox = "no_who_dialogue_box.png"
default can_open_map = False
default game_message = "null"
default scene = ""
default collected_evidence_list = []

init 0 python:

    if "mousedown_4" in config.keymap["rollback"]:
        config.keymap["rollback"].remove("mousedown_4")

    character_data = {}

    Nina = PlayerCharacter("Nina", "#47443d", "nina_dialogue", {
        Mood.NORMAL: "nina normal",
        Mood.TALK: "nina talk",
        Mood.THINK: "nina thinknote",
        Mood.WRITE: "nina write"
    })

    character_data[Nina.name] = Nina

    Steve = PlayerCharacter("Steve", "#47443d", "images/UI/steve_dialogue.png", {
        Mood.NORMAL: "steve normal",
        Mood.TALK: "steve normal2",
        Mood.THINK: "steve paper",
        Mood.WRITE: "steve write"
    })

    character_data[Steve.name] = Steve

    Lex = PlayerCharacter("Lex Machina", "#47443d", "images/UI/lex_dialogue.png", {
        Mood.NORMAL: "lex normal1",
        Mood.TALK: "lex talk",
        Mood.THINK: "lex thinknote",
        Mood.WRITE: "lex write"
    })

    character_data[Lex.name] = Lex


    Navya = PlayerCharacter("Judge", "#47443d", "images/UI/judge_dialogue.png", {
        Mood.NORMAL: "navya judgement",
        Mood.TALK: "navya talk",
        Mood.THINK: "Lex thinknote",
        Mood.WRITE: "Lex write"
    })


    character_data[Navya.name] = Navya

    import json

    player_equip = Equipment()

    player_game_mode = GameMode()


# The game starts here.
label start:

    scene expression Movie(play="images/fire_background.webm", loop=True, size=(config.screen_width, config.screen_height))

    play music "audio/scene1_music.mp3" fadein 1.0 fadeout 1.0 loop 

    "Before we begin choose a mode you would like to play"
    # "Easy Mode allows you to play any scene you would like"
    # "Hard Mode allows you to play linearly"
    call ChooseGameMode from _call_ChooseGameMode

    jump Scene1 # crime_scene # lab

label ChooseGameMode:

    "Before we begin choose a mode you would like to play"

    menu:
        "Pick a game Mode"

        "Easy Mode":
            $ player_game_mode.game_mode = Mode.EASY
            play sound "audio/click.mp3" noloop
            return
        
        "Hard Mode":
            $ player_game_mode.game_mode = Mode.HARD
            play sound "audio/click.mp3" noloop
            return    

label Scene1:
    $ Nina.show_mood(Mood.TALK)
    $ Nina.icon_image = "images/Sprites/side nina happy1.png"
    Nina.character "Hi, my name is Nina. I’ll be your supervisor for this investigation. You must be the fire investigator I’ve been waiting for."
    Nina.character "Before we enter the scene, I’ll give you a case debrief. You may take notes at any time, and I’ll guide you through the investigation."

    Nina.character "My badge number is 1299. The occurrence number for this case is 2026-150526."
    
    $ Nina.icon_image = "images/Sprites/side nina normal1.png"
    Nina.character "On June 15, 2026, at 13:17 hours, the fire department received a 911 call reporting a fire at an abandoned residence located at 796 Richmond Street, Toronto, Ontario."
    Nina.character "The call was made by a neighbour, who reported seeing smoke and flames coming from the property next door."
    stop music fadeout 3.0
    Nina.character "Although the residence had been abandoned for some time, it was known that people experiencing homelessness sometimes entered the building for shelter."
    $ Nina.hide_character()

    # player can open map now
    $ store.can_open_map = True
    show screen wait_for_map

    "Now Press P to open the map to choose your destination."


screen wait_for_map():

    modal True

    # block controls
    key "K_SPACE" action NullAction()
    key "K_RETURN" action NullAction()

    key "K_p" action If(
    store.can_open_map,
    [
        Hide("wait_for_map"),
        Hide("player_mistake"),
        Hide("lab_player_mistake"),
        Show("world_map")
    ],
    NullAction()
)