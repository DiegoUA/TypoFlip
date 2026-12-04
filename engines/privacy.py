import json
from pathlib import Path


def should_mask(privacy_mode: bool, revealed: bool) -> bool:
    """Return True when a text box should mask its contents."""
    return bool(privacy_mode) and not bool(revealed)


def load_privacy_mode(settings_path: Path) -> bool:
    """Load persisted privacy_mode flag from JSON; default to False."""
    try:
        data = json.loads(Path(settings_path).read_text(encoding='utf-8'))
        if isinstance(data, dict):
            return bool(data.get('privacy_mode', False))
    except Exception:
        pass
    return False


def save_privacy_mode(settings_path: Path, enabled: bool) -> None:
    """Persist only the privacy_mode boolean flag to JSON."""
    path = Path(settings_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps({'privacy_mode': bool(enabled)}),
        encoding='utf-8',
    )
