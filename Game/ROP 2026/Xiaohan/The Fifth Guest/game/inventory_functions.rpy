default active_tool = None
default evidence_inventory = []

default fingerprint_powder = None
default fingerprint_powder_correct = False
default fingerprint_method = None
default fingerprint_dye_applied = False
default fingerprint_water_applied = False
default fingerprint_scalebar_placed = False
default fingerprint_scalebar_label = ""
default fingerprint_circled = False
default fingerprint_camera_equip_lens = False
default fingerprint_camera_equip_flashlight = False
default fingerprint_camera_equip_tripod = False
default fingerprint_photo_taken = False
default fingerprint_tape_applied = False
default fingerprint_roller_used = False
default fingerprint_transferred = False
default fingerprint_collected = False
default evidence_wrong_moves = 0
default evidence_score = 100
default asked_lab_transition = False
default lab_transition_pending = False
default show_leave_button = False
default backing_card_case = ""
default backing_card_date = ""
default backing_card_officer = ""
default backing_card_location = ""
default held_evidence = None
default is_packing_evidence = False
default bag_sealed = False
default evidence_bags_left = 5
default game_route = ""
default lab_blood_samples = []
default lab_fingerprint_loaded = False

# Presumptive blood test, per location. *_mask and *_order are unused (old saves).
default blood_test_lamp_mask = 0
default blood_test_lamp_order = ""
default blood_test_lamp_positive = False
default blood_test_lamp_mistakes = 0
default blood_test_floor_mask = 0
default blood_test_floor_order = ""
default blood_test_floor_positive = False
default blood_test_floor_mistakes = 0
default blood_test_pool_mask = 0
default blood_test_pool_order = ""
default blood_test_pool_positive = False
default blood_test_pool_mistakes = 0
default active_blood_test_location = ""

# Test bench: the current attempt on a test swab.
default blood_bench_sampled = False
default blood_bench_drops = []
default blood_bench_outcome = ""
default blood_bench_note = ""
# Reagents checked on a known sample; one correct test already carried out.
default blood_reagents_verified = False
default blood_bench_procedure_learned = False
default camera_hint_level = 0
default pending_photo_location = ""
default pending_photo_accepted = False

