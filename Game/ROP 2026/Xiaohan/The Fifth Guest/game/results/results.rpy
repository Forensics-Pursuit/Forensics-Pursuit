# End-of-level results: the Performance Results rubric (screen results_1) and the
# Mistakes clipboard (screen results_2), plus add_mistake() for recording mistakes.
#
# This file is meant to be shared between levels unchanged (it is used by both
# The Studio and FinalCrimeScene). Each level only needs:
#
#     1. jsons/results.json with:
#         - "mistakes_file": the level's mistakes json (each mistake has name,
#           image_name and description, like inventory items, and an optional
#           "category" shown above it on the Mistakes clipboard).
#         - "steps": the graded investigation steps, in order. Each step has a
#           "label" (the text shown on the rubric) and either:
#               "task": a key in the level's `tasks` dict (done when True), or
#               "evidence": an evidence item name (done when it's in the evidence inventory), or
#               "check": a function name; done when it returns True.
#           The grade is one mark per completed step.
#           Optional "category": one of ppe / documentation / examination / preservation.
#           The rubric then groups the steps under those headings (in that
#           order), and leaves out any heading with no steps.
#         - "spots": the places in the level where mistakes can happen, in the
#           order they should appear on the Mistakes clipboard. Each spot has
#           "id", "name", "image" (a 338x223 thumbnail) and "evidence" (the
#           evidence item names collected there, so missing evidence is shown on
#           the right thumbnail).
#     2. A `mistake_inventory` (an Inventory) that is emptied when a new game starts.
#     3. Calls to add_mistake("<name>", spot="<spot id>", where="<detail>") when the
#        player makes a mistake. If spot is left out, results_default_spot() is
#        used when the level defines one (e.g. the scene the player is in).
#     4. add_missing_evidence_mistakes() and then "call show_results" when the
#        level ends. It shows results_1, then results_2, with a back arrow
#        between them; Done returns "done" to the level so it can wrap up.
#
# Up to 9 spots fit on the Mistakes clipboard (3 x 3).

# True once the player has scrolled to the bottom of the rubric checklist.
# The right arrow to the Mistakes clipboard stays greyed out until then.
default results_seen_all = False

define results_font = "gui/fonts/PatrickHand-Regular.ttf"


# The little triangle in front of each mistake's category on the Mistakes
# clipboard: the rubric's heading arrow, made smaller and nudged down to sit
# in line with the capital letters.
image results_category_bullet = Transform("images/results/heading_arrow.png", zoom=0.6, yoffset=15)

