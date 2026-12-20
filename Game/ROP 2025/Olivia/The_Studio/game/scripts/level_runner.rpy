# Running the levels from the level selector.
#
# Each sub-level (Evidence collection / Laboratory / Courtroom of a level) is a
# game of its own. The Studio's evidence collection lives in game/scripts/; the
# others were merged in from their own repos and live in game/levels/<prefix>/,
# with any names that clashed with another game renamed to <prefix>_<name>.
#
# While a merged level runs, its folder is searched first for files (so its
# image and audio paths work as they did in its own repo), and its own mouse
# cursors, narrator dialogue box and rollback setting are used. Leaving the
# level puts the hub's back.
#
# Flow: Play on the level selector -> label ls_run_level -> the level's start
# label -> the level ends with "jump ls_level_complete" (stars are recorded, then
# back to the level selector). "Skip sublevel" does the same with full marks; "Skip level" also completes the level's other sub-levels.

# Layers the merged levels need (Tutorial lab: over_screens; Courtroom: ontop, ui).
define config.layers = ['master', 'transient', 'screens', 'over_screens', 'overlay', 'ontop', 'ui']

# Shows the "Skip sublevel" and "Skip level" buttons in every level. Set to False before release.
define LS_SHOW_SKIP = True

default ls_current = None          # (level id, sub-level) being played, or None

default persistent.ls_pending = None

