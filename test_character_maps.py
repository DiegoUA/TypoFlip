from data.character_maps import FLIP_MODE, KEYBOARD_MAPS, LAYOUT_LABELS


def test_map_entries_exist():
    assert "UKR_TO_ENG" in KEYBOARD_MAPS
    assert "ENG_TO_UKR" in KEYBOARD_MAPS
    assert len(KEYBOARD_MAPS) >= 30


def test_src_target_lengths_and_bijection():
    for mode, mapping in KEYBOARD_MAPS.items():
        src = mapping["src"]
        tgt = mapping["target"]
        assert len(src) == len(tgt), f"Lengths differ for {mode}"
        assert len(set(src)) == len(src), f"Duplicate src char in {mode}"
        assert len(set(tgt)) == len(tgt), f"Duplicate target char in {mode}"
        assert mode in LAYOUT_LABELS
        assert mode in FLIP_MODE


def test_no_russian_layouts():
    forbidden_chars = set("ыэёЫЭЁ")
    for mode, mapping in KEYBOARD_MAPS.items():
        assert "RUS" not in mode
        assert "russian" not in LAYOUT_LABELS[mode].lower()
        assert not (forbidden_chars & set(mapping["src"])), f"Forbidden char in {mode}"
        assert not (forbidden_chars & set(mapping["target"])), f"Forbidden char in {mode}"
