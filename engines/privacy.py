import json
from pathlib import Path


def should_mask(privacy_mode: bool, revealed: bool) -> bool:
    """Return True when a text box should mask its contents."""
    return bool(privacy_mode) and not bool(revealed)


def _read_settings(settings_path: Path) -> dict:
    try:
        data = json.loads(Path(settings_path).read_text(encoding='utf-8'))
        if isinstance(data, dict):
            return data
    except Exception:
        pass
    return {}


def _write_settings(settings_path: Path, data: dict) -> None:
    path = Path(settings_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding='utf-8')


def load_privacy_mode(settings_path: Path) -> bool:
    """Load persisted privacy_mode flag from JSON; default to False."""
    return bool(_read_settings(settings_path).get('privacy_mode', False))


def save_privacy_mode(settings_path: Path, enabled: bool) -> None:
    """Persist only the privacy_mode boolean flag (and existing layout_mode) to JSON."""
    data = _read_settings(settings_path)
    data['privacy_mode'] = bool(enabled)
    _write_settings(settings_path, data)


def load_layout_mode(settings_path: Path, valid_modes, default: str = 'UKR_TO_ENG') -> str:
    """Load persisted layout_mode if valid; otherwise return default."""
    mode = _read_settings(settings_path).get('layout_mode', default)
    return mode if mode in valid_modes else default


def save_layout_mode(settings_path: Path, mode: str) -> None:
    """Persist selected layout_mode string to JSON."""
    data = _read_settings(settings_path)
    data['layout_mode'] = str(mode)
    _write_settings(settings_path, data)