init python:
    import json

    def load_results(filename):
        with renpy.file(filename) as f:
            data = json.loads(f.read().decode("utf-8"))

        data["spot_by_id"] = {spot["id"]: spot for spot in data["spots"]}
        data["evidence_spot"] = {}
        for spot in data["spots"]:
            for name in spot.get("evidence", []):
                data["evidence_spot"][name] = spot["id"]
        return data

    results_config = load_results("jsons/results.json")
    results_mistake_items = load_items(results_config["mistakes_file"])

    # Rubric category for each mistake ("category" in the mistakes json): PPE,
    # Evidence Documentation, Evidence Examination or Evidence Preservation.
    with renpy.file(results_config["mistakes_file"]) as f:
        results_mistake_categories = {m["name"]: m.get("category")
                                      for m in json.loads(f.read().decode("utf-8-sig"))}

    # RECORDING MISTAKES -------------------------------------------------------

    def add_mistake(name, spot=None, where=None):
        """Records a mistake (a name from the mistakes json) at a spot from
        results.json. The same mistake at the same spot and detail is only
        recorded once.
        """
        if spot is None and "results_default_spot" in globals():
            spot = results_default_spot()

        for mistake in mistake_inventory._inventory:
            if mistake.name == name and getattr(mistake, "spot", None) == spot and getattr(mistake, "where", None) == where:
                return # already recorded

        base = results_mistake_items[name]
        mistake = Item(base.name, base.image_name, base.description)
        mistake.spot = spot
        mistake.where = where
        mistake.category = results_mistake_categories.get(name)
        mistake_inventory.add_to_inventory(mistake)

    def collected_evidence_names():
        return set(item.name for item in evidence._inventory)

    def add_missing_evidence_mistakes():
        """Adds a "Missing Evidence" mistake for every evidence item listed under a
        spot in results.json that the player didn't collect.
        """
        collected = collected_evidence_names()
        for name, spot in results_config["evidence_spot"].items():
            if name not in collected:
                add_mistake("Missing Evidence", spot=spot, where=name)

    # GRADING -----------------------------------------------------------------

    def results_step_done(step):
        if "task" in step:
            return bool(globals().get("tasks", {}).get(step["task"]))
        if "evidence" in step:
            return step["evidence"] in collected_evidence_names()
        if "check" in step:
            return bool(globals()[step["check"]]())
        return False

    def results_steps():
        """[(label, done), ...] for every graded step."""
        return [(step["label"], results_step_done(step)) for step in results_config["steps"]]

    RESULTS_CATEGORIES = [
        ("ppe", "PPE"),
        ("documentation", "Evidence Documentation"),
        ("examination", "Evidence Examination"),
        ("preservation", "Evidence Preservation"),
    ]

    def results_rubric_rows():
        """Rows for the rubric checklist: ("header", title) for each category
        that has steps, then ("step", (label, done)) for each of its steps.
        Steps without a category are listed after the categories, and if no
        step has a category it's just the plain list of steps.
        """
        steps = [(step.get("category"), (step["label"], results_step_done(step)))
                 for step in results_config["steps"]]
        rows = []
        for key, title in RESULTS_CATEGORIES:
            in_category = [s for c, s in steps if c == key]
            if in_category:
                rows.append(("header", title))
                rows.extend(("step", s) for s in in_category)
        known = [key for key, _ in RESULTS_CATEGORIES]
        rows.extend(("step", s) for c, s in steps if c not in known)
        return rows

    # SCROLLING CHECKLIST ------------------------------------------------------
    # The rubric paper's ruled lines are evenly spaced (y 296 to 1023, 13 lines).
    # The grade sits on the top three; the checklist uses the other ten and
    # scrolls underneath the grade one line at a time, so every row always
    # sits on a ruled line.
    RESULTS_LINE_STEP = (1023 - 296) / 12.0
    RESULTS_FIRST_ROW_LINE = 478              # the 4th ruled line
    RESULTS_ROW_HEIGHT = 50                   # a row is the 50px just above its line
    RESULTS_VISIBLE_ROWS = 10
    RESULTS_LIST_TOP = RESULTS_FIRST_ROW_LINE - RESULTS_ROW_HEIGHT - 6
    RESULTS_LIST_HEIGHT = 1030 - RESULTS_LIST_TOP

    def results_row_y(i):
        """Top of checklist row i, inside the scrolling list."""
        return int(round(RESULTS_FIRST_ROW_LINE - RESULTS_ROW_HEIGHT - RESULTS_LIST_TOP + i * RESULTS_LINE_STEP))

    def results_list_height(rows):
        """Height of the scrolling list's contents, so that scrolling to the
        bottom lands exactly on a line."""
        extra = max(0, len(rows) - RESULTS_VISIBLE_ROWS)
        return RESULTS_LIST_HEIGHT + int(round(extra * RESULTS_LINE_STEP))

    def results_scroll_moved(adj, value):
        """Unlocks the Mistakes arrow once the player scrolls to the bottom."""
        if value >= adj.range - 1:
            store.results_seen_all = True
        return None

    def results_make_adjustment():
        adj = ui.adjustment(step=RESULTS_LINE_STEP, force_step=True, raw_changed=results_scroll_moved)
        # Redraw the screen on reaching the bottom, so the arrow unlocks straight away.
        adj.restart_interaction_at_limit = True
        return adj

    def results_grade_color(percent):
        """Grade colour: red under 40%, yellow 40-69%, light green 70-79%,
        green 80% and up.
        """
        if percent < 40:
            return "#c62828"
        elif percent < 70:
            return "#d4a21f"
        elif percent < 80:
            return "#7cb342"
        return "#2e7d32"

    def results_grade():
        """(marks earned, total marks, percentage rounded down)."""
        steps = results_steps()
        done = sum(1 for _, d in steps if d)
        total = len(steps)
        percent = (100 * done) // total if total else 0
        return done, total, percent

    def results_spots_with_mistakes():
        """[(spot, [mistakes]), ...] for every spot where the player made a mistake,
        in the order the spots are listed in results.json.
        """
        grouped = []
        for spot in results_config["spots"]:
            found = [m for m in mistake_inventory._inventory if getattr(m, "spot", None) == spot["id"]]
            if found:
                grouped.append((spot, found))

        # Mistakes recorded without a spot still need to be shown somewhere.
        loose = [m for m in mistake_inventory._inventory if getattr(m, "spot", None) not in results_config["spot_by_id"]]
        if loose:
            grouped.append(({"id": "other", "name": "Other", "image": Solid("#555")}, loose))
        return grouped