init -5 python:
    def reset_collection_state():
        """Reset mutable crime-scene state shared by both entry routes."""
        store.active_tool = None
        store.default_mouse = "default"
        store.selected_inventory = store.toolbox
        store.inventory_open = False
        store.evidence_inventory = []
        store.held_evidence = None
        store.is_packing_evidence = False
        store.bag_sealed = False
        store.evidence_bags_left = 5
        store.evidence_wrong_moves = 0
        store.evidence_score = 100
        store.mistake_inventory = Inventory()
        store.collection_end_checked = False
        store.asked_lab_transition = False
        store.lab_transition_pending = False
        store.show_leave_button = False
        store.first_study_visit = True
        store.scalebar_placed = False

        store.fingerprint_powder = None
        store.fingerprint_powder_correct = False
        store.fingerprint_method = None
        store.fingerprint_dye_applied = False
        store.fingerprint_water_applied = False
        store.fingerprint_scalebar_placed = False
        store.fingerprint_scalebar_label = ""
        store.fingerprint_circled = False
        store.fingerprint_camera_equip_lens = False
        store.fingerprint_camera_equip_flashlight = False
        store.fingerprint_camera_equip_tripod = False
        store.fingerprint_photo_taken = False
        store.fingerprint_tape_applied = False
        store.fingerprint_roller_used = False
        store.fingerprint_transferred = False
        store.fingerprint_collected = False

        store.blood_test_lamp_mask = 0
        store.blood_test_lamp_order = ""
        store.blood_test_lamp_positive = False
        store.blood_test_lamp_mistakes = 0
        store.blood_test_floor_mask = 0
        store.blood_test_floor_order = ""
        store.blood_test_floor_positive = False
        store.blood_test_floor_mistakes = 0
        store.blood_test_pool_mask = 0
        store.blood_test_pool_order = ""
        store.blood_test_pool_positive = False
        store.blood_test_pool_mistakes = 0
        store.active_blood_test_location = ""
        store.blood_bench_sampled = False
        store.blood_bench_drops = []
        store.blood_bench_outcome = ""
        store.blood_bench_note = ""
        store.blood_reagents_verified = False
        store.blood_bench_procedure_learned = False
        store.camera_hint_level = 0
        store.pending_photo_location = ""
        store.pending_photo_accepted = False

        store.lab_blood_samples = []
        store.lab_fingerprint_loaded = False
        store.lab_gameplay_initialized = False

        # Inventories are created at init, so clear them for each new route.
        store.toolbox.reset_inventory()
        store.evidence.reset_inventory()
        store.evids = load_items("jsons/evidence.json")
        store.tools = load_items("jsons/toolbox.json")

        # Fresh camera state for every route.
        initialize_camera_system()

    def initialize_collection_route():
        reset_collection_state()
        store.game_route = "collection"
        for tool in store.tools.values():
            store.toolbox.add_to_inventory(tool)

    def initialize_standalone_lab_route():
        reset_collection_state()
        store.game_route = "lab_only"
        store.asked_lab_transition = True
        store.lab_blood_samples = [
            "Tube with Swab (Lamp)",
            "Tube with Swab (Floor)",
        ]
        store.lab_fingerprint_loaded = True

        # Suppress collection prompts while preparing the lab-only evidence.
        store.is_packing_evidence = True
        for item_name in store.lab_blood_samples:
            item = store.evids.get(item_name)
            if item is not None:
                store.evidence.add_to_inventory(item)
        store.is_packing_evidence = False
        store.held_evidence = None
        prepare_lab_toolbox()

    def reset_courtroom_state():
        """Clear one trial's worth of state so a replay starts from a blank transcript."""
        store.context_history = []
        store.unintelligible_count = 0
        store.mentioned_truths = set()
        store.voir_dire_question_count = 0
        store.voir_dire_mentioned = set()
        store.voir_dire_retries = 0
        store.qualification_score = 0
        store.first_question_generated = False
        store.answered_first_question = False
        store.reminder_pressed = False
        store.switch_cases = False
        store.tutorial_skipped = False
        store.ai_question = ""
        store.user_answer = ""
        store.responses = []
        store.eval_comments = ""
        store.score = 0
        store.evidences.reset_inventory()

        # Reuse the crime-scene name so the courtroom doesn't ask again.
        collected_name = getattr(store, "player_name", "") or ""
        if collected_name and collected_name != "Player":
            store.player_fname = collected_name
        else:
            store.player_fname = ""
        store.player_lname = ""
        store.player_prefix = ""

    def initialize_courtroom_route():
        reset_collection_state()
        store.game_route = "courtroom_only"
        reset_courtroom_state()

    def enter_courtroom_ui():
        """Point the shared say/input/inventory screens at their courtroom look."""
        store.courtroom_ui_active = True
        store.dialogue_boxes_visible = True
        store.selected_inventory = store.evidences

    def exit_courtroom_ui():
        store.courtroom_ui_active = False
        store.dialogue_boxes_visible = True
        store.selected_inventory = store.toolbox

    LAB_REQUIRED_PHYSICAL_EVIDENCE = (
        # "Gel-Lifted Shoeprint",  # Temporarily disabled with shoeprint scene.
        "Tube with Swab (Lamp)",
        "Tube with Swab (Floor)",  # floor blood pool (lamp + pool = two blood swabs)
        "Fingerprint",
    )

    LAB_EVIDENCE_SHORT_NAMES = {
        "Gel-Lifted Shoeprint": "gel-lifted shoeprint",
        "Tube with Swab (Lamp)": "lamp blood swab",
        "Tube with Swab (Floor)": "floor blood pool swab",
        "Tube with Swab (Pool)": "floor blood pool swab",
        "Fingerprint": "lifted fingerprint",
    }

    def lab_transfer_issue_text(item_names):
        """Create a readable evidence list for Nina's warning dialogue."""
        labels = [
            LAB_EVIDENCE_SHORT_NAMES.get(name, name)
            for name in item_names
        ]
        if not labels:
            return ""
        if len(labels) == 1:
            return labels[0]
        if len(labels) == 2:
            return "{} and {}".format(labels[0], labels[1])
        return "{}, and {}".format(", ".join(labels[:-1]), labels[-1])

    def collection_lab_transfer_issues():
        """Find missing, loose, and unsealed physical evidence before the lab."""
        items = [
            item for item in store.evidence._inventory
            if item is not None
        ]
        collected_names = set(item.name for item in items)

        missing = []
        for name in LAB_REQUIRED_PHYSICAL_EVIDENCE:
            if name in collected_names:
                continue
            # Floor blood pool may still be labeled Pool from older saves.
            if name == "Tube with Swab (Floor)" and "Tube with Swab (Pool)" in collected_names:
                continue
            missing.append(name)
        unbagged = []
        unsealed = []

        for item in items:
            # Photographs transfer electronically and do not need evidence bags.
            if "Photo" in item.name:
                continue

            description = item.description or ""
            if "(Packed & Sealed)" in description:
                continue
            if "(Packed but UNSEALED)" in description:
                unsealed.append(item.name)
            else:
                unbagged.append(item.name)

        return {
            "missing": missing,
            "unbagged": unbagged,
            "unsealed": unsealed,
            "missing_text": lab_transfer_issue_text(missing),
            "unbagged_text": lab_transfer_issue_text(unbagged),
            "unsealed_text": lab_transfer_issue_text(unsealed),
            "has_issues": bool(missing or unbagged or unsealed),
        }

    def prepare_lab_toolbox():
        """Stock the lab-only toolbox (Column + Collection Tube)."""
        store.toolbox.reset_inventory()
        lab_tools = load_items("jsons/lab_toolbox.json")
        for item in lab_tools.values():
            store.toolbox.add_to_inventory(item)
        store.selected_inventory = store.toolbox
        remove_lab_buffer_from_evidence()

    def remove_lab_buffer_from_evidence():
        """Buffer ATL / ProK live on the prep table, not in inventory."""
        buffer_name = "Buffer ATL + ProK"
        for item in list(store.evidence._inventory):
            if item is not None and item.name == buffer_name:
                store.evidence.delete_from_inventory(item)

    def ensure_lab_buffer_in_evidence():
        """Deprecated: reagents are on the prep table."""
        remove_lab_buffer_from_evidence()

    def use_buffer_atl_prok():
        """Legacy action: point players at the table bottles."""
        renpy.hide_screen("inventory_info")
        renpy.hide_screen("inventory")
        if not renpy.get_screen("swab_screen"):
            renpy.notify("Open Prep and click Buffer ATL and Proteinase K on the table.")
            renpy.show_screen("open_inv")
            return
        custom_notify("Click Buffer ATL and Proteinase K on the table (not PBS).", True)
        renpy.show_screen("open_inv")
        renpy.restart_interaction()

    def prepare_collected_evidence_for_lab():
        """Translate collected crime-scene evidence into lab input state."""
        fresh_evidence = load_items("jsons/evidence.json")
        transferred_items = []

        for item in store.evidence._inventory:
            if item is None:
                continue

            is_photo = "Photo" in item.name
            is_bagged = "(Packed & Sealed)" in (item.description or "")

            # Loose or unsealed evidence stays behind; photos always transfer.
            if not is_photo and not is_bagged:
                continue

            # In the lab, show the evidence itself rather than the generic bag.
            original_item = fresh_evidence.get(item.name)
            if original_item is not None:
                item.image_name = original_item.image_name

            item.description = item.description.replace(
                "\n(Packed & Sealed)", ""
            ).replace(
                "\n(Packed but UNSEALED)", ""
            )
            transferred_items.append(item)

        store.evidence.set_inventory(transferred_items)

        sample_names = (
            "Tube with Swab (Lamp)",
            "Tube with Swab (Floor)",
        )
        # Normalize legacy Pool tubes into Floor (floor blood pool).
        for item in list(store.evidence._inventory):
            if item is not None and item.name == "Tube with Swab (Pool)":
                item.name = "Tube with Swab (Floor)"
                floor_item = fresh_evidence.get("Tube with Swab (Floor)")
                if floor_item is not None:
                    item.image_name = floor_item.image_name
                    item.description = floor_item.description
            elif item is not None and item.name == "Swab with Blood (Pool)":
                item.name = "Swab with Blood (Floor)"
                floor_swab = fresh_evidence.get("Swab with Blood (Floor)")
                if floor_swab is not None:
                    item.image_name = floor_swab.image_name
                    item.description = floor_swab.description

        collected_names = [
            item.name for item in store.evidence._inventory if item is not None
        ]
        fingerprint_names = (
            "Fingerprint",
            "Fingerprint Photo",
            "Fingerprint Alone Photo",
            "Fingerprint Circled Photo",
        )

        store.game_route = "collection"
        store.lab_blood_samples = [
            name for name in sample_names if name in collected_names
        ]
        store.lab_fingerprint_loaded = any(
            name in collected_names for name in fingerprint_names
        )
        store.asked_lab_transition = True
        store.held_evidence = None

        # Crime-scene tools do not carry over; stock lab consumables instead.
        prepare_lab_toolbox()

    def collect_evidence(item_id):
        if item_id not in store.evidence_inventory:
            store.evidence_inventory.append(item_id)
            renpy.notify("Collected: {}".format(item_id))
        else:
            renpy.notify("You already collected this.")

    def add_evidence(item_id):
        if item_id not in store.evidence_inventory:
            store.evidence_inventory.append(item_id)
            renpy.notify("Added to evidence: {}".format(item_id))

    def handle_shoeprint_click():
        if store.active_tool != "camera":
            renpy.notify("You need to select the camera first.")
            return
        renpy.show_screen("shoeprint_photo_screen")

    def use_camera():
        if store.active_tool == "camera":
            reset_tool()
            renpy.notify("Camera unequipped.")
        else:
            store.active_tool = "camera"
            store.default_mouse = "camera"
            renpy.notify("Camera equipped. Mouse cursor changed.")
            renpy.hide_screen("inventory")
            renpy.show_screen("open_inv")

    def reset_tool():
        store.active_tool = None
        store.default_mouse = "default"

    def use_swab_pack():
        if store.active_tool == "swab_pack":
            reset_tool()
            renpy.notify("Swab Pack unequipped.")
        else:
            store.active_tool = "swab_pack"
            store.default_mouse = "swab_pack"
            renpy.notify("Swab Pack equipped. Mouse cursor changed.")
            renpy.hide_screen("inventory")
            renpy.show_screen("open_inv")

    def use_tube():
        swab_lamp = store.evids.get("Swab with Blood (Lamp)")
        tube_lamp = store.evids.get("Tube with Swab (Lamp)")
        swab_floor = store.evids.get("Swab with Blood (Floor)")
        tube_floor = store.evids.get("Tube with Swab (Floor)")
        swab_pool = store.evids.get("Swab with Blood (Pool)")
        tube_pool = store.evids.get("Tube with Swab (Pool)")
        
        processed = False
        
        # Check if the swab is currently held (since we intercept it on collection)
        if getattr(store, "held_evidence", None) is not None:
            held = store.held_evidence
            if held == swab_lamp:
                store.evidence.delete_from_inventory(swab_lamp)
                store.is_packing_evidence = True
                store.evidence.add_to_inventory(tube_lamp)
                store.is_packing_evidence = False
                store.held_evidence = tube_lamp
                processed = True
                renpy.notify("Placed Lamp blood swab into the tube. You are now holding: {}".format(tube_lamp.name))
            elif held == swab_floor:
                store.evidence.delete_from_inventory(swab_floor)
                store.is_packing_evidence = True
                store.evidence.add_to_inventory(tube_floor)
                store.is_packing_evidence = False
                store.held_evidence = tube_floor
                processed = True
                renpy.notify("Placed floor blood pool swab into the tube. You are now holding: {}".format(tube_floor.name))
            elif held == swab_pool:
                store.evidence.delete_from_inventory(swab_pool)
                store.is_packing_evidence = True
                store.evidence.add_to_inventory(tube_floor)
                store.is_packing_evidence = False
                store.held_evidence = tube_floor
                processed = True
                renpy.notify("Placed floor blood pool swab into the tube. You are now holding: {}".format(tube_floor.name))
        
        # Fallback to checking the inventory (just in case)
        if not processed:
            if swab_lamp in store.evidence._inventory:
                store.evidence.delete_from_inventory(swab_lamp)
                if tube_lamp:
                    store.evidence.add_to_inventory(tube_lamp)
                    processed = True
                    renpy.notify("Placed Lamp blood swab into the tube. Tube with Swab (Lamp) added to evidence!")
            
            elif swab_floor in store.evidence._inventory:
                store.evidence.delete_from_inventory(swab_floor)
                if tube_floor:
                    store.evidence.add_to_inventory(tube_floor)
                    processed = True
                    renpy.notify("Placed floor blood pool swab into the tube. Tube with Swab (Floor) added to evidence!")
            
            elif swab_pool in store.evidence._inventory:
                store.evidence.delete_from_inventory(swab_pool)
                if tube_floor:
                    store.evidence.add_to_inventory(tube_floor)
                    processed = True
                    renpy.notify("Placed floor blood pool swab into the tube. Tube with Swab (Floor) added to evidence!")
        
        if not processed:
            renpy.notify("You need to collect a blood sample on a swab first.")
        
        store.active_tool = None
        store.default_mouse = "default"
        renpy.restart_interaction()

    def use_scalebar():
        if store.active_tool == "scalebar":
            reset_tool()
            renpy.notify("Scalebar unequipped.")
        else:
            store.active_tool = "scalebar"
            store.default_mouse = "scalebar"
            renpy.notify("Scalebar equipped. Mouse cursor changed.")
            renpy.hide_screen("inventory")
            renpy.show_screen("open_inv")

    def click_shoeprint_direct_or_scalebar():
        gel_item_check = store.evids.get("Gel-Lifted Shoeprint")
        is_lifted = gel_item_check in store.evidence._inventory if gel_item_check else False
        
        if store.active_tool == "scalebar":
            if is_lifted:
                renpy.notify("The shoeprint has already been lifted.")
                store.active_tool = None
                store.default_mouse = "default"
                renpy.restart_interaction()
                return
            store.scalebar_placed = True
            renpy.notify("Scalebar placed next to shoeprint.")
            store.active_tool = None
            store.default_mouse = "default"
            renpy.restart_interaction()
        elif store.active_tool == "camera":
            if is_lifted:
                renpy.notify("The shoeprint has already been lifted. You cannot photograph it.")
                store.active_tool = None
                store.default_mouse = "default"
                renpy.restart_interaction()
                return
            if store.scalebar_placed:
                open_crime_scene_camera(
                    "shoeprint_scale",
                    already_msg="You already have a photo with the scalebar.",
                )
            else:
                open_crime_scene_camera(
                    "shoeprint",
                    already_msg="You already have a photo without the scalebar.",
                )
        elif store.active_tool == "gel_lifter":
            gel_item = store.evids.get("Gel-Lifted Shoeprint")
            if gel_item in store.evidence._inventory:
                renpy.notify("You have already lifted this shoeprint.")
            else:
                if gel_item:
                    photo_normal = store.evids.get("Photo of Shoeprint")
                    photo_scale = store.evids.get("Photo of Shoeprint with Scalebar")
                    if (photo_normal not in store.evidence._inventory) or (photo_scale not in store.evidence._inventory):
                        store.evidence_wrong_moves += 1
                        
                    store.evidence.add_to_inventory(gel_item)
                    renpy.notify("Gel-Lifted Shoeprint collected as evidence!")
                    store.active_tool = None
                    store.default_mouse = "default"
                    renpy.restart_interaction()
        elif store.active_tool is None:
            if store.scalebar_placed:
                store.scalebar_placed = False
                renpy.notify("Scalebar removed.")
                renpy.restart_interaction()

    def click_blood_splatter_direct():
        if store.active_tool == "camera":
            open_crime_scene_camera("blood_splatter")

    def click_lamp_far_direct():
        if store.active_tool == "camera":
            open_crime_scene_camera("lamp_far")

    def click_lamp_direct():
        if store.active_tool == "camera":
            open_crime_scene_camera("lamp_close")

    def click_lamp_blood_direct():
        handle_blood_hotspot("lamp")

    def click_floor_blood_direct():
        handle_blood_hotspot("floor")

    def use_tool_generic(tool_id, cursor_name):
        if store.active_tool == tool_id:
            reset_tool()
            renpy.notify("{} unequipped.".format(tool_id.replace("_", " ").title()))
        else:
            store.active_tool = tool_id
            store.default_mouse = cursor_name
            renpy.notify("{} equipped.".format(tool_id.replace("_", " ").title()))
            renpy.hide_screen("inventory")
            renpy.show_screen("open_inv")
        renpy.restart_interaction()

    def install_camera_attachment(flag_name, label, already_msg):
        """Install a fingerprint-camera accessory onto the camera body."""
        if getattr(store, flag_name, False):
            renpy.notify(already_msg)
            reset_tool()
            renpy.hide_screen("inventory")
            renpy.show_screen("open_inv")
            renpy.restart_interaction()
            return

        setattr(store, flag_name, True)
        renpy.notify("{} attached to the camera.".format(label))
        reset_tool()
        renpy.hide_screen("inventory")
        renpy.show_screen("open_inv")
        renpy.restart_interaction()

    def fingerprint_camera_attachments_ready():
        return (
            store.fingerprint_camera_equip_lens
            and store.fingerprint_camera_equip_flashlight
            and store.fingerprint_camera_equip_tripod
        )

    def missing_fingerprint_camera_attachment():
        if not store.fingerprint_camera_equip_lens:
            return "Macro Lens"
        if not store.fingerprint_camera_equip_flashlight:
            return "Camera Flashlight"
        if not store.fingerprint_camera_equip_tripod:
            return "Tripod"
        return None

    def use_black_granular_powder():
        use_tool_generic("black_granular_powder", "black_granular_powder")

    def use_gray_granular_powder():
        use_tool_generic("gray_granular_powder", "gray_granular_powder")

    def use_gray_magnetic_powder():
        use_tool_generic("gray_magnetic_powder", "gray_magnetic_powder")

    def use_hungarian_red():
        use_tool_generic("hungarian_red", "hungarian_red")

    def use_distilled_water():
        use_tool_generic("distilled_water", "distilled_water")

    def use_roller():
        use_tool_generic("roller", "roller")

    def use_gel_lifter():
        use_tool_generic("gel_lifter", "gel_lifter")

    def use_fingerprint_tape():
        use_tool_generic("fingerprint_tape", "fingerprint_tape")

    def use_macro_lens():
        install_camera_attachment(
            "fingerprint_camera_equip_lens",
            "Macro Lens",
            "The Macro Lens is already attached to the camera.",
        )

    def use_pencil_crayon():
        use_tool_generic("pencil_crayon", "pencil_crayon")

    def use_camera_flashlight():
        install_camera_attachment(
            "fingerprint_camera_equip_flashlight",
            "Camera Flashlight",
            "The Camera Flashlight is already attached to the camera.",
        )

    def use_tripod():
        install_camera_attachment(
            "fingerprint_camera_equip_tripod",
            "Tripod",
            "The Tripod is already attached to the camera.",
        )

    def use_backing_card():
        use_tool_generic("backing_card", "backing_card")

    def use_methanol():
        use_tool_generic("methanol", "methanol")

    def use_phenolphthalein():
        use_tool_generic("phenolphthalein", "phenolphthalein")

    def use_hydrogen_peroxide():
        use_tool_generic("hydrogen_peroxide", "hydrogen_peroxide")

    def use_column():
        """Lab spin-column / collection-tube column steps."""
        renpy.hide_screen("inventory")
        renpy.hide_screen("inventory_info")
        renpy.hide_screen("open_inv")
        renpy.jump("new_tube")

    def use_collection_tube():
        """Collection-tube steps in the extraction checklist."""
        renpy.hide_screen("inventory")
        renpy.hide_screen("inventory_info")
        renpy.hide_screen("open_inv")
        renpy.jump("new_tube")

    def use_lab_ethanol():
        """Ethanol additions during extraction (pour mini-game)."""
        renpy.hide_screen("inventory")
        renpy.hide_screen("inventory_info")
        renpy.hide_screen("open_inv")
        renpy.jump("ethanol_pour_start")

    def use_lab_tube():
        """Empty tube for negative-control prep, or column/tube transfer steps."""
        renpy.hide_screen("inventory")
        renpy.hide_screen("inventory_info")
        if renpy.get_screen("swab_screen"):
            prep_start_negative()
            renpy.show_screen("open_inv")
            return
        renpy.hide_screen("open_inv")
        renpy.jump("new_tube")

    def use_lab_trash():
        """Discard column at the end of extraction."""
        renpy.hide_screen("inventory")
        renpy.hide_screen("inventory_info")
        renpy.hide_screen("open_inv")
        renpy.jump("discard_sample")

    # ---- Kastle–Meyer presumptive blood test ----

    BLOOD_TEST_LOCATIONS = ("lamp", "floor", "pool")
    BLOOD_TEST_REAGENTS = ("methanol", "phenolphthalein", "hydrogen_peroxide")
    BLOOD_TEST_LABELS = {
        "lamp": "lamp blood stain",
        "floor": "floor blood pool",
        "pool": "floor blood pool",
    }
    BLOOD_TEST_SWAB_ITEMS = {
        "lamp": "Swab with Blood (Lamp)",
        "floor": "Swab with Blood (Floor)",
        # Pool and floor are the same evidence sample.
        "pool": "Swab with Blood (Floor)",
    }

    def blood_test_mask_attr(location):
        return "blood_test_{}_mask".format(location)

    def blood_test_order_attr(location):
        return "blood_test_{}_order".format(location)

    def blood_test_positive_attr(location):
        return "blood_test_{}_positive".format(location)

    def blood_test_mistakes_attr(location):
        return "blood_test_{}_mistakes".format(location)

    def get_blood_test_mask(location):
        return getattr(store, blood_test_mask_attr(location), 0)

    def get_blood_test_order(location):
        return getattr(store, blood_test_order_attr(location), "") or ""

    def get_blood_test_positive(location):
        return bool(getattr(store, blood_test_positive_attr(location), False))

    def set_blood_test_mask(location, mask):
        setattr(store, blood_test_mask_attr(location), mask)

    def set_blood_test_order(location, order):
        setattr(store, blood_test_order_attr(location), order)

    def set_blood_test_positive(location, value):
        setattr(store, blood_test_positive_attr(location), value)

    def get_blood_test_mistakes(location):
        return getattr(store, blood_test_mistakes_attr(location), 0)

    def add_blood_test_mistake(location):
        setattr(
            store,
            blood_test_mistakes_attr(location),
            get_blood_test_mistakes(location) + 1,
        )

    # ---- Test bench ----
    # Reagents go on a separate test swab; the order of the drops decides the result.

    BLOOD_BENCH_REAGENTS = (
        ("methanol", "Methanol", "toolbox-methanol"),
        ("phenolphthalein", "Phenolphthalein", "toolbox-phenolphthalein"),
        ("hydrogen_peroxide", "Hydrogen Peroxide", "toolbox-hydrogen_peroxide"),
    )
    BLOOD_BENCH_REAGENT_NAMES = dict((key, name) for key, name, image in BLOOD_BENCH_REAGENTS)

    # Seconds the player has to record the colour change.
    BLOOD_BENCH_READ_SECONDS = 12.0

    # Outcomes that end an attempt and need a fresh swab.
    BLOOD_BENCH_FAILED = ("invalid_order", "weak", "late")

    BLOOD_BENCH_DROP_NOTES = {
        "methanol": "Methanol added. The swab is damp; no colour change.",
        "phenolphthalein": "Phenolphthalein added. The swab stays colourless, as it should at this point.",
        "hydrogen_peroxide": "Hydrogen peroxide added. No colour change.",
    }

    BLOOD_BENCH_OUTCOME_TEXT = {
        "pink": (
            "The swab turned pink the moment the last drop went on. "
            "Record the result now: only an immediate colour change counts."
        ),
        "positive": (
            "Presumptive positive for blood. This is a screening result only; "
            "it does not confirm human blood. Close this panel and collect a "
            "clean swab of the stain for the lab."
        ),
        "invalid_order": (
            "Invalid test. Hydrogen peroxide went on before the phenolphthalein, "
            "so the colour could come from the reagents reacting with each other "
            "rather than from blood. The peroxide is always the last drop. "
            "Start again with a fresh test swab."
        ),
        "weak": (
            "Unreliable result: only a faint, slow colour. Alcohol goes on first "
            "to break open the red blood cells so the test can reach the "
            "haemoglobin. Start again with a fresh test swab."
        ),
        "late": (
            "Too slow. Phenolphthalein turns pink on its own in air after a "
            "while, so a colour that is not recorded straight away cannot be "
            "trusted. Start again with a fresh test swab."
        ),
    }

    BLOOD_BENCH_NO_CONTROL_NOTE = (
        "Note: the reagents were not checked on a known sample first. "
        "A result without a control is easy to challenge in court."
    )

    def blood_bench_reset():
        """Fresh test swab: nothing sampled, nothing added."""
        store.blood_bench_sampled = False
        store.blood_bench_drops = []
        store.blood_bench_outcome = ""
        store.blood_bench_note = ""

    def blood_bench_current_outcome(location):
        if get_blood_test_positive(location):
            return "positive"
        return store.blood_bench_outcome

    def blood_bench_message(location):
        """Text for the observation box."""
        outcome = blood_bench_current_outcome(location)
        if outcome:
            text = BLOOD_BENCH_OUTCOME_TEXT[outcome]
            if outcome == "positive" and not store.blood_reagents_verified:
                text = text + "\n\n" + BLOOD_BENCH_NO_CONTROL_NOTE
            return text
        if store.blood_bench_note:
            return store.blood_bench_note
        if not store.blood_bench_sampled:
            return (
                "Reagents never go on the evidence itself. Rub a clean test "
                "swab on the edge of the stain first."
            )
        return "Add the reagents to the test swab one drop at a time. Watch the swab after each drop."

    def blood_bench_swab_color(location):
        outcome = blood_bench_current_outcome(location)
        if outcome in ("pink", "positive", "invalid_order"):
            return "#ff4d8d"
        if outcome in ("weak", "late"):
            return "#e8b3c4"
        if store.blood_bench_sampled:
            return "#8a3b2e"
        return "#ece7da"

    def blood_bench_swab_caption(location):
        outcome = blood_bench_current_outcome(location)
        if outcome in ("pink", "positive"):
            return "Bright pink, immediately"
        if outcome == "invalid_order":
            return "Pink, but the test is invalid"
        if outcome == "weak":
            return "Faint pink, slow to appear"
        if outcome == "late":
            return "Pink, but read too late"
        if store.blood_bench_sampled:
            return "Stain transferred to the swab"
        return "Clean test swab"

    def blood_bench_can_add(location, reagent):
        return (
            store.blood_bench_sampled
            and not blood_bench_current_outcome(location)
            and reagent not in store.blood_bench_drops
        )

    def blood_bench_take_sample():
        if store.blood_bench_sampled:
            return
        store.blood_bench_sampled = True
        store.blood_bench_note = (
            "A little of the stain is now on the test swab. "
            "The stain itself stays untouched for DNA."
        )
        renpy.restart_interaction()

    BLOOD_BENCH_MISTAKES = {
        "invalid_order": "Wrong Blood Test Order",
        "weak": "Skipped the Methanol",
    }

    def blood_bench_record_mistake(location, outcome=""):
        store.evidence_wrong_moves += 1
        store.evidence_score = max(0, store.evidence_score - 5)
        add_blood_test_mistake(location)
        if outcome in BLOOD_BENCH_MISTAKES:
            add_mistake(BLOOD_BENCH_MISTAKES[outcome], spot=collection_spot_for_location(location))

    def blood_bench_add(reagent):
        """Add one drop of a reagent to the test swab."""
        location = store.active_blood_test_location
        if not blood_bench_can_add(location, reagent):
            return

        drops = store.blood_bench_drops
        drops.append(reagent)

        if "phenolphthalein" in drops and "hydrogen_peroxide" in drops:
            # Both colour-forming reagents are on the swab: the test resolves.
            indicator = drops.index("phenolphthalein")
            if drops.index("hydrogen_peroxide") < indicator:
                outcome = "invalid_order"
            elif "methanol" not in drops or drops.index("methanol") > indicator:
                outcome = "weak"
            else:
                outcome = "pink"
            store.blood_bench_outcome = outcome
            if outcome != "pink":
                blood_bench_record_mistake(location, outcome)
        else:
            store.blood_bench_note = BLOOD_BENCH_DROP_NOTES[reagent]

        renpy.restart_interaction()

    def blood_bench_confirm():
        """Player records the immediate pink as a presumptive positive."""
        location = store.active_blood_test_location
        if store.blood_bench_outcome != "pink":
            return
        store.blood_bench_outcome = ""
        store.blood_bench_procedure_learned = True
        set_blood_test_positive(location, True)
        renpy.notify("Presumptive positive recorded for the {}.".format(BLOOD_TEST_LABELS[location]))
        renpy.restart_interaction()

    def blood_bench_timeout():
        """The reading window closed before the result was recorded."""
        if store.blood_bench_outcome == "pink":
            store.blood_bench_outcome = "late"
            renpy.restart_interaction()

    def blood_bench_retry():
        blood_bench_reset()
        renpy.restart_interaction()

    def blood_bench_repeat():
        """Later stains: repeat the procedure already carried out correctly."""
        location = store.active_blood_test_location
        if not store.blood_bench_procedure_learned or get_blood_test_positive(location):
            return
        store.blood_bench_sampled = True
        store.blood_bench_drops = [key for key, name, image in BLOOD_BENCH_REAGENTS]
        store.blood_bench_outcome = ""
        set_blood_test_positive(location, True)
        renpy.notify("Presumptive positive recorded for the {}.".format(BLOOD_TEST_LABELS[location]))
        renpy.restart_interaction()

    def blood_bench_run_control():
        """Check the reagents on a known blood standard and a blank swab."""
        store.blood_reagents_verified = True
        renpy.notify("Control: known blood turned pink at once, the blank swab stayed colourless. Reagents are working.")
        renpy.restart_interaction()

    def open_blood_test_screen(location):
        store.active_blood_test_location = location
        if not get_blood_test_positive(location):
            blood_bench_reset()
        reset_tool()
        renpy.hide_screen("inventory")
        renpy.show_screen("blood_test_screen", location=location)
        renpy.restart_interaction()

    def close_blood_test_screen():
        renpy.hide_screen("blood_test_screen")
        store.active_blood_test_location = ""
        if not renpy.get_screen("inventory"):
            renpy.show_screen("open_inv")
        renpy.restart_interaction()

    def collect_blood_swab(location):
        item_name = BLOOD_TEST_SWAB_ITEMS.get(location)
        item = store.evids.get(item_name) if item_name else None
        if item is None:
            renpy.notify("Missing swab evidence definition.")
            return

        if item in store.evidence._inventory:
            renpy.notify("You already collected this sample.")
            reset_tool()
            renpy.restart_interaction()
            return

        store.evidence.add_to_inventory(item)
        renpy.notify(
            "{} collected! Place it in a tube from your toolbox.".format(item_name)
        )
        reset_tool()
        renpy.restart_interaction()

    def handle_blood_hotspot(location):
        """Route blood hotspot clicks: reagents, swab collection, or inspect panel."""
        tool = store.active_tool

        if tool in BLOOD_TEST_REAGENTS:
            # Reagents go on a test swab at the bench, never on the stain.
            open_blood_test_screen(location)
            return

        if tool == "swab_pack":
            if not get_blood_test_positive(location):
                add_mistake("Swabbed Before Testing", spot=collection_spot_for_location(location))
                store.evidence_wrong_moves += 1
                store.evidence_score = max(0, store.evidence_score - 10)
                reset_tool()
                renpy.call_in_new_context("nina_blood_test_required_warning")
                return
            collect_blood_swab(location)
            return

        # Bare click on the stain: open the test bench.
        open_blood_test_screen(location)

    def click_pool_blood_direct():
        handle_blood_hotspot("pool")

    def click_pool_photo_direct():
        if store.active_tool == "camera":
            open_crime_scene_camera("blood_pool")

    def submit_scalebar_label(is_correct=True):
        if not is_correct:
            add_mistake("Wrong Scale Label", spot="fingerprint")
            store.evidence_wrong_moves += 1
            store.evidence_score = max(0, store.evidence_score - 10)
            renpy.notify("Incorrect scale selected! (Mistake recorded)")
        else:
            renpy.notify("Correct scale selected!")
        
        store.fingerprint_scalebar_placed = True
        renpy.hide_screen("scalebar_label_screen")
        reset_tool()
        renpy.restart_interaction()

    def take_fingerprint_photo():
        # Legacy camera_setup_screen path; opens the overlay camera instead.
        renpy.hide_screen("camera_setup_screen")
        open_crime_scene_camera("fingerprint")

    def submit_backing_card(is_correct):
        if not is_correct:
            add_mistake("Wrong Backing Card Details", spot="fingerprint")
            store.evidence_wrong_moves += 1
            renpy.call_in_new_context("nina_backing_card_wrong")
            return
            
        fp_item = store.evids.get("Fingerprint")
        if fp_item:
            development_labels = {
                "black": "Black Granular Powder",
                "white": "Gray Granular Powder",
                "hungarian_red": "Hungarian Red + Distilled Water",
            }
            desc = (
                "A fingerprint recovered from the study lamp.\n"
                "Case: 2026-10A\n"
                "Date: {}\n"
                "Officer: Detective\n"
                "Location: Study Lamp\n"
                "Method: Tape lift (Roller: {}).\n"
                "Development: {}."
            ).format(
                store.CASE_DATE,
                "Yes" if store.fingerprint_roller_used else "No",
                development_labels.get(store.fingerprint_powder, "Unknown")
            )
            fp_item.description = desc
            store.evidence.add_to_inventory(fp_item)
            store.fingerprint_collected = True
            
        renpy.hide_screen("backing_card_form_screen")
        renpy.notify("Fingerprint evidence added to inventory!")
        reset_tool()
        renpy.restart_interaction()

    def collection_letter_grade():
        """Map collection evidence_score to a letter grade."""
        score = getattr(store, "evidence_score", 100)
        if score >= 90:
            return "A"
        if score >= 80:
            return "B"
        if score >= 70:
            return "C"
        if score >= 60:
            return "D"
        return "F"

    def check_lab_transition():
        # Queue Nina's lab prompt after 3 items; a timer starts it once the player is free.
        if (
            not store.asked_lab_transition
            and not store.lab_transition_pending
            and len(store.evidence._inventory) >= 3
        ):
            store.lab_transition_pending = True
            renpy.show_screen("deferred_lab_transition")

    def begin_pending_lab_transition():
        if not store.lab_transition_pending:
            renpy.hide_screen("deferred_lab_transition")
            return

        blocking_screens = (
            "evidence_collected_notice",
            "inventory",
            "inventory_info",
            "pack_evidence_screen",
            "camera_setup_screen",
            "camera_preview_ui",
            "photo_score_display",
            "photo_album",
            "photo_viewer",
            "backing_card_form_screen",
            "scalebar_label_screen",
            "blood_test_screen",
            "camera_hint_overlay",
        )

        if any(renpy.get_screen(name) for name in blocking_screens):
            return

        # Wait while the player is holding evidence.
        if getattr(store, "held_evidence", None) is not None:
            return

        store.lab_transition_pending = False
        store.asked_lab_transition = True
        renpy.hide_screen("deferred_lab_transition")

        # New context, so keeping looking returns the player to where they were.
        if renpy.call_in_new_context("nina_lab_transition_dialogue"):
            renpy.jump("lab_scene")
        renpy.restart_interaction()

    def click_fingerprint_hotspot():
        tool = store.active_tool
        
        # Camera: require attachments, then open overlay viewfinder
        if tool == "camera":
            missing = missing_fingerprint_camera_attachment()
            if missing is not None:
                reset_tool()
                renpy.call_in_new_context(
                    "nina_fingerprint_camera_setup_warning",
                    missing,
                )
                renpy.restart_interaction()
                return
            open_crime_scene_camera("fingerprint")
            return
            
        # If swab is used, trigger warning, log mistake, and do NOT collect it
        if tool == "swab_pack":
            add_mistake("Swab on Fingerprint", spot="fingerprint")
            store.evidence_wrong_moves += 1
            store.evidence_score = max(0, store.evidence_score - 10)
            renpy.call_in_new_context("nina_fingerprint_swab_warning")
            reset_tool()
            renpy.restart_interaction()
            return
            
        # Powder works but is flagged at the end; Hungarian Red suits metal better.
        if tool in ["black_granular_powder", "gray_granular_powder", "gray_magnetic_powder"]:
            if store.fingerprint_powder or store.fingerprint_dye_applied:
                renpy.notify("This print has already been developed — no need for powder.")
                reset_tool()
                renpy.restart_interaction()
                return

            if tool == "black_granular_powder":
                store.fingerprint_powder = "black"
                store.fingerprint_powder_correct = True
                store.fingerprint_method = "powder"
                renpy.notify("Powder applied, revealing the print.")
                reset_tool()
            elif tool == "gray_granular_powder":
                store.fingerprint_powder = "white"
                store.fingerprint_powder_correct = True
                store.fingerprint_method = "powder"
                renpy.notify("Powder applied, revealing the print.")
                reset_tool()
            elif tool == "gray_magnetic_powder":
                add_mistake("Wrong Powder", spot="fingerprint")
                store.evidence_wrong_moves += 1
                store.evidence_score = max(0, store.evidence_score - 10)
                renpy.call_in_new_context("nina_magnetic_powder_warning")
                reset_tool()
            renpy.restart_interaction()
            return

        # Hungarian Red: preferred for this metal surface.
        if tool == "hungarian_red":
            if store.fingerprint_powder or store.fingerprint_dye_applied:
                renpy.notify("This print has already been developed — no need for Hungarian Red.")
                reset_tool()
                renpy.restart_interaction()
                return
            store.fingerprint_dye_applied = True
            renpy.notify("Hungarian Red applied to the print.")
            reset_tool()
            renpy.restart_interaction()
            return

        # Distilled water rinses the dye and develops the print.
        if tool == "distilled_water":
            if store.fingerprint_powder:
                renpy.notify("This print has already been developed.")
                reset_tool()
                renpy.restart_interaction()
                return
            if not store.fingerprint_dye_applied:
                renpy.notify("Apply Hungarian Red before rinsing with water.")
                renpy.restart_interaction()
                return
            if store.fingerprint_water_applied:
                renpy.restart_interaction()
                return
            store.fingerprint_water_applied = True
            store.fingerprint_powder = "hungarian_red"
            store.fingerprint_powder_correct = True
            store.fingerprint_method = "hungarian_red_water"
            renpy.notify("Water applied, revealing the print.")
            reset_tool()
            renpy.restart_interaction()
            return
            
        # Scalebar
        if tool == "scalebar":
            if not store.fingerprint_scalebar_placed:
                if not store.fingerprint_powder:
                    add_mistake("Scale Before Developing", spot="fingerprint")
                    store.evidence_wrong_moves += 1
                    store.evidence_score = max(0, store.evidence_score - 10)
                renpy.show_screen("scalebar_label_screen")
            renpy.restart_interaction()
            return
            
        # Pencil Crayon
        if tool == "pencil_crayon":
            if not store.fingerprint_circled:
                if not store.fingerprint_powder:
                    add_mistake("Circled Before Developing", spot="fingerprint")
                    store.evidence_wrong_moves += 1
                    store.evidence_score = max(0, store.evidence_score - 10)
                    renpy.notify("Fingerprint circled with pencil crayon (Mistake recorded).")
                else:
                    renpy.notify("Fingerprint circled with pencil crayon.")
                store.fingerprint_circled = True
                reset_tool()
            renpy.restart_interaction()
            return
            
        # Fingerprint Tape
        if tool == "fingerprint_tape":
            if not store.fingerprint_tape_applied:
                if not store.fingerprint_powder:
                    add_mistake("Lifted Before Developing", spot="fingerprint")
                    store.evidence_wrong_moves += 1
                    store.evidence_score = max(0, store.evidence_score - 10)
                if not store.fingerprint_scalebar_placed:
                    add_mistake("Lifted Without a Scale", spot="fingerprint")
                    store.evidence_wrong_moves += 1
                    store.evidence_score = max(0, store.evidence_score - 10)
                if not store.fingerprint_photo_taken:
                    add_mistake("Lifted Before Photographing", spot="fingerprint")
                    store.evidence_wrong_moves += 1
                    store.evidence_score = max(0, store.evidence_score - 10)
                    
                store.fingerprint_tape_applied = True
                renpy.notify("Fingerprint tape applied over the print.")
                reset_tool()
            renpy.restart_interaction()
            return
            
        # Roller
        if tool == "roller":
            if not store.fingerprint_tape_applied:
                add_mistake("Tape Not Applied First", spot="fingerprint", where="roller")
                store.evidence_wrong_moves += 1
                store.evidence_score = max(0, store.evidence_score - 10)
                renpy.notify("Mistake: You must apply tape first!")
                reset_tool()
            elif not store.fingerprint_roller_used:
                store.fingerprint_roller_used = True
                renpy.notify("Roller used on the tape to ensure a smooth lift.")
                reset_tool()
            renpy.restart_interaction()
            return
            
        # Backing Card
        if tool == "backing_card":
            if not store.fingerprint_tape_applied:
                add_mistake("Tape Not Applied First", spot="fingerprint", where="backing card")
                store.evidence_wrong_moves += 1
                store.evidence_score = max(0, store.evidence_score - 10)
                renpy.notify("Mistake: You must apply tape before lifting!")
                reset_tool()
            elif not store.fingerprint_transferred:
                store.fingerprint_transferred = True
                renpy.show_screen("backing_card_form_screen")
                reset_tool()
            renpy.restart_interaction()
            return

        # Any other tools do nothing here
        renpy.restart_interaction()

    def use_evidence_bag():
        if getattr(store, "held_evidence", None) is None:
            renpy.notify("You are not holding any evidence to pack.")
            return
            
        if store.evidence_bags_left <= 0:
            renpy.notify("You have no evidence bags left!")
            return
        
        # Photographs are stored digitally; bagging one would waste a bag.
        if "Photo" in store.held_evidence.name:
            renpy.notify("Photographs are saved digitally. They don't need an evidence bag.")
            return

        # Check if they are trying to pack a raw swab
        if store.held_evidence.name.startswith("Swab with Blood"):
            # Bare swab: warn and record a mistake instead of packing.
            add_mistake("Swab Packed Without a Tube", spot=collection_spot_for_item(store.held_evidence.name))
            store.evidence_wrong_moves += 1
            store.evidence_score = max(0, store.evidence_score - 10)
            renpy.hide_screen("inventory")
            renpy.call_in_new_context("nina_swab_warning")
            # Re-open inventory so they can continue
            renpy.show_screen("inventory")
            renpy.restart_interaction()
            return
            
        # Hide the inventory screen to show the packing screen clearly
        renpy.hide_screen("inventory")
        # Show the packing screen
        renpy.show_screen("pack_evidence_screen")
        renpy.restart_interaction()

    def finish_packing_evidence():
        if store.held_evidence is None:
            # Nothing to pack (e.g. the packing screen survived a rollback).
            renpy.hide_screen("pack_evidence_screen")
            renpy.restart_interaction()
            return

        if not store.bag_sealed:
            # Unsealed bag counts as a mistake.
            add_mistake(
                "Bag Not Sealed",
                spot=collection_spot_for_item(store.held_evidence.name),
                where=collection_short_name(store.held_evidence.name),
            )
            store.evidence_wrong_moves += 1
            store.evidence_score = max(0, store.evidence_score - 10)
            renpy.notify("Mistake: You forgot to seal the evidence bag!")
        else:
            renpy.notify("Evidence packed and sealed successfully!")
        
        # Modify the held evidence item
        item = store.held_evidence
        item.image_name = "inventory-evidence_bag"
        if store.bag_sealed:
            item.description += "\n(Packed & Sealed)"
        else:
            item.description += "\n(Packed but UNSEALED)"
        
        # Refresh the inventory tab display visually
        store.evidence.refresh_visible_inventory()
        
        # Decrement bags count
        store.evidence_bags_left = max(0, store.evidence_bags_left - 1)
        
        # Reset state
        store.held_evidence = None
        store.bag_sealed = False
        renpy.hide_screen("pack_evidence_screen")
        
        # Reopen the evidence tab to show the packed bag.
        if not store.asked_lab_transition:
            store.selected_inventory = store.evidence
            renpy.show_screen("inventory")
        renpy.restart_interaction()

    def toggle_hold_evidence(item):
        # Using an already-equipped tube unequips it.
        if item is not None and item in (
            getattr(store, "prep_equipped_item", None),
            getattr(store, "extraction_machine_equipped", None),
            getattr(store, "centrifuge_sample_item", None),
            getattr(store, "spinner_sample_item", None),
        ):
            if item is store.prep_equipped_item:
                prep_return_unequipped()
            elif item is store.extraction_machine_equipped:
                extraction_return_machine_tube()
            elif item is store.centrifuge_sample_item:
                centrifuge_reset_rotor(return_sample=True)
                renpy.restart_interaction()
            elif item is store.spinner_sample_item:
                spinner_reset_rotor(return_sample=True)
                renpy.restart_interaction()
            return

        # During DNA prep, Use on a collected tube equips it onto the bench.
        if renpy.get_screen("swab_screen") and item is not None:
            if prep_is_add_al_step() or prep_is_add_ate_step() or prep2_bench_tool_active():
                if item.name.startswith("Processed Tube with Swab") or item.name == getattr(
                    store, "NEG_CONTROL_NAME", "Negative Control Tube"
                ):
                    if prep_is_add_ate_step():
                        prep_equip_ate_tube(item)
                    elif prep_is_add_al_step():
                        prep_equip_al_from_inventory(item)
                    else:
                        prep_equip_bench_tube(item)
                    return
                renpy.notify(
                    "Equip your sample tube or Negative Control to add Buffer ATE."
                    if prep_is_add_ate_step()
                    else ("Equip your sample tube or Negative Control to add Buffer AL." if prep_is_add_al_step()
                    else "Equip your sample tube or Negative Control for this reagent.")
                )
                return
            tube_map = getattr(store, "PREP_TUBE_PROCESS_MAP", {})
            if item.name in tube_map:
                prep_equip_from_inventory(item)
                return
            if item.name.startswith("Processed Tube with Swab"):
                renpy.notify("That tube is already prepped. Use it on vortex / centrifuge next.")
                return

        # Centrifuge balance: Use negative control after placing the sample.
        # On other machines, Use equips it like the sample tube (same procedure steps).
        if item is not None and item.name == getattr(store, "NEG_CONTROL_NAME", "Negative Control Tube"):
            if renpy.get_screen("centrifuge"):
                centrifuge_pick_neg_control(item)
                return
            if renpy.get_screen("spinner"):
                spinner_pick_neg_control(item)
                return
            expected = extraction_expected_tool()
            if expected == "al":
                renpy.notify("Open Prep, then Use the Negative Control Tube to add Buffer AL.")
                return
            if expected not in (None, "prep") and not extraction_complete():
                extraction_equip_processed_tube(item)
                return
            renpy.notify("Use the Negative Control Tube on extraction machines, or on a centrifuge to balance.")
            return

        # Post-prep extraction: Use a processed tube to equip it on the machine.
        if item is not None and item.name.startswith("Processed Tube with Swab"):
            expected = extraction_expected_tool()
            if expected == "al":
                renpy.notify("Open Prep, then Use the tube to add Buffer AL.")
                return
            if expected not in (None, "prep") and not extraction_complete():
                extraction_equip_processed_tube(item)
                return

        if getattr(store, "held_evidence", None) == item:
            store.held_evidence = None
            renpy.notify("Unheld: {}".format(item.name))
        else:
            store.held_evidence = item
            if getattr(store, "asked_lab_transition", False):
                renpy.notify("Holding: {}.".format(item.name))
            else:
                renpy.notify("Holding: {}. Open Toolbox to pack it in an Evidence Bag.".format(item.name))
                store.selected_inventory = store.toolbox
        renpy.restart_interaction()
