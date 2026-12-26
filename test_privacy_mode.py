import json

from engines.privacy import (
    load_layout_mode,
    load_privacy_mode,
    save_layout_mode,
    save_privacy_mode,
    should_mask,
)


def test_should_mask_normal_mode():
    assert should_mask(False, False) is False
    assert should_mask(False, True) is False


def test_should_mask_privacy_mode():
    assert should_mask(True, False) is True
    assert should_mask(True, True) is False


def test_privacy_mode_persistence(tmp_path):
    settings = tmp_path / 'sub' / 'settings.json'
    assert load_privacy_mode(settings) is False

    save_privacy_mode(settings, True)
    assert load_privacy_mode(settings) is True
    assert json.loads(settings.read_text(encoding='utf-8')) == {'privacy_mode': True}

    save_privacy_mode(settings, False)
    assert load_privacy_mode(settings) is False


def test_load_privacy_mode_corrupt_json(tmp_path):
    settings = tmp_path / 'settings.json'
    settings.write_text('{not valid json', encoding='utf-8')
    assert load_privacy_mode(settings) is False


def test_layout_mode_persistence(tmp_path):
    settings = tmp_path / 'settings.json'
    valid = {'UKR_TO_ENG', 'ENG_TO_UKR', 'DEU_TO_ENG'}
    assert load_layout_mode(settings, valid) == 'UKR_TO_ENG'

    save_layout_mode(settings, 'DEU_TO_ENG')
    assert load_layout_mode(settings, valid) == 'DEU_TO_ENG'

    save_layout_mode(settings, 'INVALID_MODE')
    assert load_layout_mode(settings, valid) == 'UKR_TO_ENG'