# RESULTS 1: PERFORMANCE RESULTS RUBRIC ----------------------------------------

screen results_1():
    modal True
    add Solid("#0009")

    # Scroll position of the checklist.
    default scroll = results_make_adjustment()

    $ done, total, percent = results_grade()
    $ rows = results_rubric_rows()

    fixed:
        xysize (735, 1080)
        xalign 0.5

        add "images/results/rubric_blank.png"

        # Grade (next to "Grade:") and percentage (inside the red circle).
        # These stay put while the checklist scrolls.
        text "[done]/[total]":
            font results_font
            size 52
            color results_grade_color(percent)
            xpos 216
            ypos 296

        text "[percent]%":
            font results_font
            size 54
            color "#a3161a"
            xcenter 619
            ycenter 382

        # Checklist: scrolls with the mouse wheel / trackpad, one ruled line at
        # a time. Each row is written on one of the paper's ruled lines.
        # (It starts 30px left of the rows to leave room for the heading arrows.)
        viewport:
            xpos 42
            ypos RESULTS_LIST_TOP
            xysize (670, RESULTS_LIST_HEIGHT)
            mousewheel True
            yadjustment scroll

            fixed:
                xysize (670, results_list_height(rows))

                for i, (kind, row) in enumerate(rows):
                    fixed:
                        xpos 30
                        ypos results_row_y(i)
                        xysize (640, RESULTS_ROW_HEIGHT)

                        if kind == "header":
                            # "▶ Evidence Examination:" heading, a little left of the steps.
                            add "images/results/heading_arrow.png" xpos -24 yalign 0.5
                            text "[row]:":
                                font results_font
                                size 40
                                bold True
                                italic True
                                color "#3b3b3b"
                                yalign 0.5

                        else:
                            $ label, step_done = row
                            if step_done:
                                add "images/results/checkbox_done.png" xpos 20 yalign 0.5
                                text "{s}[label]{/s}":
                                    font results_font
                                    size 38
                                    color "#a9a9a9"
                                    xpos 68
                                    yalign 0.5
                            else:
                                add "images/results/checkbox_empty.png" xpos 26 yalign 0.5
                                text "[label]":
                                    font results_font
                                    size 38
                                    color "#3b3b3b"
                                    xpos 68
                                    yalign 0.5

        # "..." in the bottom-right corner while there's more checklist below.
        # (Before the list is first drawn its range is 0, so it shows then too.
        # The screen refreshes on reaching / leaving the bottom.)
        if len(rows) > RESULTS_VISIBLE_ROWS and not (scroll.range and scroll.value >= scroll.range - 1):
            text "...":
                font results_font
                size 72
                color "#3b3b3b"
                xanchor 1.0
                xpos 650
                yanchor 1.0
                ypos 1034

    # Next: go to the Mistakes clipboard. Greyed out until the player has
    # scrolled to the bottom of the checklist (or it all fits on the paper).
    imagebutton:
        idle "ui/inventory-arrow-right-enabled-idle.png"
        hover "ui/inventory-arrow-right-enabled-hover.png"
        insensitive "images/results/arrow_right_disabled.png"
        sensitive (results_seen_all or len(rows) <= RESULTS_VISIBLE_ROWS)
        xalign 1.0
        yalign 1.0
        xoffset -40
        yoffset -30
        action Return()


