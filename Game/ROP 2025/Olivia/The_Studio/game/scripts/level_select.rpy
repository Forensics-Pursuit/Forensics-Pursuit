# Level Select (test build of The Studio).
#
# Flow:
#     main_menu (Forensics Pursuit hub, same look as FinalCrimeScene's menu)
#       -> "Start" -> select_level
#       -> hover a level (it glows), click it (it stays glowing) and its three
#          sub-levels open underneath, pushing the levels below further down.
#          The list scrolls with the mouse wheel / trackpad.
#       -> click a sub-level (it glows) and the grey play button turns green
#       -> Play -> the chosen game (for now every choice opens The Studio:
#          studio_main_menu in screens.rpy -> "Play" -> label start)
#
# Images are in images/level_select/ at the mockups' full size (3420x2214
# screen). They're scaled to the full 1080 height and centred, with black bars
# at the sides (the mockup's edges are black, so the bars blend in). All
# positions below are in full-size mockup pixels.
#
# The designs these were cut from, and the script that made them, are in
# "UI Assets/UI Elements/Level Select/".
#
# To replace a placeholder image, save the new one over the file with the same
# name (same size for level_* and sub_* images; titles are centred and pictures
# are fitted into the frame, so those can be any size).

init python:
    LS_DIR = "images/level_select/"
    LS_SCALE = 1080.0 / 2214.0
    LS_XOFFSET = int(round((1920 - 3420 * LS_SCALE) / 2))

    def ls_s(v):
        """A full-size length in screen pixels."""
        return int(round(v * LS_SCALE))

    def ls_image(name):
        """A level select image, scaled to the screen."""
        return Transform(LS_DIR + name + ".png", zoom=LS_SCALE)

    def ls_pos(x, y):
        """Screen position of a full-size point on the mockup."""
        return (LS_XOFFSET + ls_s(x), ls_s(y))

    # LEVELS -------------------------------------------------------------------
    # Each level uses level_<art>_idle / _glow / _locked for its box (art is
    # the level's number unless set), and on the right info_title_<number>
    # (or "title"), a picture, and (optionally) a description image.
    #
    # placeholder: a level that isn't in the game yet. It always shows the
    # plain level_locked.png tab and can't be opened.

    LS_LEVELS = [
        {"id": "tutorial",    "number": 1, "picture": "info_picture_empty", "desc": None},
        {"id": "studio",      "number": 2, "picture": "info_picture_2",     "desc": "info_desc_2"},
        # FinalCrimeScene: a crime scene only, so just sub-level 1 has a game.
        {"id": "care_home",   "number": 3, "picture": "info_picture_3",     "desc": None},
        {"id": "fifth_guest", "number": 4, "picture": "info_picture_4",     "desc": "info_desc_4"},
        # Purnima's level: placeholder until it's in the repo.
        {"id": "purnima",     "number": 5, "picture": "info_picture_empty", "desc": None,
         "placeholder": True},
    ]

    def ls_art(level):
        """The name used in this level's level_<art>_* box images."""
        return str(level.get("art") or level["number"])

    # Every level has the same three sub-levels (images sub_1 .. sub_3).
    LS_SUBLEVELS = ["Evidence collection", "Laboratory", "Courtroom"]

    # What Play runs for each sub-level is in level_runner.rpy (LS_LEVEL_RUNS).

    # LAYOUT (full-size pixels) -----------------------------------------------

    # The scrolling list area, just inside the left panel's outline.
    LS_LIST = (90, 325, 2220, 1755)          # x, y, width, height

    LS_BOX_X = 136                            # left edge of a level box
    LS_BOX_SIZE = (2137, 359)
    LS_BOX_MARGIN = 12                        # level_* images have this much room for the glow border
    LS_FIRST_BOX_Y = 388
    LS_BOX_GAP = 56                           # between two closed levels

    LS_SUB_X = 344                            # left edge of a sub-level row
    LS_SUB_HEIGHT = 140
    LS_SUB_MARGIN = 7                         # sub_* images have this much room for the glow border
    LS_SUB_FIRST_GAP = 44                     # level box -> first row
    LS_SUB_STEP = 158                         # row to row
    LS_SUB_LAST_GAP = 42                      # last row -> next level box

    LS_TREE_X = 256                           # the line joining the rows to their level
    LS_TREE_WIDTH = 3
    LS_TREE_BRANCH_Y = 61                     # branch height inside a row
    LS_TREE_COLOR = "#048fa5"

    LS_BOTTOM_PAD = 88                        # space under the last level

    # Right-hand info panel.
    LS_TITLE_CENTER = (2830, 536)
    LS_PICTURE = (2365, 660, 933, 505)
    LS_DESC_POS = (2330, 1215)
    LS_PLAY = (2443, 1804)

    def ls_layout(selected):
        """Positions in the list for the current selection, in full-size
        pixels relative to the top of the list area:
            ([box y for each level], [row y for each sub-level], content height)
        Row positions are only given for the selected level.
        """
        boxes, rows = [], []
        y = LS_FIRST_BOX_Y - LS_LIST[1]
        for i in range(len(LS_LEVELS)):
            if i > 0:
                y += LS_SUB_LAST_GAP if i - 1 == selected else LS_BOX_GAP
            boxes.append(y)
            y += LS_BOX_SIZE[1]
            if i == selected:
                y += LS_SUB_FIRST_GAP
                for k in range(len(LS_SUBLEVELS)):
                    rows.append(y + k * LS_SUB_STEP)
                y = rows[-1] + LS_SUB_HEIGHT
        # y is now the bottom of the last box or row.
        return boxes, rows, max(y + LS_BOTTOM_PAD, LS_LIST[3])

    def ls_scroll_into_view(adj, selected):
        """Scrolls the list so the selected level and all its sub-levels are
        visible (or, when nothing is selected, just keeps it in range)."""
        if selected is None:
            adj.change(adj.value)
            return
        boxes, rows, _ = ls_layout(selected)
        top = ls_s(boxes[selected] - LS_BOX_MARGIN)
        bottom = ls_s(rows[-1] + LS_SUB_HEIGHT + LS_SUB_MARGIN + 20)
        view = ls_s(LS_LIST[3])
        target = adj.value
        if bottom - target > view:
            target = bottom - view
        if top < target:
            target = top
        adj.change(target)

    # DIFFICULTY ---------------------------------------------------------------
    # The toggle at the top right. difficulty_<name>.png is the label plus the
    # three circles with that one filled in; all three are lined up by their
    # right edge, so the circles are always in the same place.
    # difficulty_hover.png has a translucent filled circle in each slot; only
    # the hovered slot is cut out and drawn over the toggle.

    LS_DIFFICULTIES = ["easy", "medium", "hard"]
    # The game's header is shorter than the mockup's (its line is at y 109, not
    # 133), so the toggle is scaled down to keep the mockup's spacing from it.
    LS_DIFFICULTY_ZOOM = 109.0 / 133.0
    LS_DIFFICULTY_RIGHT = 3341                # right edge of the toggle images
    LS_DIFFICULTY_Y = 16
    LS_DIFFICULTY_HEIGHT = 95
    LS_DIFFICULTY_HOVER_WIDTH = 425           # width of difficulty_hover.png
    # Left/right edge of each circle inside difficulty_hover.png.
    LS_DIFFICULTY_CIRCLES = [(176, 252), (252, 326), (326, 402)]

    def ls_difficulty():
        return persistent.ls_difficulty or "easy"

    def ls_set_difficulty(name):
        persistent.ls_difficulty = name
        renpy.save_persistent()

    def ls_difficulty_circle_pos(k):
        """Screen position of circle k's hover cut-out."""
        z = LS_DIFFICULTY_ZOOM
        left = LS_DIFFICULTY_RIGHT - (LS_DIFFICULTY_HOVER_WIDTH - LS_DIFFICULTY_CIRCLES[k][0]) * z
        return ls_pos(left, LS_DIFFICULTY_Y)

    def ls_difficulty_image(name):
        return Transform(LS_DIR + "difficulty_" + name + ".png", zoom=LS_SCALE * LS_DIFFICULTY_ZOOM)

    def ls_difficulty_circle_image(k):
        x0, x1 = LS_DIFFICULTY_CIRCLES[k]
        return Transform(Crop((x0, 0, x1 - x0, LS_DIFFICULTY_HEIGHT), LS_DIFFICULTY_HOVER_IMAGE), zoom=LS_SCALE * LS_DIFFICULTY_ZOOM)

    LS_DIFFICULTY_HOVER_IMAGE = LS_DIR + "difficulty_hover.png"

    # STARS --------------------------------------------------------------------
    # Each sub-level's best star count (0-3) for each difficulty, saved in
    # persistent data so it stays after quitting the game:
    #     persistent.level_stars_by_difficulty = {"easy": {"studio/1": 3, ...}, ...}
    # A level's stars are the lowest of its three sub-levels, shown once all
    # three have been finished on the current difficulty.

    LS_STAR_STEP = 135                # distance between stars on a level box
    LS_STAR_OFFSET = (927, 46)        # first star, from a level box's top-left
    LS_SUB_STAR_ZOOM = 0.55           # stars on a sub-level row are smaller
    LS_SUB_STAR_STEP = 78
    LS_SUB_STAR_OFFSET = (1500, 30)   # first star, from a sub-level row's top-left

    def ls_sub_stars(level, sub, difficulty=None):
        """Best stars for a sub-level on a difficulty (the current one by
        default), or None if it hasn't been finished on it."""
        table = persistent.level_stars_by_difficulty or {}
        return table.get(difficulty or ls_difficulty(), {}).get("%s/%d" % (level, sub))

    def ls_stars(level, difficulty=None):
        """A level's stars: the lowest of its sub-levels that have a game, or
        None until all of them have been finished."""
        stars = [ls_sub_stars(level, k, difficulty) for k in range(1, len(LS_SUBLEVELS) + 1)
                 if (level, k) in LS_LEVEL_RUNS]
        if any(x is None for x in stars):
            return None
        return min(stars)

    def record_level_stars(level, sub, stars):
        """Saves a finished sub-level's stars for the current difficulty,
        keeping the player's best result."""
        if persistent.level_stars_by_difficulty is None:
            persistent.level_stars_by_difficulty = {}
        table = persistent.level_stars_by_difficulty.setdefault(ls_difficulty(), {})
        key = "%s/%d" % (level, sub)
        best = table.get(key)
        if best is None or stars > best:
            table[key] = stars
        renpy.save_persistent()

    def ls_clear_stars():
        """Forgets every level's stars on every difficulty (as if no level had
        been finished), which also locks every level after the Tutorial."""
        persistent.level_stars_by_difficulty = {}
        renpy.save_persistent()

    # LOCKED LEVELS --------------------------------------------------------------
    # The first level (Tutorial) is always open. Each later one opens once
    # every sub-level of the level before it has been finished with at least
    # 1 star, on any difficulty. A locked level shows level_<number>_locked.png if there is
    # one, otherwise the plain level_locked.png, and can't be clicked.

    LS_LOCKED_MARGIN = 11                     # level_*_locked images' border room

    def ls_best_sub_stars(level, sub):
        """Best stars for a sub-level on any difficulty, or None if it has
        never been finished."""
        found = [ls_sub_stars(level, sub, d) for d in LS_DIFFICULTIES]
        found = [x for x in found if x is not None]
        return max(found) if found else None

    def ls_unlocked(i):
        """Unlocks are global (any difficulty): a level opens once every
        sub-level of the level before it that has a game has at least 1 star.
        Placeholder levels never open."""
        if LS_LEVELS[i].get("placeholder"):
            return False
        if i == 0:
            return True
        prev = LS_LEVELS[i - 1]["id"]
        return all((ls_best_sub_stars(prev, k) or 0) >= 1 for k in range(1, len(LS_SUBLEVELS) + 1)
                   if (prev, k) in LS_LEVEL_RUNS)

    def ls_sub_unlocked(level, sub):
        """Within an unlocked level, sub-level 1 is open and each later one
        opens once the one before it has been completed (any difficulty)."""
        if sub == 1:
            return True
        return ls_best_sub_stars(LS_LEVELS[level]["id"], sub - 1) is not None

    def ls_locked_image(level):
        name = "level_%s_locked" % ls_art(level)
        if not level.get("placeholder") and renpy.loadable(LS_DIR + name + ".png"):
            return ls_image(name)
        return ls_image("level_locked")

