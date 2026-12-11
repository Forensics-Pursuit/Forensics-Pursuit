init -10 python:
    """
    This file contains all code related to the inventory system. 

    Loading inventory items ---------------------------------------------------------------
    
    You must create two json files, one for your toolbox items and one for your
    evidence items. You can load your items using the load_items(filename) function.
    This function will return a dictionary of item names to Item objects for filename.
    script.rpy currently loads in items from toolbox.json and evidence.json. However, it
    is possible that in later scenarios (lab, courtroom) you may want to separate item
    jsons by level.

    Each object in the jsons takes values for the attrbutes in the Item class (name, description,
    image_name, usable, action). The only mandatory attributes are name and image_name (this
    will allow the item to show up in the inventory at minimum). To make the item usable,
    you should include the usable (set this to True) and action attributes.
    The action attribute should link to a function that you want to run when the item is clicked.
    You can place these functions in the inventory_functions.rpy file.

    Adding and removing inventory items ---------------------------------------------------
    
    To add items to the toolbox, use "toolbox.add_to_inventory(<tool-item>)".
    <tool-item> must be of type Item. You can use the dictionary generated from load_items
    to do this. Similarly, to add items to the evidence, use "evidence.add_to_inventory(<evidence-item>)".

    To remove items from the tooblox, use "toolbox.delete_from_inventory(<Item>)". You
    can use the same function to remove from the evidence.

    Displaying the inventory --------------------------------------------------------------

    You may use either "show screen inventory" or "call screen inventory". In almost all
    cases, you will want to use the former to allow screens below to be clickable. 
    However, if you want to force the player to interact with the inventory before moving 
    on, use the latter.

    To hide the inventory, use "hide screen inventory"
    """

    from typing import Optional, List, Dict, Callable
    import json
    
    class Item:
        """
        This class is responsible for instantiating an item (either a toolbox or evidence
        item). 

        Instance Attributes:
            - name: The name of the item. Rendered when the player chooses to view more
            details about the item. This is required.
            - description: A brief description of the item. Rendered when the player 
            chooses to view more details about the item. By default, set to an empty string.
            - imagename: The name of the image for this item. This should be approximately
            200x200px and either a png, jpg, or jpeg. Do not include the png, jpg, jpeg
            suffix. This is required.
            - usable: If the item is usable, then upon clicking the Use (left hand) icon,
            the action below will run. You will not want your tools to be accessible in
            all cases. By default, set to False.
            - action: This will run when the player chooses to use the item. By default,
            set to None.
        """
        name: str
        description: str
        image_name: str
        usable: bool
        action: Optional[Callable]


        def __init__(self, name: str, image_name: str, description: str = "", usable: bool = False, action: Callable = None) -> None:
            self.name = name
            self.description = description
            self.image_name = image_name
            self.usable = usable
            self.action = action


        def set_name(self, name: str) -> None:
            self.name = name


        def set_description(self, description: str) -> None:
            self.description = description


        def set_image_name(self, image_name: str) -> None:
            self.image_name = image_name


        def set_usable(self, usable: bool) -> None:
            self.usable = usable


        def set_action(self, action: Callable) -> None:
            self.action = action


    class Evidence(Item):
        """
        An extension of the Item class for an evidence item. This is not required, nor
        is it explicitly used in the default inventory code. If by any chance,
        you need to explicitly keep track of an evidence item's collection status, you 
        may use this class. However, you could also just add and remove from your
        evidence inventory as necessary to do that as well.
        """
        collected: bool


        def __init__(self, name: str, description: str, image_name: str, usable: bool = False, action: Callable = None, collected: bool = False) -> None:
            super().__init__(name, description, image_name, usable, action)
            self.collected = collected


        def set_collected(self, collected: bool) -> None:
            self.collected = collected


    class Inventory:
        """
        This class is responsible for instantiating the toolbox and evidence inventories
        respectively. 

        Instance Attributes:
            - _inventory: This houses all accessible inventory items. All inventory items
            are not necessarily visible. The player can only see at most 5 inventory items
            at a time.
            - visible_inventory: This is a paginated version of _inventory. This is the
            portion of the inventory that is displayed to the player.
            - page: The current page of the inventory.
            - start_index: The index of the first item of visible_inventory with respect
            to _inventory.
        """
        _inventory: List[Item]
        visible_inventory: List[Optional[Item]]
        page: int
        start_index: int


        def __init__(self) -> None:
            self._inventory = []
            self.visible_inventory = [None, None, None, None, None]
            self.page = 1
            self.start_index = 0
        

        def set_inventory(self, inventory: List[Item]) -> None:
            self._inventory = inventory
            self.page = 1
            self.start_index = 0
            self.refresh_visible_inventory()


        def reset_inventory(self) -> None:
            self._inventory = []
            self.page = 1
            self.start_index = 0
            self.refresh_visible_inventory()
            

        def add_to_inventory(self, item: Item) -> None:
            self._inventory.append(item)
            self.refresh_visible_inventory()
            if self == store.evidence:
                if not getattr(store, "is_packing_evidence", False):
                    renpy.show_screen(
                        "evidence_collected_notice",
                        item_name=item.name
                    )
                    renpy.restart_interaction()
                store.check_lab_transition()


        def get_item_by_name(self, name: str) -> Optional[Item]:
            """Return the first inventory item with the given name, if one exists."""
            for item in self._inventory:
                if item is not None and item.name == name:
                    return item

            return None


        def delete_from_inventory(self, item: Item) -> None:
            if item in self._inventory:
                self._inventory.remove(item)
                self.refresh_visible_inventory()


        def refresh_visible_inventory(self) -> None:
            if len(self._inventory) == 0:
                self.start_index = 0
            elif self.start_index >= len(self._inventory):
                self.start_index = ((len(self._inventory) - 1) // 5) * 5

            self.page = (self.start_index // 5) + 1
            self.set_visible_inventory(self._inventory[self.start_index : self.start_index + 5])


        def set_visible_inventory(self, visible_inventory: List[Item]) -> None:
            self.visible_inventory = visible_inventory[:5]

            if (len(self.visible_inventory) < 5):
                for i in range(5 - len(self.visible_inventory)):
                    self.visible_inventory.append(None)
        

        def previous(self) -> None:
            if self.page > 1:
                self.start_index -= 5
                self.refresh_visible_inventory()


        def next(self) -> None:
            if self.start_index + 5 < len(self._inventory):
                self.start_index += 5
                self.refresh_visible_inventory()


    def inventory_hover_enter(item_name, slot_index):
        """Track the hovered slot so its name badge can be drawn at panel level."""
        store.hovered_item_name = item_name
        store.hovered_item_slot = slot_index

    def inventory_hover_exit(item_name):
        # unhovered can arrive after the next hovered, so check the slot first.
        if store.hovered_item_name == item_name:
            store.hovered_item_name = ""


    def view_item(name, image_name, description) -> None:
        """
        This function is used in the click action of screen inventory_slot's
        view-inventory-item button.
        """
        # Always dismiss first so a stuck/hidden-behind popup can reopen cleanly.
        if renpy.get_screen("inventory_info"):
            renpy.hide_screen("inventory_info")
            renpy.restart_interaction()
        renpy.show_screen(
            "inventory_info",
            name=name,
            image_name=image_name,
            description=description or "No description provided.",
        )
        renpy.restart_interaction()
    

    def use_item(usable, action) -> None:
        """
        This function is used in the click action of screen inventory_slot's
        use-inventory-item button.
        """
        if action != None and usable:
            action()


    def resolve_inventory_action(action_name):
        """
        This function is used in the load_items function below to assign the
        specified Callable in the json file to an Item if it exists.
        """
        if action_name == None:
            return None

        action = getattr(renpy.store, action_name, None)
        if action is None:
            action = globals().get(action_name)

        if callable(action):
            return action

        return None

    
    def load_items(filename: str) -> Dict[str, Item]:
        """
        This function is used to load items from a json file. It returns a
        dictionary of item names to their respective Item objects.
        """
        items = {}

        with renpy.file(filename) as item_file:
            item_data = json.loads(item_file.read().decode("utf-8"))
        
        for item in item_data:
            new_item = Item(
                item["name"],
                item["image_name"],
                item.get("description", ""),
                item.get("usable", False),
                resolve_inventory_action(item.get("action"))
            )

            items[item["name"]] = new_item
        
        return items
    

    toolbox = Inventory()
    evidence = Inventory()


screen inventory():
    modal True
    zorder 200
    on "show" action [SetVariable("inventory_open", True), Hide("open_inv")]
    on "replace" action [SetVariable("inventory_open", True), Hide("open_inv")]
    on "hide" action [SetVariable("inventory_open", False), Show("open_inv")]
    on "replaced" action [SetVariable("inventory_open", False), Show("open_inv")]

    $ inventory = evidences if courtroom_ui_active else selected_inventory

    # Click outside the inventory panel → warn player to close it first.
    button:
        background "#00000055"
        xfill True
        yfill True
        action Show("lab_notify", message="Close the inventory before interacting with the scene.", correct=False)

    # Mouse wheel pagination for both the toolbox and evidence tabs.
    key "mousedown_4" action If(
        inventory.page > 1,
        Function(inventory.previous),
        NullAction()
    )
    key "mousedown_5" action If(
        inventory.start_index + 5 < len(inventory._inventory),
        Function(inventory.next),
        NullAction()
    )

    frame:
        background None

        # Catch empty-panel clicks so they do not trigger the outside warning.
        button:
            background None
            xpos 0
            ypos 0
            xysize (340, 1080)
            action NullAction()

        # The courtroom has a single case-file list, so it has nothing to tab between.
        if not courtroom_ui_active:
            hbox:
                xoffset 10
                yoffset 17

                imagebutton:
                    auto "tool-inventory-icon-%s" at Transform(zoom=0.85)
                    insensitive "tool-inventory-icon-hover"
                    sensitive (inventory != toolbox)
                    action SetVariable("selected_inventory", toolbox)

                imagebutton:
                    auto "inventory-icon-%s" at Transform(zoom=0.85)
                    insensitive "inventory-icon-hover"
                    sensitive (inventory != evidence)
                    action SetVariable("selected_inventory", evidence)


        add Transform("inventory-bg", xzoom=0.83, yzoom=0.95, yoffset=40)

        if getattr(store, "held_evidence", None) is not None:
            frame:
                background "#e67e22dd"
                padding (15, 10)
                xpos 230
                ypos 100
                hbox:
                    spacing 15
                    add Transform(held_evidence.image_name, xysize=(50, 50), yalign=0.5)
                    vbox:
                        spacing 5
                        text "Holding: [held_evidence.name]" size 16 color "#ffffff" bold True
                        # Photos are saved digitally, so there is nothing to pack.
                        if not asked_lab_transition and "Photo" not in held_evidence.name:
                            text "Open Toolbox & click Evidence Bag to pack it." size 14 color "#eeeeee"

        imagebutton:
            auto "close-inv-%s" at Transform(rotate=1, xoffset=49, yoffset=350)
            action [SetVariable("dialogue_boxes_visible", True), Hide("inventory"), Show("open_inv")]

        # Photo album access from Evidence tab (Item/Inventory compatible)
        if not courtroom_ui_active and inventory == evidence and camera_has_photos():
            textbutton "Photo Album":
                xpos 230
                ypos 55
                text_size 18
                background "#1f4b63dd"
                hover_background "#2d6f8f"
                padding (12, 6)
                action Function(camera_open_album)
                tooltip "Browse photographs you have taken"


        vbox:
            xoffset 32

            imagebutton:
                idle ("inventory-arrow-up-enabled-idle" if inventory.page > 1 else "inventory-arrow-up-disabled")
                hover ("inventory-arrow-up-enabled-hover" if inventory.page > 1 else "inventory-arrow-up-disabled")
                at Transform(yoffset=60)
                action If(inventory.page > 1, Function(inventory.previous), NullAction())

            imagebutton:
                idle ("inventory-arrow-down-enabled-idle" if inventory.start_index + 5 < len(inventory._inventory) else "inventory-arrow-down-disabled")
                hover ("inventory-arrow-down-enabled-hover" if inventory.start_index + 5 < len(inventory._inventory) else "inventory-arrow-down-disabled")
                at Transform(yoffset=949)
                action If(inventory.start_index + 5 < len(inventory._inventory), Function(inventory.next), NullAction())

        vbox:
            spacing 30
            xoffset 60
            yoffset 160

            for i, item in enumerate(inventory.visible_inventory):
                use inventory_slot(item, slot_index=i)

    # Name badge for the hovered tile, drawn here so long names fit on one line.
    if hovered_item_name:
        frame:
            xpos 205
            ypos 160 + hovered_item_slot * 160 + 42
            background Frame("gui/notify.png", gui.notify_frame_borders, tile=gui.frame_tile)
            padding gui.notify_frame_borders.padding
            text "[hovered_item_name]":
                style "notify_text"
                xmaximum 420


screen inventory_slot(item=None, slot_index=0):
    # This screen is used by the inventory screen to create slots for
    # each item. You never need to call this explicitly.

    default show_overlay = False
    default show_info = False

    $ name = item.name if item != None else "No name provided"
    $ image_name = item.image_name if item != None else ""
    $ description = item.description if item != None else "No description provided"
    $ is_evidence_item = (item in store.evidence._inventory) if item != None else False
    # Usable evidence reagents (e.g. Buffer ATL + ProK) keep their own action.
    $ has_own_action = (item is not None and item.usable and item.action is not None)
    $ usable = (item.usable or is_evidence_item) if item != None else False
    $ item_action = (
        item.action if has_own_action
        else (Function(toggle_hold_evidence, item) if is_evidence_item else (item.action if item != None else None))
    )

    fixed:
        fit_first True
        xysize (130, 130)

        mousearea:
            area (0, 0, 130, 130)
            hovered [
                SetLocalVariable("show_overlay", True),
                Function(inventory_hover_enter, name, slot_index),
            ]
            unhovered [
                SetLocalVariable("show_overlay", False),
                Function(inventory_hover_exit, name),
            ]

        add "inventory-slot"

        if image_name != "":
            add Transform(image_name, xysize=(90, 90), xoffset=20, yoffset=20)
            
            if name == "Evidence Bag":
                text "x[evidence_bags_left]" color "#fff" size 18 bold True xalign 0.85 yalign 0.85
        
            if show_overlay:
                add Transform("inventory-item-overlay", yzoom=0.67, xzoom=0.6)

                hbox:
                    spacing 10
                    xoffset 15
                    yoffset 40

                    imagebutton:
                        auto "use-inventory-item-%s" at Transform(zoom=0.47)
                        action Function(use_item, usable, item_action)
                        sensitive usable

                    imagebutton:
                        auto "view-inventory-item-%s" at Transform(zoom=0.47)
                        action Function(view_item, name=name, image_name=image_name, description=description)


screen inventory_info(name="", image_name="", description=""):
    # Shown above the inventory (zorder 300). Click outside, Escape, or Close to dismiss.

    modal True
    zorder 300

    key "K_ESCAPE" action Hide("inventory_info")
    key "mouseup_3" action Hide("inventory_info")

    # Backdrop dismiss.
    button:
        background "#000000aa"
        xfill True
        yfill True
        action Hide("inventory_info")

    # Card content (absorbs clicks so backdrop does not steal Close).
    frame:
        xalign 0.5
        yalign 0.5
        xmaximum 920
        ymaximum 760
        background None
        padding (20, 20)

        fixed:
            xysize (880, 720)

            # Absorb clicks on the card body (not the Close button).
            button:
                background None
                xpos 0
                ypos 0
                xysize (880, 620)
                action NullAction()

            if image_name == "images/transcript.png":
                add Transform(image_name, zoom=0.85, xalign=0.5, yalign=0.32)
            else:
                add Transform("inventory-icon-bg", zoom=0.7, xalign=0.5, yalign=0.38)
                add Transform(image_name, xysize=(200, 200), xalign=0.5, yalign=0.32)

            text "[name]":
                size 28
                xalign 0.5
                yalign 0.58
                color "#ffffff"
                outlines [ (1, "#000000", 0, 0) ]

            text "[description]":
                size 22
                xalign 0.5
                yalign 0.70
                xmaximum 780
                text_align 0.5
                color "#eeeeee"
                outlines [ (1, "#000000", 0, 0) ]

            textbutton "Close":
                style "lab_close_button"
                text_style "lab_close_button_text"
                action Hide("inventory_info")
                xalign 0.5
                yalign 0.92


screen evidence_collected_notice(item_name="Evidence"):
    zorder 200

    frame at evidence_notice_appear:
        xalign 0.98
        yalign 0.14
        xmaximum 540
        padding (24, 20)
        background Solid("#17354aee")

        vbox:
            spacing 8

            text "EVIDENCE COLLECTED":
                size 24
                color "#8fd3ff"
                bold True

            text "[item_name]":
                size 22
                color "#ffffff"
                bold True

            if "Photo" in item_name:
                text "It was saved to your Evidence inventory. Photos are stored digitally, so they don't need an evidence bag.":
                    size 18
                    color "#e2edf3"
            else:
                text "It was added to your Evidence inventory. Open the Evidence tab and click the hand button to hold it.":
                    size 18
                    color "#e2edf3"

    timer 4.5 action Hide("evidence_collected_notice")


transform evidence_notice_appear:
    on show:
        alpha 0.0
        xoffset 50
        easeout 0.25 alpha 1.0 xoffset 0
    on hide:
        easein 0.25 alpha 0.0 xoffset 50


screen deferred_lab_transition():
    # Waits until the player is free, then starts Nina's lab prompt.
    timer 0.25 repeat True action Function(begin_pending_lab_transition)


screen open_inv():
    zorder 200
    # This screen is a button that allows the player to open the inventory.
    if (
        not renpy.get_screen("inventory")
        and not renpy.get_screen("backing_card_form_screen")
        and not renpy.get_screen("scalebar_label_screen")
        and not renpy.get_screen("camera_setup_screen")
        and not renpy.get_screen("camera_preview_ui")
        and not renpy.get_screen("photo_score_display")
        and not renpy.get_screen("photo_album")
        and not renpy.get_screen("photo_viewer")
        and not renpy.get_screen("pack_evidence_screen")
        and not renpy.get_screen("blood_test_screen")
    ):
        imagebutton:
            auto "open-inv-%s" at Transform(yalign=0.53)
            action [SetVariable("dialogue_boxes_visible", False), Show("inventory"), Hide("open_inv")]

        if getattr(store, "held_evidence", None) is not None:
            frame:
                background "#e67e22dd"
                padding (15, 10)
                align (0.5, 0.05)
                hbox:
                    spacing 15
                    align (0.5, 0.5)
                    add Transform(held_evidence.image_name, xysize=(50, 50), yalign=0.5)
                    vbox:
                        spacing 5
                        text "Holding: [held_evidence.name]" size 18 color "#ffffff" bold True xalign 0.5
                        # Photos are saved digitally, so there is nothing to pack.
                        if not asked_lab_transition and "Photo" not in held_evidence.name:
                            text "Open Toolbox -> Click 'Evidence Bag' to pack it." size 14 color "#eeeeee" xalign 0.5


default selected_inventory = toolbox
default inventory_open = False

# Set while the courtroom scenario owns the shared say/input/inventory screens.
default hovered_item_name = ""
default hovered_item_slot = 0

default courtroom_ui_active = False
# Lowered while the inventory covers the courtroom's dialogue box.
default dialogue_boxes_visible = True

transform blood_bench_countdown(seconds):
    xzoom 1.0
    linear seconds xzoom 0.0


screen blood_test_screen(location="lamp"):
    modal True
    zorder 120
    add Solid("#000000c8")

    $ _label = BLOOD_TEST_LABELS.get(location, location)
    $ _outcome = blood_bench_current_outcome(location)
    $ _failed = _outcome in BLOOD_BENCH_FAILED
    $ _message = blood_bench_message(location)
    $ _result_bg = "#1e5a37" if _outcome == "positive" else ("#6b2a2a" if _failed else ("#7a2f52" if _outcome == "pink" else "#1a3344"))

    frame:
        # Fixed top so the bottles don't move as messages grow.
        xalign 0.5
        ypos 150
        background Frame("gui/frame.png", 10, 10)
        padding (44, 34)
        xsize 1320

        vbox:
            spacing 20
            xfill True

            vbox:
                xalign 0.5
                spacing 4
                text "Presumptive Blood Test" size 36 color "#ffffff" bold True xalign 0.5
                text "Sample: [_label]" size 22 color "#cfd8dc" xalign 0.5

            hbox:
                spacing 34

                # ---- 1. Test swab ----
                vbox:
                    xsize 300
                    spacing 12
                    text "1. TEST SWAB" size 20 color "#8fd3ff" bold True

                    frame:
                        xysize (300, 230)
                        background "#20262c"
                        padding (0, 0)
                        # Stick, then the cotton tip that takes the colour.
                        add Solid("#d9c7a3") xysize (14, 130) xalign 0.5 ypos 92
                        add Solid("#00000055") xysize (84, 104) xalign 0.5 ypos 10
                        add Solid(blood_bench_swab_color(location)) xysize (76, 96) xalign 0.5 ypos 14

                    text blood_bench_swab_caption(location) size 20 color "#ffffff" xalign 0.5 text_align 0.5

                    if not blood_bench_sampled and not _outcome:
                        textbutton "Rub a test swab on the stain":
                            xalign 0.5
                            text_size 20
                            text_color "#ffffff"
                            text_hover_color "#ffffff"
                            background "#2d6f8f"
                            hover_background "#3a8bb3"
                            padding (16, 10)
                            action Function(blood_bench_take_sample)

                # ---- 2. Reagents ----
                vbox:
                    xsize 470
                    spacing 12
                    text "2. REAGENTS" size 20 color "#8fd3ff" bold True

                    hbox:
                        spacing 10
                        for _key, _name, _image in BLOOD_BENCH_REAGENTS:
                            button:
                                xysize (150, 190)
                                padding (6, 8)
                                background "#1a3344"
                                hover_background "#245273"
                                insensitive_background "#141d24"
                                sensitive blood_bench_can_add(location, _key)
                                action Function(blood_bench_add, _key)
                                tooltip "Add one drop of [_name]"

                                vbox:
                                    xalign 0.5
                                    spacing 6
                                    add Transform(_image, xysize=(110, 110)) xalign 0.5
                                    text _name size 18 color "#ffffff" xalign 0.5 text_align 0.5

                    if blood_bench_drops:
                        $ _added = ",  ".join(
                            "{}. {}".format(_n + 1, BLOOD_BENCH_REAGENT_NAMES[_r])
                            for _n, _r in enumerate(blood_bench_drops)
                        )
                        text "Added: [_added]" size 18 color "#cfd8dc"
                    elif blood_bench_sampled and not _outcome:
                        text "Click a bottle to add one drop." size 18 color "#cfd8dc"
                    elif not _outcome:
                        text "Take a sample first." size 18 color "#8fa6b4"

                # ---- 3. Observation ----
                vbox:
                    xsize 400
                    spacing 12
                    text "3. OBSERVATION" size 20 color "#8fd3ff" bold True

                    frame:
                        xsize 400
                        background _result_bg
                        padding (18, 14)
                        text "[_message]" size 19 color "#ffffff" line_spacing 3

                    if _outcome == "pink":
                        # Reading window: the result is void when the bar runs out.
                        frame:
                            xsize 400
                            ysize 14
                            background "#00000066"
                            padding (0, 0)
                            add Solid("#f1c40f") xysize (400, 14) at blood_bench_countdown(BLOOD_BENCH_READ_SECONDS)

                        textbutton "Record: presumptive positive":
                            text_size 20
                            text_color "#ffffff"
                            text_hover_color "#ffffff"
                            background "#27ae60"
                            hover_background "#2ecc71"
                            padding (16, 10)
                            action Function(blood_bench_confirm)

                        timer BLOOD_BENCH_READ_SECONDS action Function(blood_bench_timeout)

                    elif _failed:
                        textbutton "Start again with a fresh swab":
                            text_size 20
                            text_color "#ffffff"
                            text_hover_color "#ffffff"
                            background "#c0792b"
                            hover_background "#e08e33"
                            padding (16, 10)
                            action Function(blood_bench_retry)

            hbox:
                xalign 0.5
                spacing 24

                if not blood_reagents_verified:
                    textbutton "Check reagents on a known sample":
                        text_size 20
                        text_color "#ffffff"
                        text_hover_color "#ffffff"
                        background "#34495e"
                        hover_background "#46627f"
                        padding (16, 10)
                        action Function(blood_bench_run_control)
                else:
                    text "Reagents checked on a known sample" size 18 color "#2ecc71" yalign 0.5

                if blood_bench_procedure_learned and not _outcome:
                    textbutton "Repeat the same procedure":
                        text_size 20
                        text_color "#ffffff"
                        text_hover_color "#ffffff"
                        background "#2d6f8f"
                        hover_background "#3a8bb3"
                        padding (16, 10)
                        action Function(blood_bench_repeat)

                textbutton "Close":
                    style "lab_close_button"
                    text_style "lab_close_button_text"
                    action Function(close_blood_test_screen)

    $ _bench_tooltip = GetTooltip()
    if _bench_tooltip:
        text "[_bench_tooltip]" size 20 color "#ffffff" xalign 0.5 yalign 0.96 outlines [(2, "#000000", 0, 0)]

screen pack_evidence_screen():
    modal True
    add Solid("#000b")
    
    frame:
        align (0.5, 0.5)
        background Frame("gui/frame.png", 10, 10)
        padding (45, 40)
        xsize 700
        
        vbox:
            spacing 25
            align (0.5, 0.5)
            
            text "Evidence Packing Station" size 30 color "#fff" bold True xalign 0.5
            
            # The bag and the evidence item
            fixed:
                xysize (350, 350)
                xalign 0.5
                
                # Draw the evidence item first (so it appears inside the bag)
                if store.held_evidence:
                    add Transform(store.held_evidence.image_name, zoom=1.5, xalign=0.5, yalign=0.5)
                
                # Draw the transparent evidence bag on top of it
                add Transform("inventory-evidence_bag", zoom=1.5, xalign=0.5, yalign=0.5)
                    
                # If sealed, draw the tamper evident tape on top of the bag's seal area (near the top)
                if store.bag_sealed:
                    add Transform("toolbox-tamper_evident_tape", zoom=0.7, xalign=0.5, yalign=0.18, yoffset=10)
            
            # Status and controls
            if not store.bag_sealed:
                vbox:
                    spacing 10
                    xalign 0.5
                    text "Bag Status: UNSEALED" color "#e74c3c" bold True xalign 0.5 size 20
                    
                    # Clickable tape button to seal it
                    imagebutton:
                        idle "toolbox-tamper_evident_tape"
                        hover "toolbox-tamper_evident_tape"
                        action SetVariable("bag_sealed", True)
                        align (0.5, 0.5)
                        at Transform(zoom=0.8)
                        tooltip "Apply Tamper Evident Tape to seal"
                    text "Click the tape to seal the bag" size 20 color "#dddddd" xalign 0.5
            else:
                vbox:
                    spacing 10
                    xalign 0.5
                    text "Bag Status: SEALED" color "#2ecc71" bold True xalign 0.5 size 20
                    text "Ready to store in evidence inventory." size 20 color "#dddddd" xalign 0.5
            
            hbox:
                spacing 40
                xalign 0.5
                yoffset 10
                
                textbutton "Finish Packing" action Function(finish_packing_evidence):
                    padding (20, 10)
                    background "#27ae60"
                    hover_background "#2ecc71"
                
                textbutton "Cancel":
                    style "lab_close_button"
                    text_style "lab_close_button_text"
                    action [Hide("pack_evidence_screen"), Show("inventory")]

