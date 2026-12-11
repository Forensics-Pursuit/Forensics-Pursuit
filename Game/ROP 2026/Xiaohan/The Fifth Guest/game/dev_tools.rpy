# Developer tools. Hidden from players: the hotkeys do nothing until dev mode is on.
#
#   Ctrl+Shift+D   toggle developer mode
#   Ctrl+Shift+J   jump to a scene          (dev mode only)
#   Ctrl+Shift+H   toggle the state HUD     (dev mode only)
#
# Dev mode also adds skip/fill buttons in the lab and auto-scores photos (see README).

default dev_mode = False
default dev_hud = False

init python:

    def apply_dev_skip_settings():
        """Skipping (including unseen text) is only available in dev mode."""
        _preferences.skip_unseen = store.dev_mode
        config.allow_skipping = True
        config.fast_skipping = store.dev_mode

        # options.rpy empties config.keymap["skip"]; restore hold-to-skip in dev.
        config.keymap["skip"] = ["K_LCTRL", "K_RCTRL"] if store.dev_mode else []

        # The keymap changed at runtime, so clear the cached bindings.
        renpy.display.behavior.clear_keymap_cache()

    def toggle_dev_mode():
        store.dev_mode = not store.dev_mode
        if not store.dev_mode:
            store.dev_hud = False
            renpy.hide_screen("dev_jump_menu")
            renpy.hide_screen("dev_state_hud")
        apply_dev_skip_settings()
        renpy.notify("Developer mode " + ("ON" if store.dev_mode else "OFF"))
        renpy.restart_interaction()

    def toggle_dev_hud():
        # Shown directly; overlay screens are suppressed in some contexts.
        if not store.dev_mode:
            return
        store.dev_hud = not store.dev_hud
        if store.dev_hud:
            renpy.show_screen("dev_state_hud")
        else:
            renpy.hide_screen("dev_state_hud")
        renpy.restart_interaction()

    def open_dev_jump_menu():
        if not store.dev_mode:
            return
        renpy.show_screen("dev_jump_menu")
        renpy.restart_interaction()

    # ---- Jump targets ----
    # Each target sets up its route first so the scene has the state it expects.

    def dev_setup_collection():
        initialize_collection_route()

    def dev_setup_lab():
        initialize_standalone_lab_route()
        reset_lab_gameplay_state()

    def dev_setup_courtroom():
        initialize_courtroom_route()
        enter_courtroom_ui()

    def dev_setup_collection_done():
        """Crime scene with everything collected and sealed."""
        initialize_collection_route()
        store.player_name = store.player_name if getattr(store, "player_name", "") else "Developer"
        for name in (
            "Photo of Lamp (Far)", "Photo of Blood Splatter", "Photo of Lamp",
            "Photo of Blood Pool", "Fingerprint Photo",
            "Tube with Swab (Lamp)", "Tube with Swab (Floor)", "Fingerprint",
        ):
            item = store.evids[name]
            if "Photo" not in name:
                item.description += "\n(Packed & Sealed)"
                item.image_name = "inventory-evidence_bag"
            store.evidence.add_to_inventory(item)
        set_blood_test_positive("lamp", True)
        set_blood_test_positive("pool", True)
        store.fingerprint_method = "hungarian_red_water"
        store.fingerprint_powder = "hungarian_red"
        store.fingerprint_collected = True
        store.fingerprint_photo_taken = True
        store.asked_lab_transition = True
        renpy.hide_screen("evidence_collected_notice")

    def dev_setup_lab_stage(stage):
        """Lab with earlier DNA tasks done: 1 extraction, 2 quantification, 3 amplification."""
        dev_setup_lab()
        skip_dna_extraction()
        if stage >= 2:
            store.tasks["DNA quantification"] = True
        if stage >= 3:
            store.tasks["DNA amplification"] = True

    # Named functions (not lambdas) so the game can still be saved.
    def dev_setup_lab_extracted():
        dev_setup_lab_stage(1)

    def dev_setup_lab_quantified():
        dev_setup_lab_stage(2)

    def dev_setup_lab_amplified():
        dev_setup_lab_stage(3)

    def dev_finish_qpcr_plate():
        store.qpcr_wells = dict(QPCR_CORRECT)
        store.qpcr_show_errors = False
        store.qpcr_plate_sealed = True
        store.qpcr_bubbles_remaining = 0
        store.qpcr_plate_phase = "done"
        store.qpcr_plate_ready = True
        renpy.restart_interaction()

    def dev_finish_pcr_plate():
        store.pcr_wells = dict(PCR_CORRECT)
        store.pcr_show_errors = False
        store.pcr_plate_sealed = True
        store.pcr_bubbles_remaining = 0
        store.pcr_plate_phase = "done"
        store.pcr_plate_ready = True
        renpy.restart_interaction()

    # (label, caption, setup callable)
    DEV_JUMP_TARGETS = [
        ("study_bg",                     "Crime scene - the study",       dev_setup_collection),
        ("lab_scene",                    "Crime scene - all done, review mistakes", dev_setup_collection_done),
        ("lab_hallway_intro",            "Lab - intro",                   dev_setup_lab),
        ("bio_station",                  "Lab - biology station",         dev_setup_lab),
        ("bio_station",                  "Lab - extraction done (qPCR next)", dev_setup_lab_extracted),
        ("bio_station",                  "Lab - quantified (PCR next)",   dev_setup_lab_quantified),
        ("bio_station_2",                "Lab - amplified (CE next)",     dev_setup_lab_amplified),
        ("impression_station",           "Lab - AFIS / fingerprints",     dev_setup_lab),
        ("cem_finish",                   "Lab - allele table",            dev_setup_lab),
        ("courtroom_start",              "Courtroom - from the top",      dev_setup_courtroom),
        ("court_generate_first_question","Courtroom - examination",       dev_setup_courtroom),
        ("court_evaluation_sec",         "Courtroom - evaluation",        dev_setup_courtroom),
    ]

    def dev_jump_to(label_name, setup):
        renpy.hide_screen("dev_jump_menu")
        if setup is not None:
            setup()
        renpy.jump(label_name)

    config.keymap["dev_mode_toggle"] = ["ctrl_shift_K_d"]
    config.keymap["dev_jump_menu"] = ["ctrl_shift_K_j"]
    config.keymap["dev_hud_toggle"] = ["ctrl_shift_K_h"]

    # Bound via config.underlay so the keys also work on call-screen stations.
    config.underlay.append(renpy.Keymap(
        dev_mode_toggle=toggle_dev_mode,
        dev_jump_menu=open_dev_jump_menu,
        dev_hud_toggle=toggle_dev_hud,
    ))