default persistent.ls_difficulty = "easy"
default persistent.level_stars_by_difficulty = {}


# HUB MAIN MENU ----------------------------------------------------------------
# Same as FinalCrimeScene's main menu, except Start opens the level selector.

screen main_menu():
    tag menu

    on "show" action Function(ls_exit_level)

    add "gui/hub_main_menu.png"

    frame:
        style "hub_menu_frame"

    use hub_navigation


screen hub_navigation():
    vbox:
        style_prefix "hub_navigation"

        xpos gui.navigation_xpos
        yalign 0.5

        spacing 6

        textbutton _("Start") action ShowMenu("select_level")

        textbutton _("Load") action ShowMenu("load")

        textbutton _("Preferences") action ShowMenu("preferences")

        textbutton _("About") action ShowMenu("about")

        if renpy.variant("pc") or (renpy.variant("web") and not renpy.variant("mobile")):
            textbutton _("Help") action ShowMenu("help")

        if renpy.variant("pc"):
            textbutton _("Quit") action Quit(confirm=False)


style hub_menu_frame is empty
style hub_menu_frame:
    xsize 420
    yfill True
    background "gui/overlay/hub_main_menu_overlay.png"

# FinalCrimeScene's colours (The Studio's own gui.rpy uses white / yellow).
style hub_navigation_button is gui_button
style hub_navigation_button_text is gui_button_text