init python:
    # What Play runs for each (level id, sub-level). Keys:
    #   prefix:  folder in game/levels/ (None for The Studio's evidence collection)
    #   entry:   the level's start label
    #   cursors: name of the level's mouse cursor dict (None = system cursor)
    #   mouse_displayable: name of the level's drawn cursor (config.mouse_displayable)
    #   grade:   function returning the score in percent (default: 100 for finishing)
    #   intro:   a title screen shown before the level (its Play starts it)
    LS_LEVEL_RUNS = {
        ("tutorial", 1): dict(prefix="tutcs", entry="tutcs_start", cursors="TUTCS_MOUSE"),
        ("tutorial", 2): dict(prefix="tutlab", entry="tutlab_start", cursors="TUTLAB_MOUSE"),
        ("tutorial", 3): dict(prefix="tuttest", entry="tuttest_start", grade="ls_grade_tutorial_testimony"),
        ("studio", 1): dict(prefix=None, entry="start", grade="ls_grade_studio_evidence", intro="studio_main_menu"),
        ("studio", 2): dict(prefix="lab", entry="lab_start", cursors="LAB_CURSORS"),
        ("studio", 3): dict(prefix="court", entry="court_start", grade="ls_grade_courtroom"),
        # Care Home Crisis (FinalCrimeScene): only the crime scene exists.
        ("care_home", 1): dict(prefix="care", entry="care_start", grade="ls_grade_care_home",
                               mouse_displayable="CARE_MOUSE_DISPLAYABLE"),
        # The Fifth Guest (Xiaohan): one entry per scenario of its own mode menu.
        ("fifth_guest", 1): dict(prefix="fg", entry="evidence_collection_start", cursors="FG_CURSORS"),
        ("fifth_guest", 2): dict(prefix="fg", entry="standalone_lab_start", cursors="FG_CURSORS"),
        ("fifth_guest", 3): dict(prefix="fg", entry="standalone_courtroom_start", cursors="FG_CURSORS", grade="ls_grade_courtroom"),
    }

    # GRADING ------------------------------------------------------------------
    # Stars from the score: 90%+ = 3, 70%+ = 2, 40%+ = 1, below that 0.

    def ls_stars_for(percent):
        return 3 if percent >= 90 else 2 if percent >= 70 else 1 if percent >= 40 else 0

    def ls_grade_studio_evidence():
        return results_grade()[2]

    TUTTEST_MAX_SCORE = 4                  # answer_correct() can be earned 4 times

    def ls_grade_tutorial_testimony():
        return min(100, 100 * getattr(store, "total_score", 0) // TUTTEST_MAX_SCORE)

    def ls_grade_care_home():
        """The percentage on Care Home Crisis's Performance Results."""
        return care_results_grade()[2]

    def ls_grade_courtroom():
        try:
            return max(0, min(100, int(getattr(store, "score", 0))))
        except Exception:
            return 0

    # ENTERING / LEAVING A LEVEL -------------------------------------------------

    def ls_apply_cursors(mouse):
        """Swaps the mouse cursors. Ren'Py builds its cursor cache once at
        startup, so it's rebuilt here from the given config.mouse-style dict."""
        import pygame_sdl2 as pygame
        config.mouse = mouse or None
        iface = renpy.game.interface
        if iface is None:
            return
        if not mouse:
            iface.cursor_cache = None
            return
        cache, made = {}, {}
        for key, cursor_list in mouse.items():
            out = []
            for c in cursor_list:
                if c not in made:
                    fn, x, y = c
                    made[c] = pygame.mouse.ColorCursor(renpy.display.im.load_surface(fn), x, y)
                out.append(made[c])
            cache[key] = out
        if "default" not in cache and None in cache:
            cache["default"] = cache[None]
        iface.cursor_cache = cache

    def ls_apply_level_settings(key):
        """Points files, cursors and the narrator at a level (or the hub when
        the level is The Studio's evidence collection or None)."""
        run = LS_LEVEL_RUNS.get(key) if key else None
        prefix = run and run.get("prefix")
        if prefix:
            config.search_prefixes = ["levels/%s/" % prefix, "levels/%s/images/" % prefix] + LS_HUB_PREFIXES
            ls_apply_cursors(getattr(store, run.get("cursors") or "", None) or {})
            store.narrator = Character(None, screen="%s_say" % prefix)
            config.mouse_displayable = getattr(store, run.get("mouse_displayable") or "", None)
        else:
            config.search_prefixes = list(LS_HUB_PREFIXES)
            ls_apply_cursors(LS_HUB_MOUSE)
            store.narrator = LS_HUB_NARRATOR
            config.mouse_displayable = LS_HUB_MOUSE_DISPLAYABLE
        config.rollback_enabled = LS_HUB_ROLLBACK

    def ls_enter_level(key):
        store.ls_current = key
        store.default_mouse = "default"
        ls_apply_level_settings(key)

    def ls_exit_level():
        """Back to the hub's settings. Safe to call when no level is running."""
        if config.search_prefixes != LS_HUB_PREFIXES or store.ls_current is not None:
            store.ls_current = None
            ls_apply_level_settings(None)

    def ls_finish_level(percent):
        """Records the stars for the level being played and returns to the
        level selector."""
        key = store.ls_current
        if key is not None:
            record_level_stars(key[0], key[1], ls_stars_for(percent))
        ls_exit_level()
        ls_return_to_select_level()

    def ls_record_current(percent):
        key = store.ls_current
        if key is not None:
            record_level_stars(key[0], key[1], ls_stars_for(percent))

    def ls_next_sub(key):
        """The sub-level after this one in the same level, if it has a game."""
        if key is None:
            return None
        nxt = (key[0], key[1] + 1)
        return nxt if nxt in LS_LEVEL_RUNS else None

    def ls_start_next(key):
        """Ends this game and starts the given sub-level (from the main menu
        context, through before_main_menu)."""
        ls_exit_level()
        persistent.ls_pending = key
        renpy.session["ls_start_pending"] = True
        renpy.full_restart()

    def ls_return_to_select_level():
        """Ends the game and goes back to the main menu, opening the level
        selector (renpy.session survives the restart; the store doesn't)."""
        renpy.session["ls_open_select_level"] = True
        renpy.full_restart()

    def ls_skip_current():
        """Skip sublevel: finish the current sub-level with full marks."""
        ls_finish_level(100)

    def ls_skip_whole_level():
        """Skip level: finish every sub-level of the current level
        (those with a game) with full marks."""
        key = store.ls_current
        if key is not None:
            for k in range(1, len(LS_SUBLEVELS) + 1):
                if (key[0], k) in LS_LEVEL_RUNS:
                    record_level_stars(key[0], k, ls_stars_for(100))
        ls_finish_level(100)

    def ls_after_load():
        # Config isn't saved, so loading a save made inside a level re-applies it.
        ls_apply_level_settings(store.ls_current)

    config.after_load_callbacks.append(ls_after_load)

    # PLAY BUTTON ----------------------------------------------------------------

    def ls_run_key(level, sub):
        return (LS_LEVELS[level]["id"], sub)

    def ls_has_game(level, sub):
        return ls_run_key(level, sub) in LS_LEVEL_RUNS

    def ls_play_action(level, sub):
        key = ls_run_key(level, sub)
        run = LS_LEVEL_RUNS[key]
        actions = [SetField(persistent, "ls_pending", key)]
        if run.get("intro"):
            actions.append(Show(run["intro"], transition=Fade(0.5, 0.3, 0.5)))
        else:
            actions.append(Start("ls_run_level"))
        return actions


# The hub's own settings, captured once everything else has been set up.
init 999 python:
    LS_HUB_PREFIXES = list(config.search_prefixes)
    LS_HUB_MOUSE = dict(config.mouse or {})
    LS_HUB_NARRATOR = getattr(store, "narrator", None) or Character(None, kind=adv)
    LS_HUB_ROLLBACK = config.rollback_enabled
    LS_HUB_MOUSE_DISPLAYABLE = config.mouse_displayable


label ls_run_level:
    $ _ls_key = tuple(persistent.ls_pending)
    $ ls_enter_level(_ls_key)
    $ _ls_run = LS_LEVEL_RUNS[_ls_key]
    jump expression _ls_run["entry"]

# Every level ends here.
label ls_level_complete:
    $ _ls_run = LS_LEVEL_RUNS.get(ls_current, {})
    $ _ls_grade = getattr(store, _ls_run["grade"]) if _ls_run.get("grade") else (lambda: 100)
    $ ls_record_current(_ls_grade())
    $ _ls_next = ls_next_sub(ls_current)
    if _ls_next:
        menu:
            "Proceed to the next level":
                $ ls_start_next(_ls_next)
            "Back to level select":
                pass
    $ ls_exit_level()
    $ ls_return_to_select_level()

# Leaving a level without finishing it (no stars).
label ls_abort_level:
    $ ls_exit_level()
    $ ls_return_to_select_level()

# Runs in the main menu context before the main menu is shown. After a level,
# open the level selector instead (its back arrow shows the main menu).
label before_main_menu:
    $ ls_exit_level()
    if renpy.session.pop("ls_start_pending", False):
        # "Proceed to the next level": start it (or its title screen).
        $ _ls_intro = LS_LEVEL_RUNS[tuple(persistent.ls_pending)].get("intro")
        if _ls_intro:
            call screen expression _ls_intro
        $ Start("ls_run_level")()
    if renpy.session.pop("ls_open_select_level", False):
        call screen select_level
    return


# SKIP LEVEL (testing) ---------------------------------------------------------

init python:
    config.overlay_screens.append("ls_skip_overlay")

screen ls_skip_overlay():
    zorder 200
    if LS_SHOW_SKIP and ls_current is not None and not main_menu:
        hbox:
            xalign 0.0
            yalign 1.0
            xoffset 10
            yoffset -6
            spacing 8
            textbutton "Skip sublevel":
                style "ls_skip_button"
                text_style "ls_skip_button_text"
                action Function(ls_skip_current)
            textbutton "Skip level":
                style "ls_skip_button"
                text_style "ls_skip_button_text"
                action Function(ls_skip_whole_level)

style ls_skip_button:
    padding (6, 3, 6, 3)
    background "#000a"

style ls_skip_button_text:
    size 22
    color "#ffffffcc"
    hover_color "#e0453a"
