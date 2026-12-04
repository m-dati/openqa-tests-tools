import json
import os
import subprocess
import sys

import pytest
from PIL import Image

import needle_yolo
from conftest import NEEDLES_DIR, ROOT


SCRIPT = ROOT / "project" / "scripts" / "needle_yolo.py"
CONFIG = ROOT / "project" / "config" / "training_config.yaml"
TAG = "grub-menu-agama-installer-highlighted"
VALID_STEM = f"{TAG}-20241001"


def run_script(*args):
    env = os.environ.copy()
    env["MPLBACKEND"] = "Agg"
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        check=False,
        cwd=ROOT,
        env=env,
        text=True,
    )


def test_loads_project_class_map():
    class_map = needle_yolo.load_class_map(CONFIG)

    assert class_map[TAG] == 5
    assert len(class_map) == 6


def test_loads_real_needle_annotation():
    data = needle_yolo.load_needle_data(NEEDLES_DIR / f"{VALID_STEM}.json")

    assert data["tags"][0] == TAG
    assert data["area"][0] == {
        "xpos": 96,
        "ypos": 217,
        "height": 22,
        "width": 99,
        "type": "match",
    }


@pytest.mark.parametrize(
    ("fixture_name", "message"),
    [
        ("grub-menu7-agama-installer-highlighted-20241007.json", "missing: xpos"),
        ("grub-menu8-agama-installer-highlighted-20241008.json", "non-empty array"),
    ],
)
def test_rejects_invalid_real_annotations(fixture_name, message):
    with pytest.raises(ValueError, match=message):
        needle_yolo.load_needle_data(NEEDLES_DIR / fixture_name)


def test_converts_real_annotation_to_normalized_yolo_labels(copied_needle, capsys):
    data = needle_yolo.load_needle_data(copied_needle.with_suffix(".json"))

    needle_yolo.convert_needle_to_yolo(
        data,
        copied_needle,
        {data["tags"][0]: 5},
    )

    output_path = copied_needle.with_suffix(".txt")
    assert output_path.read_text() == "5 0.142090 0.296875 0.096680 0.028646\n"
    assert f"YOLO label created: {output_path}" in capsys.readouterr().out


def test_skips_tag_missing_from_class_map(copied_needle, capsys):
    data = needle_yolo.load_needle_data(copied_needle.with_suffix(".json"))

    needle_yolo.convert_needle_to_yolo(data, copied_needle, {})

    assert not copied_needle.with_suffix(".txt").exists()
    assert "not in class map, skipping" in capsys.readouterr().out


def test_convert_cli_writes_label_file(copied_needle):
    result = run_script(copied_needle, "--convert", CONFIG)

    assert result.returncode == 0, result.stderr
    assert copied_needle.with_suffix(".txt").read_text() == (
        "5 0.142090 0.296875 0.096680 0.028646\n"
    )
    assert "YOLO label created:" in result.stdout


def test_print_cli_saves_tagged_image_at_source_dimensions(copied_needle):
    result = run_script(copied_needle, "--print")

    tagged_image = copied_needle.with_name(f"{copied_needle.stem}.tag.png")
    assert result.returncode == 0, result.stderr
    assert tagged_image.is_file()
    with Image.open(copied_needle) as source, Image.open(tagged_image) as tagged:
        assert tagged.size == source.size
        assert tagged.size == (1024, 768)


def test_json_cli_prints_annotation(copied_needle):
    result = run_script(copied_needle, "--json", "--convert", CONFIG)

    assert result.returncode == 0, result.stderr
    assert f"JSON {copied_needle.with_suffix('.json')}:" in result.stdout
    assert json.dumps(
        needle_yolo.load_needle_data(copied_needle.with_suffix(".json")),
        indent=2,
    ) in result.stdout
