#!/usr/bin/env python3
# needle_yolo.py
# Description: Visualize openQA needle images and optionally create YOLO labels.
# Author: M.Dati
<<<<<<< HEAD
=======
# License: Apache License 2.0
>>>>>>> aa99723 (refact: add heaader decriptions in the scripts)
# Version: 2026-12-05
#
"""Description: Visualize openQA needle images and optionally create YOLO labels."""
import argparse
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import Button
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = (
    SCRIPT_DIR.parent
    if SCRIPT_DIR.parent.name == "project"
    else SCRIPT_DIR.parent / "project"
)

DEFAULT_CONFIG = Path("config/training_config.yaml")

FULL_PATH_CONFIG = PROJECT_DIR / DEFAULT_CONFIG

def load_class_map(config_path):
    """Load a class-name-to-ID mapping from a YOLO dataset configuration."""
    import yaml

    try:
        with config_path.open() as config_file:
            config = yaml.safe_load(config_file)
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid YAML in {config_path}: {error}") from error

    if not isinstance(config, dict):
        raise ValueError(f"{config_path} must contain a YAML mapping")

    names = config.get("names")
    if isinstance(names, list):
        indexed_names = enumerate(names)
    elif isinstance(names, dict):
        indexed_names = names.items()
    else:
        raise ValueError(f"{config_path} must define 'names' as a list or mapping")

    class_map = {}
    class_ids = set()
    for raw_id, name in indexed_names:
        try:
            class_id = int(raw_id)
        except (TypeError, ValueError) as error:
            raise ValueError(f"Invalid class ID in {config_path}: {raw_id!r}") from error

        if class_id < 0 or not isinstance(name, str) or not name:
            raise ValueError(f"Invalid class entry in {config_path}: {raw_id!r}: {name!r}")
        if name in class_map or class_id in class_ids:
            raise ValueError(f"Duplicate class name or ID in {config_path}: {raw_id!r}: {name!r}")

        class_map[name] = class_id
        class_ids.add(class_id)

    if not class_ids or class_ids != set(range(len(class_ids))):
        raise ValueError(f"Class IDs in {config_path} must be contiguous starting at 0")

    num_classes = config.get("nc")
    if num_classes != len(class_map):
        raise ValueError(
            f"'nc' in {config_path} is {num_classes!r}, "
            f"but 'names' defines {len(class_map)} classes"
        )

    return class_map


def load_needle_data(json_path):
    """Load needle JSON and validate fields needed for visualization and conversion."""
    try:
        with json_path.open() as json_file:
            data = json.load(json_file)
    except json.JSONDecodeError as error:
        raise ValueError(f"invalid JSON: {error}") from error

    if not isinstance(data, dict):
        raise ValueError("the JSON root must be an object")

    tags = data.get("tags")
    if not isinstance(tags, list) or not tags:
        raise ValueError("'tags' must be a non-empty array")
    if not isinstance(tags[0], str) or not tags[0].strip():
        raise ValueError("the first item in 'tags' must be a non-empty string")

    areas = data.get("area")
    if not isinstance(areas, list) or not areas:
        raise ValueError("'area' must be a non-empty array")

    required_area_fields = ("xpos", "ypos", "width", "height")
    for index, area in enumerate(areas):
        if not isinstance(area, dict):
            raise ValueError(f"'area' item {index} must be an object")

        missing_fields = [field for field in required_area_fields if field not in area]
        if missing_fields:
            raise ValueError(
                f"'area' item {index} is missing: {', '.join(missing_fields)}"
            )

        for field in required_area_fields:
            if isinstance(area[field], bool) or not isinstance(area[field], (int, float)):
                raise ValueError(f"'area' item {index} field '{field}' must be numeric")

    return data


def convert_needle_to_yolo(data, image_path, class_map):
    """Write a YOLO label file for one validated needle image."""
    with Image.open(image_path) as img:
        img_width, img_height = img.size

    tags = data["tags"]
    yolo_labels = []
    for area in data["area"]:
        name = tags[0]
        if name not in class_map:
            print(f"Warning: '{name}' not in class map, skipping")
            continue

        x = area["xpos"]
        y = area["ypos"]
        width = area["width"]
        height = area["height"]
        class_id = class_map[name]
        x_center = (x + width / 2) / img_width
        y_center = (y + height / 2) / img_height
        width_norm = width / img_width
        height_norm = height / img_height
        yolo_labels.append(
            f"{class_id} {x_center:.6f} {y_center:.6f} "
            f"{width_norm:.6f} {height_norm:.6f}"
        )
        print(f"{name}: class_id={class_id}")

    output_txt = image_path.with_suffix(".txt")
    if yolo_labels:
        output_txt.write_text("\n".join(yolo_labels) + "\n")
        print(f"YOLO label created: {output_txt}")
    else:
        print(f"No valid tags found; YOLO label not created for {image_path}.")


