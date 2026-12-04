import shutil
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
NEEDLES_DIR = ROOT / "test_data" / "needles"
SCRIPTS_DIR = ROOT / "project" / "scripts"

sys.path.insert(0, str(SCRIPTS_DIR))


@pytest.fixture
def copied_needle(tmp_path):
    """Provide an isolated copy of a valid image/annotation pair."""
    source_stem = "grub-menu-agama-installer-highlighted-20241001"
    work_dir = tmp_path / "needles"
    work_dir.mkdir()

    image_path = work_dir / f"{source_stem}.png"
    json_path = work_dir / f"{source_stem}.json"
    shutil.copy2(NEEDLES_DIR / image_path.name, image_path)
    shutil.copy2(NEEDLES_DIR / json_path.name, json_path)
    return image_path
