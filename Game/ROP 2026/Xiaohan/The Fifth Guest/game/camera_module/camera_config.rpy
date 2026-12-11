## Camera Module - Configuration & State
## Adapted for The Fifth Guest (Item/Inventory evidence system)
## All-overlay architecture: no label jumps, no scene changes

init python:

    class CameraConfig(object):
        def __init__(self):
            # Camera hardware constants
            self.aperture_group = ["F5.6", "F8", "F11", "F16"]
            self.iso_group = [100, 200, 300, 400, 800]
            self.iso_to_alpha = {100: 0.2, 200: 0.4, 300: 0.6, 400: 0.8, 800: 1.0}
            self.focal_lengths = ["50mm", "105mm"]
            self.zoom_ranges = {
                "50mm": (1.0, 2.0),
                "105mm": (3.0, 4.0),
            }
            # One press of a zoom button.
            self.zoom_step = 0.1

            # Centre of the LCD window (screen fraction). Zoom pivots here.
            self.lcd_center = (0.525, 0.615)
            # Half the LCD size; evidence outside this is out of frame.
            self.lcd_half_size = (0.208, 0.266)

            # Location registry: { location_id: {"name": display_name} }
            self.locations = {}

            # Optional custom completeness scorer
            self.custom_completeness_scorer = None

            # Called after a photo is saved: on_photo_taken(location_id)
            self.on_photo_taken = None

            # Optional location -> base image fallback when aperture variants are missing
            self.location_base_images = {}

            # UI configuration
            self.font = "ConcertOne-Regular.ttf"
            self.scoring_config_path = "camera_scoring_config.json"

        def register_location(self, location_id, name, base_image=None):
            self.locations[location_id] = {"name": name}
            if base_image:
                self.location_base_images[location_id] = base_image


    class CameraState(object):
        def __init__(self):
            self.reset_viewfinder()
            self.photo_data = []
            self.photo_show_index = 0
            self.show_info_overlay = True
            self.active = False  # True when viewfinder is open

        def reset_viewfinder(self):
            self.reset_framing()
            self.aperture = 1
            self.iso_index = 1

        def reset_framing(self):
            """Widest view for a new subject. ISO and aperture carry over."""
            self.theme_x = 0.525
            self.theme_y = 0.615
            self.theme_zoom = 1.0
            self.focal_len = "50mm"

        def save_photo(self, location_id):
            self.photo_data.append({
                "location": location_id,
                "iso_index": self.iso_index,
                "aperture_index": self.aperture,
                "zoom_level": self.theme_zoom,
                "lens": self.focal_len,
                "theme_x": self.theme_x,
                "theme_y": self.theme_y,
            })


    ## ---- Core camera functions (called from screen actions) ----

    def camera_reset_equipped_tool():
        """Unequip camera/tool cursor so the viewfinder does not leave it active."""
        store.active_tool = None
        store.default_mouse = "default"

    def camera_photo_view(photo, width):
        """The viewfinder as it was for a saved photo, cropped to the LCD."""
        cc = store.camera_config
        sw, sh = config.screen_width, config.screen_height
        cx, cy = cc.lcd_center
        hw, hh = cc.lcd_half_size
        lcd = (int((cx - hw) * sw), int((cy - hh) * sh), int(2 * hw * sw), int(2 * hh * sh))

        aperture = cc.aperture_group[photo["aperture_index"]].replace("F", "")
        image = camera_get_location_image(photo["location"], aperture)
        exposure = camera_exposure_matrix(photo["location"], photo["iso_index"], photo["aperture_index"])

        scene = Fixed(
            Transform(
                image,
                xpos=photo["theme_x"], ypos=photo["theme_y"], anchor=(0.5, 0.5),
                zoom=photo["zoom_level"], matrixcolor=exposure,
            ),
            xysize=(sw, sh),
        )
        return Transform(scene, crop=lcd, zoom=float(width) / lcd[2])

    def camera_get_location_image(location_id, aperture_number):
        """Resolve aperture image, falling back to a registered base scene image."""
        primary = "camera/{}-{}.png".format(location_id, aperture_number)
        if renpy.loadable(primary):
            return primary

        cc = store.camera_config
        if cc is not None:
            base = cc.location_base_images.get(location_id)
            if base and renpy.loadable(base):
                return base

        # Last resort: avoid hard crash with a solid placeholder if nothing loads
        if renpy.loadable("gui/frame.png"):
            return "gui/frame.png"
        return primary

    def camera_set_zoom(new_zoom):
        """Zoom about the centre of the LCD, so the framed subject stays put."""
        cs = store.camera_state
        cc = store.camera_config
        cx, cy = cc.lcd_center
        old_zoom = cs.theme_zoom
        new_zoom = round(float(new_zoom), 2)

        if old_zoom > 0 and new_zoom != old_zoom:
            ratio = new_zoom / old_zoom
            cs.theme_x = cx - (cx - cs.theme_x) * ratio
            cs.theme_y = cy - (cy - cs.theme_y) * ratio

        cs.theme_zoom = new_zoom
        renpy.restart_interaction()

    def camera_zoom_step(direction):
        """Zoom in (+1) or out (-1) by one step within the current lens range."""
        cs = store.camera_state
        cc = store.camera_config
        low, high = cc.zoom_ranges[cs.focal_len]
        target = round(cs.theme_zoom + direction * cc.zoom_step, 2)

        if target > high + 0.001:
            renpy.notify("Cannot zoom in further—please switch lenses first.")
            return
        if target < low - 0.001:
            renpy.notify("Cannot zoom out further—please switch lenses first.")
            return

        camera_set_zoom(target)

    def camera_set_lens(lens):
        """Swap lens and bring the zoom into that lens's range."""
        cs = store.camera_state
        cc = store.camera_config
        low, high = cc.zoom_ranges[lens]
        cs.focal_len = lens
        camera_set_zoom(max(low, min(cs.theme_zoom, high)))

    def camera_exposure_stops(location_id, iso_index, aperture_index):
        """Stops over (+) or under (-) the location's optimal ISO and aperture."""
        import math
        cc = store.camera_config
        cfg = load_scoring_config() or {}
        optimal = cfg.get("locations", {}).get(location_id, {}).get("optimal_settings")
        if not optimal:
            return 0.0

        iso = float(cc.iso_group[iso_index])
        ref_iso = float(cc.iso_group[optimal.get("iso_index", iso_index)])
        ref_aperture = optimal.get("aperture_index", aperture_index)
        return math.log(iso / ref_iso, 2) - (aperture_index - ref_aperture)

    def camera_exposure_matrix(location_id, iso_index, aperture_index):
        """Colour matrix that darkens or blows out the picture by exposure."""
        stops = camera_exposure_stops(location_id, iso_index, aperture_index)
        gain = max(0.1, min(2.0 ** (stops * 0.75), 4.0))
        return Matrix([
            gain, 0.0, 0.0, 0.0,
            0.0, gain, 0.0, 0.0,
            0.0, 0.0, gain, 0.0,
            0.0, 0.0, 0.0, 1.0,
        ])

    def camera_open_viewfinder():
        """Open the camera viewfinder overlay. Called from toolbox/hotspots."""
        cs = store.camera_state
        cc = store.camera_config
        loc = store.current_photo_location

        if cc is None or cs is None:
            renpy.notify("Camera system is not ready.")
            return

        if not loc or loc not in cc.locations:
            renpy.notify("Click a photographic hotspot with the camera equipped first.")
            return

        camera_reset_equipped_tool()
        cs.active = True
        store.camera_hint_level = 0
        renpy.hide_screen("inventory")
        renpy.hide_screen("open_inv")
        renpy.show_screen("camera_preview_ui")
        renpy.restart_interaction()

    def camera_take_photo():
        """Save the shot and show its score. Evidence is granted on Continue."""
        cs = store.camera_state
        loc = store.current_photo_location

        # Save the photo to the album
        cs.save_photo(loc)

        if loc and loc not in store.photos_taken_locations:
            store.photos_taken_locations.append(loc)

        score_data = calculate_photo_score(cs.photo_data[-1])

        # Dev mode: every shot scores 100.
        if store.dev_mode and score_data:
            for _cat in ("composition", "exposure", "sharpness", "completeness"):
                if _cat in score_data and isinstance(score_data[_cat], dict):
                    score_data[_cat]["score"] = score_data[_cat].get("max", 0)
                    score_data[_cat]["feedback"] = "Developer mode: auto-scored."
            score_data["total"] = 100
            score_data["grade"] = "A+"
            score_data.pop("requires_retake", None)
            score_data.pop("out_of_frame", None)

        store.last_photo_score = score_data
        store.pending_photo_location = loc
        store.pending_photo_accepted = False

        # A photo that misses the evidence is never accepted.
        if score_data and score_data.get("out_of_frame"):
            score_data["acceptance_note"] = (
                "The evidence is not in this photograph, so it cannot be used. "
                "This shot stays in your album, but evidence will not be granted — please retake."
            )
            score_data["requires_retake"] = True
        # Fingerprint requires professional quality before evidence is accepted
        elif loc == "fingerprint":
            total = score_data.get("total", 0) if score_data else 0
            if total >= 90:
                store.pending_photo_accepted = True
                score_data["acceptance_note"] = (
                    "Score meets the professional standard. Continue to add this fingerprint photograph to evidence."
                )
            else:
                score_data["acceptance_note"] = (
                    "Fingerprint photographs must score at least 90 (grade A). "
                    "This shot stays in your album, but evidence will not be granted — please retake."
                )
                score_data["requires_retake"] = True
        else:
            store.pending_photo_accepted = True

        camera_reset_equipped_tool()

        cs.active = False
        renpy.hide_screen("camera_preview_ui")
        renpy.hide_screen("camera_hint_overlay")
        renpy.show_screen("photo_score_display", score_data=score_data)
        renpy.restart_interaction()

    def camera_accept_pending_photo():
        """Grant evidence for the pending shot if it was accepted."""
        cc = store.camera_config
        loc = store.pending_photo_location
        if not loc:
            return

        if not store.pending_photo_accepted:
            renpy.notify("Photo kept in album only. Retake for a higher score to collect evidence.")
            store.pending_photo_location = ""
            return

        if cc is not None and cc.on_photo_taken is not None:
            try:
                cc.on_photo_taken(loc)
            except Exception as e:
                renpy.notify("Photo saved, but evidence update failed: {}".format(e))

        store.pending_photo_location = ""
        store.pending_photo_accepted = False

    def camera_close_score():
        """Close score overlay after accepting (or declining fingerprint quality)."""
        score = store.last_photo_score or {}
        if score.get("requires_retake"):
            # Fingerprint below the threshold: no evidence.
            renpy.notify("Retake recommended — this photo was not added to evidence.")
            store.pending_photo_location = ""
            store.pending_photo_accepted = False
        else:
            camera_accept_pending_photo()

        camera_reset_equipped_tool()
        renpy.hide_screen("photo_score_display")
        if not renpy.get_screen("inventory"):
            renpy.show_screen("open_inv")
        renpy.restart_interaction()

    def camera_retake():
        """Close score overlay and reopen viewfinder without granting evidence."""
        store.pending_photo_location = ""
        store.pending_photo_accepted = False
        renpy.hide_screen("photo_score_display")
        store.camera_state.active = True
        store.camera_hint_level = 0
        camera_reset_equipped_tool()
        renpy.show_screen("camera_preview_ui")
        renpy.restart_interaction()

    def camera_close_viewfinder():
        """Close viewfinder without taking a photo."""
        store.camera_state.active = False
        camera_reset_equipped_tool()
        renpy.hide_screen("camera_preview_ui")
        renpy.hide_screen("camera_hint_overlay")
        if not renpy.get_screen("inventory"):
            renpy.show_screen("open_inv")
        renpy.restart_interaction()

    def camera_open_album():
        """Open photo album as modal overlay."""
        if store.camera_state is None:
            renpy.notify("No photos yet.")
            return
        renpy.hide_screen("inventory")
        renpy.hide_screen("inventory_info")
        renpy.show_screen("photo_album")
        renpy.restart_interaction()

    def camera_close_album():
        """Close photo album overlay."""
        renpy.hide_screen("photo_album")
        if not renpy.get_screen("inventory"):
            renpy.show_screen("open_inv")
        renpy.restart_interaction()

    def camera_open_viewer(index):
        """Open single photo viewer overlay."""
        store.camera_state.photo_show_index = index
        if index >= 0 and index < len(store.camera_state.photo_data):
            renpy.hide_screen("photo_album")
            renpy.show_screen("photo_viewer", index=index)
            renpy.restart_interaction()

    def camera_close_viewer():
        """Close photo viewer, go back to album."""
        renpy.hide_screen("photo_viewer")
        renpy.show_screen("photo_album")
        renpy.restart_interaction()

    def camera_has_photos():
        cs = store.camera_state
        return cs is not None and bool(cs.photo_data)

    def camera_get_progressive_hint():
        """Return the next progressive hint for the current viewfinder settings."""
        cfg = load_scoring_config()
        cs = store.camera_state
        cc = store.camera_config
        loc = store.current_photo_location

        if not cfg or "locations" not in cfg:
            return "Adjust ISO, aperture, lens, zoom, and framing, then take the photo."

        loc_cfg = cfg.get("locations", {}).get(loc)
        if not loc_cfg:
            return "No scoring tips are configured for this location."

        optimal = loc_cfg.get("optimal_settings", {})
        hints = []

        # 1) Lens
        want_lens = optimal.get("lens")
        if want_lens and cs.focal_len != want_lens:
            hints.append(
                "Switch to the {} lens for this subject.".format(want_lens)
            )

        # 2) ISO
        want_iso = optimal.get("iso_index")
        if want_iso is not None and cs.iso_index != want_iso:
            iso_val = cc.iso_group[want_iso] if want_iso < len(cc.iso_group) else want_iso
            hints.append("Set ISO to {} for clean exposure.".format(iso_val))

        # 3) Aperture
        want_ap = optimal.get("aperture_index")
        if want_ap is not None and cs.aperture != want_ap:
            ap_val = cc.aperture_group[want_ap] if want_ap < len(cc.aperture_group) else want_ap
            hints.append("Set aperture to {} for the right depth of field.".format(ap_val))

        # 4) Zoom
        zoom_range = optimal.get("zoom_range", [])
        zoom_opt = optimal.get("zoom_optimal")
        if zoom_range and len(zoom_range) == 2:
            if not (zoom_range[0] <= cs.theme_zoom <= zoom_range[1]):
                if zoom_opt is not None:
                    if cs.theme_zoom < zoom_opt:
                        hints.append("Zoom in closer — aim near {:.1f}x.".format(zoom_opt))
                    else:
                        hints.append("Zoom out a bit — aim near {:.1f}x.".format(zoom_opt))
                else:
                    hints.append("Adjust zoom into the recommended range.")

        # 5) Framing
        comp = optimal.get("composition", {})
        offset = camera_framing_offset(cs.theme_x, cs.theme_y, cs.theme_zoom, comp)
        if offset is not None:
            # Use where the evidence sits in the LCD.
            tol = cfg.get("tolerance_ranges", {}).get("composition", {})
            x_diff, y_diff = offset
            needs_move = (
                abs(x_diff) > tol.get("theme_x_tolerance", 0.12) * 0.5
                or abs(y_diff) > tol.get("theme_y_tolerance", 0.12) * 0.5
            )
        else:
            x_range = comp.get("theme_x_range")
            y_range = comp.get("theme_y_range")
            x_opt = comp.get("theme_x_optimal")
            y_opt = comp.get("theme_y_optimal")
            x_diff = (cs.theme_x - x_opt) if x_opt is not None else 0.0
            y_diff = (cs.theme_y - y_opt) if y_opt is not None else 0.0
            needs_move = bool(x_range and y_range) and not (
                x_range[0] <= cs.theme_x <= x_range[1]
                and y_range[0] <= cs.theme_y <= y_range[1]
            )

        if needs_move:
            # Arrow names follow the d-pad, which pans the camera.
            dirs = []
            if x_diff > 0.03:
                dirs.append("right")
            elif x_diff < -0.03:
                dirs.append("left")
            if y_diff > 0.03:
                dirs.append("down")
            elif y_diff < -0.03:
                dirs.append("up")
            if dirs:
                hints.append("Press the {} arrow to center the evidence.".format(" and ".join(dirs)))
            else:
                hints.append("Re-center the subject in the frame.")

        if not hints:
            tip = loc_cfg.get("tips", "")
            if tip:
                return "Looking good! " + tip
            return "Settings look solid — take the photo when ready."

        # Progressive: reveal one more hint each press
        level = int(getattr(store, "camera_hint_level", 0) or 0)
        shown = hints[: min(level + 1, len(hints))]
        store.camera_hint_level = min(level + 1, len(hints))
        return " | ".join(shown)

    def camera_show_hint():
        text = camera_get_progressive_hint()
        store.camera_hint_text = text
        renpy.show_screen("camera_hint_overlay", hint_text=text)
        renpy.restart_interaction()

    def camera_hide_hint():
        renpy.hide_screen("camera_hint_overlay")
        renpy.restart_interaction()


# Global defaults
default camera_config = None
default camera_state = None
default last_photo_score = None
default current_photo_location = ""
default photos_taken_locations = []
default camera_hint_text = ""