style hub_navigation_button:
    size_group "hub_navigation"
    properties gui.button_properties("navigation_button")

style hub_navigation_button_text:
    properties gui.text_properties("navigation_button")
    idle_color "#888888"
    hover_color "#66c1e0"
    selected_color "#ffffff"
    insensitive_color "#8888887f"


# LEVEL SELECT -----------------------------------------------------------------

screen select_level():
    tag menu

    on "show" action Function(ls_exit_level)

    # Index in LS_LEVELS of the open level, or None.
    default selected = None
    # The chosen sub-level (1-3), or None. Play is green only when this is set.
    default selected_sub = None
    # Scroll position of the level list.
    default list_adj = ui.adjustment()
    # Set when a level is opened or closed, so the list scrolls to show it
    # once it has been redrawn at its new length.
    default scroll_pending = False

    $ boxes, rows, content_height = ls_layout(selected)

    add Solid("#000")
    add ls_image("background") xpos LS_XOFFSET

    # LEFT: LEVEL LIST ---------------------------------------------------------

    viewport:
        pos ls_pos(LS_LIST[0], LS_LIST[1])
        xysize (ls_s(LS_LIST[2]), ls_s(LS_LIST[3]))
        mousewheel True
        yadjustment list_adj

        fixed:
            xysize (ls_s(LS_LIST[2]), ls_s(content_height))

            # Lines joining the sub-levels to their level (drawn first, so the
            # rows sit on top of the branch ends).
            if selected is not None:
                $ tree_top = boxes[selected] + LS_BOX_SIZE[1]
                $ tree_x = LS_TREE_X - LS_LIST[0]
                add Solid(LS_TREE_COLOR):
                    pos (ls_s(tree_x), ls_s(tree_top))
                    xysize (max(2, ls_s(LS_TREE_WIDTH)), ls_s(rows[-1] + LS_TREE_BRANCH_Y + LS_TREE_WIDTH - tree_top))
                for row_y in rows:
                    add Solid(LS_TREE_COLOR):
                        pos (ls_s(tree_x), ls_s(row_y + LS_TREE_BRANCH_Y))
                        xysize (ls_s(LS_SUB_X - LS_TREE_X + 2), max(2, ls_s(LS_TREE_WIDTH)))

            for i, level in enumerate(LS_LEVELS):
                $ n = ls_art(level)

                # Locked: a plain image (no hover, no click).
                if not ls_unlocked(i):
                    add ls_locked_image(level):
                        pos (ls_s(LS_BOX_X - LS_LOCKED_MARGIN - LS_LIST[0]), ls_s(boxes[i] - LS_LOCKED_MARGIN))
                else:
                    # Level box: glows on hover, and stays glowing while open.
                    # Clicking the open level closes it again.
                    imagebutton:
                        pos (ls_s(LS_BOX_X - LS_BOX_MARGIN - LS_LIST[0]), ls_s(boxes[i] - LS_BOX_MARGIN))
                        idle ls_image("level_%s_idle" % n)
                        hover ls_image("level_%s_glow" % n)
                        selected_idle ls_image("level_%s_glow" % n)
                        selected_hover ls_image("level_%s_glow" % n)
                        selected (selected == i)
                        action [
                            SetScreenVariable("selected", None if selected == i else i),
                            SetScreenVariable("selected_sub", None),
                            SetScreenVariable("scroll_pending", True),
                        ]

                    # Stars, once the level has been finished at least once.
                    $ stars = ls_stars(level["id"])
                    if stars is not None:
                        $ star_x = LS_BOX_X + LS_STAR_OFFSET[0] - LS_LIST[0]
                        $ star_y = boxes[i] + LS_STAR_OFFSET[1]
                        for s in range(3):
                            add ls_image("star_filled" if s < stars else "star_empty"):
                                pos (ls_s(star_x + s * LS_STAR_STEP), ls_s(star_y))

            # Sub-levels of the open level: glow on hover, stay glowing when chosen.
            for k, row_y in enumerate(rows, 1):
                if not ls_sub_unlocked(selected, k):
                    # Locked sub-level: dimmed, with no hover and no click.
                    add ls_image("sub_%d_idle" % k):
                        pos (ls_s(LS_SUB_X - LS_SUB_MARGIN - LS_LIST[0]), ls_s(row_y - LS_SUB_MARGIN))
                        alpha 0.35
                else:
                    imagebutton:
                        pos (ls_s(LS_SUB_X - LS_SUB_MARGIN - LS_LIST[0]), ls_s(row_y - LS_SUB_MARGIN))
                        idle ls_image("sub_%d_idle" % k)
                        hover ls_image("sub_%d_glow" % k)
                        selected_idle ls_image("sub_%d_glow" % k)
                        selected_hover ls_image("sub_%d_glow" % k)
                        selected (selected_sub == k)
                        action SetScreenVariable("selected_sub", None if selected_sub == k else k)

                    # Stars for the sub-level, once it has been finished.
                    $ sub_stars = ls_sub_stars(LS_LEVELS[selected]["id"], k)
                    if sub_stars is not None:
                        for s in range(3):
                            add Transform(LS_DIR + ("star_filled" if s < sub_stars else "star_empty") + ".png", zoom=LS_SCALE * LS_SUB_STAR_ZOOM):
                                pos (ls_s(LS_SUB_X + LS_SUB_STAR_OFFSET[0] + s * LS_SUB_STAR_STEP - LS_LIST[0]), ls_s(row_y + LS_SUB_STAR_OFFSET[1]))

    if scroll_pending:
        timer 0.02 action [
            Function(ls_scroll_into_view, list_adj, selected),
            SetScreenVariable("scroll_pending", False),
        ]

    # RIGHT: INFO PANEL --------------------------------------------------------

    if selected is None:
        $ title_image = "info_title_none"
        $ picture_image = "info_picture_empty"
        $ desc_image = None
    else:
        $ title_image = LS_LEVELS[selected].get("title") or "info_title_%d" % LS_LEVELS[selected]["number"]
        $ picture_image = LS_LEVELS[selected]["picture"]
        $ desc_image = LS_LEVELS[selected]["desc"]

    add ls_image(title_image):
        xanchor 0.5
        yanchor 0.5
        pos ls_pos(*LS_TITLE_CENTER)

    add Transform(LS_DIR + picture_image + ".png", xysize=(ls_s(LS_PICTURE[2]), ls_s(LS_PICTURE[3])), fit="contain"):
        pos ls_pos(LS_PICTURE[0], LS_PICTURE[1])

    if desc_image:
        add ls_image(desc_image) pos ls_pos(*LS_DESC_POS)

    # Play: grey until a sub-level is chosen, then green (whiter on hover).
    if selected is not None and selected_sub is not None and ls_has_game(selected, selected_sub):
        imagebutton:
            pos ls_pos(*LS_PLAY)
            idle ls_image("play_green")
            hover ls_image("play_green_hover")
            action ls_play_action(selected, selected_sub)
    else:
        add ls_image("play_grey") pos ls_pos(*LS_PLAY)

    # Back arrow (bottom right): returns to the hub menu.
    imagebutton:
        auto "back_button_%s.png"
        at Transform(zoom=0.2)
        xpos 1810
        ypos 965
        action Show("main_menu", transition=Dissolve(0.3))

    # DIFFICULTY TOGGLE (top right) ---------------------------------------------
    # The filled circle shows the current difficulty. Hovering another circle
    # fills it in grey; clicking it switches the difficulty (the label and the
    # white circle change), which also changes which stars and locks are shown.

    $ current_difficulty = ls_difficulty()
    add ls_difficulty_image(current_difficulty):
        xanchor 1.0
        pos ls_pos(LS_DIFFICULTY_RIGHT, LS_DIFFICULTY_Y)

    for k, name in enumerate(LS_DIFFICULTIES):
        if name != current_difficulty:
            button:
                pos ls_difficulty_circle_pos(k)
                xysize (ls_s((LS_DIFFICULTY_CIRCLES[k][1] - LS_DIFFICULTY_CIRCLES[k][0]) * LS_DIFFICULTY_ZOOM), ls_s(LS_DIFFICULTY_HEIGHT * LS_DIFFICULTY_ZOOM))
                padding (0, 0)
                background None
                hover_background ls_difficulty_circle_image(k)
                # Unlocks are shared by all difficulties, so whatever is open stays open.
                action Function(ls_set_difficulty, name)

    # Esc / right-click also goes back to the hub menu.
    key "game_menu" action Show("main_menu", transition=Dissolve(0.3))

    # Testing only (when run from the Ren'Py launcher): Shift+R clears the
    # saved stars, so they disappear until a level is finished again.
    if config.developer:
        key "shift_K_r" action Confirm("Clear the saved stars for every level?", Function(ls_clear_stars))