screen dev_state_hud():
    zorder 400

    if dev_mode and dev_hud:
        # Computed here because text interpolation can't call len().
        $ _ev_count = len(evidence._inventory)
        $ _tb_count = len(toolbox._inventory)

        frame:
            xpos 10
            ypos 30
            background "#0b1620ee"
            padding (14, 10)

            vbox:
                spacing 3

                text "DEV":
                    size 15
                    bold True
                    color "#ffd479"

                text "route [game_route]  loc [location]":
                    size 14
                    color "#c5d0d8"
                text "track [analysis_track]  ev [_ev_count]  tools [_tb_count]":
                    size 14
                    color "#c5d0d8"
                text "score [evidence_score]  mistakes [evidence_wrong_moves]":
                    size 14
                    color "#c5d0d8"

                for _t, _done in tasks.items():
                    text "[_t]: [_done]":
                        size 13
                        color ("#7ddc9a" if _done else "#8fa6b4")


screen dev_jump_menu():
    zorder 450
    modal True

    add Solid("#000000cc")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 740
        background "#0b1620f2"
        padding (30, 24)

        vbox:
            spacing 10

            text "Jump to scene":
                size 26
                bold True
                color "#ffd479"

            for _lbl, _caption, _setup in DEV_JUMP_TARGETS:
                textbutton "[_caption]":
                    text_size 20
                    text_color "#dceaf2"
                    text_hover_color "#ffffff"
                    background "#17354a"
                    hover_background "#245273"
                    padding (16, 8)
                    xfill True
                    action Function(dev_jump_to, _lbl, _setup)

            textbutton "Close":
                text_size 20
                text_color "#8fa6b4"
                padding (16, 8)
                xalign 1.0
                action Hide("dev_jump_menu")

    key "K_ESCAPE" action Hide("dev_jump_menu")