# RESULTS 2: MISTAKES CLIPBOARD ------------------------------------------------

screen results_2():
    modal True
    add Solid("#0009")

    $ spots = results_spots_with_mistakes()

    fixed:
        xysize (1553, 1056)
        align (0.5, 0.5)

        add "images/results/mistakes_blank.png"

        if not spots:
            text "No mistakes, great work!":
                font results_font
                size 60
                color "#3b3b3b"
                xcenter 910
                ycenter 520

        # Thumbnails in a 3 x 3 grid, matching the mockup layout. Hovering one
        # outlines it in red and shows what went wrong there.
        for i, (spot, mistakes) in enumerate(spots[:9]):
            button:
                # The outline image has a 20px margin around the 338x223 thumbnail.
                xpos 364 + (i % 3) * 377 - 20
                ypos 188 + (i // 3) * 264 - 20
                xysize (378, 263)
                padding (0, 0)
                background None
                hover_background "images/results/spot_hover.png"
                tooltip (i, spot, mistakes)
                action NullAction()

                add Transform(spot["image"], xysize=(338, 223)) pos (20, 20)
                add "images/results/mistake_x.png" pos (20 + 290, 20 + 168)

    # Hover text: a note right below the hovered thumbnail (or above it if
    # there isn't room below). It may cover other thumbnails while hovering.
    $ tip = GetTooltip()
    if tip:
        $ tip_index, tip_spot, tip_mistakes = tip
        $ tip_lines = []
        for m in tip_mistakes:
            $ heading = m.name if not getattr(m, "where", None) else "{} ({})".format(m.name, m.where)
            # Category label, with the rubric's little triangle as a bullet.
            $ category = getattr(m, "category", None)
            $ tip_lines.append(("{size=-4}{color=#6b6b6b}{image=results_category_bullet} " + category.upper() + "{/color}{/size}\n" if category else "") + "{color=#b3161a}" + heading + ":{/color} " + m.description)
        # More than 3 mistakes: split into two columns with smaller text.
        $ half = (len(tip_lines) + 1) // 2
        $ tip_columns = [tip_lines] if len(tip_lines) <= 3 else [tip_lines[:half], tip_lines[half:]]
        $ tip_size = 27 if len(tip_lines) <= 3 else 23

        nearrect:
            focus "tooltip"
            prefer_top False

            # Line the note up with the thumbnail's column so it stays on the
            # clipboard: left column -> left edges, right column -> right edges.
            frame:
                xalign [0.0, 0.5, 1.0][tip_index % 3]
                yoffset 6
                background "#3a2a1e"
                padding (4, 4)

                frame:
                    background "#fffdf5"
                    padding (20, 10)

                    vbox:
                        spacing 4
                        text tip_spot["name"]:
                            font results_font
                            size 34
                            color "#3b3b3b"
                        hbox:
                            spacing 26
                            for column in tip_columns:
                                vbox:
                                    spacing 6
                                    xsize (640 if len(tip_columns) == 1 else 430)
                                    for line in column:
                                        text line:
                                            font results_font
                                            size tip_size
                                            color "#3b3b3b"
                                            substitute False

    # Back: return to the Performance Results rubric.
    imagebutton:
        idle "ui/inventory-arrow-left-enabled-idle.png"
        hover "ui/inventory-arrow-left-enabled-hover.png"
        xalign 0.0
        yalign 1.0
        xoffset 25
        yoffset -30
        action Return("back")

    # Done: close the clipboard and carry on with the level's ending.
    textbutton "Done":
        xalign 1.0
        yalign 1.0
        xoffset -50
        yoffset -30
        text_font results_font
        text_size 64
        text_color "#ffffff"
        text_hover_color "#e0453a"
        action Return("done")


# Shows the two results screens in order. The back arrow on results_2 returns
# "back", which goes round again to results_1.
label show_results:
    $ results_seen_all = False

# Coming back from the Mistakes clipboard doesn't lock the right arrow again.
label show_results_again:
    call screen results_1
    call screen results_2
    if _return == "back":
        jump show_results_again
    return
