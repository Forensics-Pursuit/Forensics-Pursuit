# Quit button for the crime scene: lets the player end evidence collection
# early and go straight to the results (rubric and Mistakes clipboard), then
# back to the main menu. Shown alongside the "Move to Lab" button in each
# crime scene view, and hidden when the player moves on to the lab.

screen quit_button():
    zorder 150

    textbutton "Quit":
        xalign 1.0
        yalign 1.0
        xoffset -10
        yoffset -6
        padding (4, 2, 4, 2)
        background None
        hover_background None
        text_size 22
        text_bold True
        text_color "#d32f2f"
        text_hover_color "#ff6659"
        action Confirm(
            "Are you sure you want to leave and conclude the crime scene investigation?",
            Jump("end_game_early"),
        )


label end_game_early:
    python:
        # Everything from the crime scene that could sit on top of the results.
        for screen_name in (
            "quit_button", "leave_lab_button_screen", "study_observe_label",
            "lamp_observe_label", "fingerprint_zoom_label", "blood_pool_observe_label",
            "door_observe_label", "open_inv", "inventory", "inventory_info",
            "deferred_lab_transition", "evidence_collected_notice", "camera_preview_ui",
            "photo_score_display", "photo_album", "photo_viewer", "camera_setup_screen",
            "blood_test_screen", "camera_hint_overlay", "backing_card_form_screen",
            "scalebar_label_screen", "pack_evidence_screen", "notify",
        ):
            renpy.hide_screen(screen_name)
        add_collection_end_mistakes()

    scene black
    with Dissolve(1.0)
    window hide
    call show_results
    $ MainMenu(confirm=False)()