def display_needles(items):
    """Show inputs with Back and Next navigation."""
    if not items:
        return

    fig, ax = plt.subplots(figsize=(12, 8))
    fig.subplots_adjust(bottom=0.16)
    back_button_ax = fig.add_axes([0.66, 0.04, 0.14, 0.07])
    next_button_ax = fig.add_axes([0.82, 0.04, 0.14, 0.07])
    back_button = Button(back_button_ax, "Back")
    next_button = Button(next_button_ax, "Next")
    state = {"index": 0}

    def show_current():
        item = items[state["index"]]
        image_path = item["image_path"]
        data = item["data"]
        ax.clear()

        if image_path.is_file():
            with Image.open(image_path) as img:
                ax.imshow(img.copy())
            if data is not None:
                draw_needle_areas(ax, data)
        else:
            ax.text(
                0.5, 0.5, f"Image not found:\n{image_path}",
                ha="center", va="center", transform=ax.transAxes,
            )

        ax.set_title(
            f"{state['index'] + 1}/{len(items)}\n{image_path.name}",
            loc="center",
        )
        ax.axis("off")
        next_button.label.set_text(
            "Next" if state["index"] < len(items) - 1 else "Close"
        )
        can_go_back = state["index"] > 0
        back_button.set_active(can_go_back)
        back_button.ax.set_facecolor("0.85" if not can_go_back else "0.95")
        back_button.label.set_alpha(1 if can_go_back else 0.5)
        fig.canvas.draw_idle()

    def go_back(_event):
        if state["index"] > 0:
            state["index"] -= 1
            show_current()

    def advance(_event):
        if state["index"] < len(items) - 1:
            state["index"] += 1
            show_current()
        else:
            plt.close(fig)

    back_button.on_clicked(go_back)
    next_button.on_clicked(advance)
    show_current()
    plt.show()


def draw_needle_areas(ax, data):
    """Draw annotation areas using the same styling for display and saved images."""
    name = data["tags"][0]
    for area in data["area"]:
        x = area["xpos"]
        y = area["ypos"]
        rect = patches.Rectangle(
            (x, y),
            area["width"],
            area["height"],
            linewidth=2,
            edgecolor="red",
            facecolor="none",
        )
        ax.add_patch(rect)
        ax.text(x, y - 10, name, color="red", fontsize=10, weight="bold")


def save_tagged_image(image_path, data):
    """Save the displayed annotation at the source image's pixel dimensions."""
    output_path = image_path.with_name(f"{image_path.stem}.tag.png")
    with Image.open(image_path) as image:
        tagged_image = image.copy()
        width, height = image.size

    dpi = 100
    figure = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi)
    try:
        ax = figure.add_axes([0, 0, 1, 1])
        ax.imshow(tagged_image)
        draw_needle_areas(ax, data)
        ax.axis("off")
        figure.savefig(output_path, format="png", dpi=dpi)
    finally:
        plt.close(figure)

    print(f"Tagged image saved: {output_path}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description="Visualize one or more openQA needles and optionally create YOLO labels.",
        epilog=(
            "Examples:\n"
            "  needle_yolo.py image1.png image2.png\n"
            "  needle_yolo.py image1.png image2.png --convert\n"
            "  needle_yolo.py image1.png image2.png --display --convert\n"
            "  needle_yolo.py image1.png image2.png --print\n"
            "  needle_yolo.py image1.png image2.png --json\n"
            "  needle_yolo.py image1.png image2.png --convert classes.yaml"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "images",
        type=Path,
        nargs="*",
        help="One or more image paths; each image needs a same-name JSON file",
    )
    parser.add_argument(
        "--display",
        action="store_true",
        help=(
            "Display images (ignored with --print; default unless --convert "
            "is used alone)"
        ),
    )
    parser.add_argument(
        "--print",
        dest="print_tagged",
        action="store_true",
        help="Save each annotated image as <image_name>.tag.png without displaying it",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print annotation JSON contents",
    )
    parser.add_argument(
        "--convert",
        dest="convert_config",
        type=Path,
        nargs="?",
        const=FULL_PATH_CONFIG,
        metavar="CONFIG",
        help=(
            "Create YOLO labels without displaying; optionally provide CONFIG "
            f"(default: ../{DEFAULT_CONFIG})"
        ),
    )
    args = parser.parse_args()
    if not args.images:
        parser.print_help()
        parser.exit()

    conversion_config = args.convert_config
    should_display = not args.print_tagged and (
        args.display or conversion_config is None
    )
    items = []
    has_errors = False

    for image_path in args.images:
        json_path = image_path.with_suffix(".json")
        image_exists = image_path.is_file()
        data = None

        if not image_exists:
            print(f"Error: image file not found: {image_path}", file=sys.stderr)
            has_errors = True

        if not json_path.is_file():
            print(f"Error: annotation JSON file not found: {json_path}", file=sys.stderr)
            has_errors = True
        else:
            try:
                data = load_needle_data(json_path)
                if args.json:
                    print(f"JSON {json_path}:\n{json.dumps(data, indent=2)}\n")
            except (OSError, ValueError) as error:
                print(f"Error: invalid annotation JSON {json_path}: {error}", file=sys.stderr)
                has_errors = True

        pair_complete = image_exists and data is not None
        items.append({
            "image_path": image_path,
            "data": data,
            "pair_complete": pair_complete,
        })

        if conversion_config is not None and not pair_complete:
            print(
                f"Error: conversion skipped for {image_path}; "
                "both a valid image and annotation JSON are required.",
                file=sys.stderr,
            )
            has_errors = True

    class_map = None
    if conversion_config is not None and any(item["pair_complete"] for item in items):
        try:
            class_map = load_class_map(conversion_config)
        except (OSError, ValueError) as error:
            print(
                f"Error: cannot load class names from {conversion_config}: {error}",
                file=sys.stderr,
            )
            has_errors = True

    if class_map is not None:
        for item in items:
            if item["pair_complete"]:
                convert_needle_to_yolo(item["data"], item["image_path"], class_map)

    if args.print_tagged:
        for item in items:
            if item["pair_complete"]:
                try:
                    save_tagged_image(item["image_path"], item["data"])
                except OSError as error:
                    print(
                        f"Error: cannot save tagged image for "
                        f"{item['image_path']}: {error}",
                        file=sys.stderr,
                    )
                    has_errors = True

    if should_display:
        display_needles(items)

    if has_errors:
        sys.exit(1)
# end of file
