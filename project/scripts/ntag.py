#!/usr/bin/env python3
# ntag.py
# Description: Find openQA needle files by tag and/or image filename.
# Author: M.Dati
# Version: 2026-12-05
#
"""Find openQA needle files by tag and/or image filename."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

VISUALIZER = Path(__file__).resolve().parent / "needle_yolo.py"

def build_parser():
    parser = argparse.ArgumentParser(
        description="Find needle images and JSON files by tag and filename patterns.",
        epilog=(
            "Examples:\n"
            "  ntag.py 'installation.*beta'\n"
            "  ntag.py -t 'installation.*beta'\n"
            "  ntag.py -T 'installation.*beta'\n"
            "  ntag.py -t 'installation.*beta' -F 'root.*2025'\n"
            "  ntag.py -f 'root.*2025'\n"
            "  ntag.py -F 'root.*2025'\n"
            "Run from an openQA needles directory. -F opens the matches in "
            f"{VISUALIZER.name}"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "patterns",
        nargs="*",
        help="Tag regex, optionally followed by an image-filename regex",
    )

    details = parser.add_mutually_exclusive_group()
    details.add_argument(
        "-t", "--show-tags", action="store_true",
        help="Print matching JSON filenames and their tags (default)",
    )
    details.add_argument(
        "-T", "--show-json", action="store_true",
        help="Print matching JSON filenames and complete JSON content",
    )

    selection = parser.add_mutually_exclusive_group()
    selection.add_argument(
        "-f", "--list-images", action="store_true",
        help="List matching PNG filenames",
    )
    selection.add_argument(
        "-F", "--display-images", action="store_true",
        help="Display matching images and JSON with needle_yolo.py",
    )
    return parser


def read_json(json_path, errors):
    try:
        with json_path.open() as json_file:
            data = json.load(json_file)
    except (OSError, json.JSONDecodeError) as error:
        print(f"Error reading {json_path}: {error}", file=sys.stderr)
        errors.append(json_path)
        return None

    if not isinstance(data, dict):
        print(f"Error reading {json_path}: JSON root must be an object", file=sys.stderr)
        errors.append(json_path)
        return None
    return data


def parse_patterns(args, parser, argv):
    patterns = args.patterns
    has_image_mode = args.list_images or args.display_images

    if has_image_mode:
        if len(patterns) > 2:
            parser.error("provide at most a tag regex and an image-filename regex")
        if len(patterns) == 2:
            return patterns[0], patterns[1]
        if len(patterns) == 1:
            selection_options = {
                "-f", "--list-images", "-F", "--display-images",
            }
            selection_index = next(
                (index for index, token in enumerate(argv) if token in selection_options),
                len(argv),
            )
            try:
                pattern_index = argv.index(patterns[0])
            except ValueError:
                pattern_index = selection_index
            if pattern_index < selection_index:
                return patterns[0], None
            return None, patterns[0]
        return None, None

    if len(patterns) > 1:
        parser.error("provide a single tag regex unless using -f or -F")
    return (patterns[0] if patterns else None), None


def compile_pattern(pattern, label, parser):
    if pattern is None:
        return None
    try:
        return re.compile(pattern)
    except re.error as error:
        parser.error(f"invalid {label} regex {pattern!r}: {error}")


def matching_entries(tag_pattern, filename_pattern, args, parser, errors):
    tag_regex = compile_pattern(tag_pattern, "tag", parser)
    filename_regex = compile_pattern(filename_pattern, "filename", parser)
    cwd = Path.cwd()
    entries = []

    if tag_regex is not None:
        for json_path in sorted(cwd.glob("*.json")):
            data = read_json(json_path, errors)
            if data is None:
                continue
            tags = data.get("tags", [])
            if not isinstance(tags, list):
                continue
            if not any(
                isinstance(tag, str) and tag_regex.search(tag)
                for tag in tags
            ):
                continue

            image_path = json_path.with_suffix(".png")
            if filename_regex and not filename_regex.search(image_path.name):
                continue
            entries.append({
                "image_path": image_path,
                "json_path": json_path,
                "data": data,
            })
        return entries

    if args.list_images or args.display_images:
        image_paths = sorted(path for path in cwd.glob("*.png") if path.is_file())
    else:
        image_paths = sorted(
            json_path.with_suffix(".png")
            for json_path in cwd.glob("*.json")
            if json_path.is_file()
        )

    for image_path in image_paths:
        if filename_regex and not filename_regex.search(image_path.name):
            continue

        json_path = image_path.with_suffix(".json")
        data = None
        if args.show_tags or args.show_json:
            if json_path.is_file():
                data = read_json(json_path, errors)
            else:
                print(f"Error: annotation JSON file not found: {json_path}", file=sys.stderr)
                errors.append(json_path)
        entries.append({
            "image_path": image_path,
            "json_path": json_path,
            "data": data,
        })
    return entries


def print_entries(entries, args):
    for entry in entries:
        image_path = entry["image_path"]
        json_path = entry["json_path"]
        data = entry["data"]

        if args.list_images and args.show_tags:
            print(image_path.name)
            print(json_path.name)
        elif args.display_images or args.list_images:
            print(image_path.name)
        else:
            print(json_path.name)

        if args.show_json and data is not None:
            print(json.dumps(data, indent=2, ensure_ascii=False))
        elif args.show_tags or not (args.display_images or args.list_images):
            tags = data.get("tags", []) if data is not None else []
            print(f"  tags: {json.dumps(tags, ensure_ascii=False)}")


def main(argv=None):
    parser = build_parser()
    argv = list(sys.argv[1:] if argv is None else argv)
    args = parser.parse_intermixed_args(argv)
    if (
        not args.patterns
        and not args.list_images
        and not args.display_images
        and not args.show_tags
        and not args.show_json
    ):
        parser.print_help()
        return 0

    if "needles" not in Path.cwd().name.lower():
        parser.error("run this command from an openQA needles directory")

    tag_pattern, filename_pattern = parse_patterns(args, parser, argv)
    errors = []
    entries = matching_entries(
        tag_pattern, filename_pattern, args, parser, errors
    )
    if not entries:
        print("No matching needles found.", file=sys.stderr)
        return 1

    print_entries(entries, args)

    if args.display_images:
        if not VISUALIZER.is_file():
            print(f"Error: image viewer not found: {VISUALIZER}", file=sys.stderr)
            return 1
        result = subprocess.run(
            [
                sys.executable,
                str(VISUALIZER),
                *(str(entry["image_path"]) for entry in entries),
                "--display",
            ],
            check=False,
        )
        if result.returncode:
            return result.returncode
        return 1 if errors else 0

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
