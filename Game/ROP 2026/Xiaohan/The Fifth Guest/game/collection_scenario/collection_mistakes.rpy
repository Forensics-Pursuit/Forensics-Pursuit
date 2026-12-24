# End-of-collection review, using the shared results screens (results/results.rpy).
# Steps and clipboard spots: jsons/results.json. Mistake text: jsons/collection_mistakes.json.
# Mistakes are added with add_mistake() during play; collection_review adds the rest on leaving.

# Mistakes made at the crime scene this playthrough.
default mistake_inventory = Inventory()

# Guards the end-of-collection checks so their penalties apply once.
default collection_end_checked = False


# Clipboard thumbnails (338x223), cropped from the scene backgrounds.
image spot-study = Transform("images/Scenes/study-bg.png", crop=(141, 0, 1638, 1080), xysize=(338, 223))
image spot-splatter = Transform("images/Scenes/study-bg.png", crop=(462, 520, 560, 370), xysize=(338, 223))
image spot-lamp = Transform("images/Scenes/lamp-bg.png", crop=(282, 0, 1638, 1080), xysize=(338, 223))
image spot-fingerprint = Transform("images/Scenes/fingerprint-zoom-bg.png", crop=(907, 233, 900, 594), xysize=(338, 223))
image spot-pool = Transform("images/Scenes/blood-pool-bg.png", crop=(141, 0, 1638, 1080), xysize=(338, 223))


init python:

    # ---- Where a mistake belongs on the clipboard ----------------------------

    def collection_spot_for_location(location):
        """Spot id for a blood-test location ("lamp", "floor" or "pool")."""
        return "lamp" if location == "lamp" else "pool"

    def collection_spot_for_item(item_name):
        """Spot id for an evidence item, from its name."""
        if "(Lamp)" in item_name:
            return "lamp"
        if "(Floor)" in item_name or "(Pool)" in item_name:
            return "pool"
        if item_name.startswith("Fingerprint"):
            return "fingerprint"
        return None

    def collection_short_name(item_name):
        return LAB_EVIDENCE_SHORT_NAMES.get(item_name, item_name.lower())

    def collection_evidence_names():
        return set(item.name for item in store.evidence._inventory if item is not None)

    # ---- Rubric checks (the "check" steps in jsons/results.json) -------------

    LAMP_SWAB_NAMES = {"Swab with Blood (Lamp)", "Tube with Swab (Lamp)"}
    POOL_SWAB_NAMES = {
        "Swab with Blood (Floor)", "Swab with Blood (Pool)",
        "Tube with Swab (Floor)", "Tube with Swab (Pool)",
    }
    POOL_TUBE_NAMES = {"Tube with Swab (Floor)", "Tube with Swab (Pool)"}
    FINGERPRINT_PHOTO_NAMES = {"Fingerprint Photo", "Fingerprint Alone Photo", "Fingerprint Circled Photo"}

    def results_check_presumptive_lamp():
        return get_blood_test_positive("lamp")

    def results_check_presumptive_pool():
        return get_blood_test_positive("pool") or get_blood_test_positive("floor")

    def results_check_fingerprint_method():
        return store.fingerprint_method == "hungarian_red_water"

    def results_check_lamp_swab():
        return bool(collection_evidence_names() & LAMP_SWAB_NAMES)

    def results_check_pool_swab():
        return bool(collection_evidence_names() & POOL_SWAB_NAMES)

    def results_check_lamp_tube():
        return "Tube with Swab (Lamp)" in collection_evidence_names()

    def results_check_pool_tube():
        return bool(collection_evidence_names() & POOL_TUBE_NAMES)

    def results_check_all_sealed():
        physical = [
            item for item in store.evidence._inventory
            if item is not None and "Photo" not in item.name
        ]
        return bool(physical) and all(
            "(Packed & Sealed)" in (item.description or "") for item in physical
        )

    # ---- Mistakes judged when the player leaves ------------------------------

    COLLECTION_REQUIRED_PHOTOS = (
        ("Photo of Lamp (Far)", "study", None),
        ("Photo of Blood Splatter", "splatter", None),
        ("Photo of Lamp", "lamp", "lamp close-up"),
        ("Photo of Blood Pool", "pool", None),
    )

    def add_collection_end_mistakes():
        names = collection_evidence_names()

        for photo, spot, where in COLLECTION_REQUIRED_PHOTOS:
            if photo not in names:
                add_mistake("Missing Photograph", spot=spot, where=where)
        if not (names & FINGERPRINT_PHOTO_NAMES):
            add_mistake("Missing Photograph", spot="fingerprint")

        issues = collection_lab_transfer_issues()

        for name in issues["missing"]:
            spot = collection_spot_for_item(name)
            if name == "Tube with Swab (Lamp)" and "Swab with Blood (Lamp)" in names:
                add_mistake("Swab Not in a Tube", spot=spot)
            elif name == "Tube with Swab (Floor)" and names & {"Swab with Blood (Floor)", "Swab with Blood (Pool)"}:
                add_mistake("Swab Not in a Tube", spot=spot)
            else:
                add_mistake("Missing Evidence", spot=spot, where=collection_short_name(name))

        for name in issues["unbagged"]:
            # A loose swab is already reported above as "Swab Not in a Tube".
            if name.startswith("Swab with Blood"):
                continue
            add_mistake("Evidence Not Packaged", spot=collection_spot_for_item(name), where=collection_short_name(name))

        for name in issues["unsealed"]:
            add_mistake("Bag Not Sealed", spot=collection_spot_for_item(name), where=collection_short_name(name))

        if store.fingerprint_collected and store.fingerprint_method == "powder":
            add_mistake("Granular Powder on Metal", spot="fingerprint")
            if not store.collection_end_checked:
                store.evidence_wrong_moves += 1
                store.evidence_score = max(0, store.evidence_score - 10)

        store.collection_end_checked = True


label collection_review:
    $ add_collection_end_mistakes()

    # Pop-ups from the crime scene would sit on top of the clipboard.
    hide screen evidence_collected_notice
    hide screen deferred_lab_transition
    hide screen open_inv
    hide screen notify

    scene hallway-bg
    show nina normal1
    n "Before we head to the lab, let's look at how the evidence collection went."
    hide nina
    window hide

    # Performance Results rubric, then the Mistakes clipboard.
    call show_results

    show nina normal1
    if mistake_inventory._inventory:
        n "Keep those notes in mind. A mistake at the scene can follow the evidence all the way to court."
    else:
        n "Not a single mistake. Excellent work, [player_name]!"
    hide nina
    return
