# openQA Needles Tools Suite - Project Summary

## Overview

This project provides utility scripts to improve the workflow for managing openQA test needles.
The tools can also assist in preparing needle data for machine learning training and facilitate discovery and analysis of needle assets.

This work is a spin-off of a parent Hackweek project: [openQA needles elaboration improvements](https://hackweek.opensuse.org/26/projects/openqa-tests-improve-elaboration-of-needles).  
It has been created to provide the package with the tools/scripts elaborated during the work in the parent project, that could be useful also in other openQA testing activities.

The scripts have been programmed with the help of AI assistants, using Copilot in VisualCode for some functions and Claude Haiku for some documentation suggestions, then manually reworked and customized, for specific needs. Also the parent project n.1 have been also prepared with the help of Gemini and Claude Haiku assstants, for some parts of the planning.

But, on the other side, the `needle-yolo.py` script is itself for AI support, because it can be used to prepare the yolo data elaborations of needles, for next AI learning and AI image recognition, the scope of project n.1.

### Goal

Enable efficient conversion, selection, and visualization of openQA needles to support both traditional needle management and AI-driven image recognition projects.

---

## Documentation and references

- **Hackweek Project 2026**: [openQA Tests Tools Suite for needles improvements and ML](https://hackweek.opensuse.org/26/projects/openqa-tests-tools-suite-for-needles-improvements-and-ml)

- **Repository**: [openqa-tests-tools](https://github.com/m-dati/openqa-tests-tools)

- **Project Description**: [PROJECT_SUMMARY](https://github.com/m-dati/openqa-tests-tools/blob/main/PROJECT_SUMMARY.md) [you are here]

- **Setup Guide**: [setup.sh](https://github.com/m-dati/openqa-tests-tools/blob/main/project/setup.sh)

---

## Environment activation and usage

```bash
# Setup and activation
$ cd /path/to/project/root
$ rm -rf venv # exec this in case of any change to the environment, otherwise skip it.
$ setup.sh
$ source venv/bin/activate

# execution
$ A=/path/to/scripts
$ B=/path/to/images

$ python $A/needle_yolo.py [options] $B/image.png [more images]
$ python $A/ntag.py -t <tag regexp> -F <filename regexp>
```

**Tests**

To run the tests in `t/` folder run:

```
cd openqa-tests-tools/
source project/venv/bin/activate
python -m pytest -q t
```

**Additional notes**:

The .py scripts mostly run in a venv, in any console shell, unless that environment is already available in the underlying operating system. However, to be able to display the needles images, a _graphical_ environment shall be available too.

I initially experienced a `Wayland` display server warning (harmless but annoying).  
I was able to suppress it, running: `QT_QPA_PLATFORM=xcb <python script>`.

The scripts have been tested on an openSUSE TW Linux computer, but likely those could be tested on other systems too, where python is available.

---

## Tools

### 1. **needle_yolo.py**

- Display openQA Needle images - Create a corresponding YOLO Format file

**Purpose**:

- Display multiple needles images and/or JSON annotation files.
- Convert openQA needle JSON annotation to [YOLO](https://docs.ultralytics.com/datasets/detect) object format.

**Usage**

```
$ needle_yolo.py
usage: needle_yolo.py [-h] [--display] [--print] [--json] [--convert [CONFIG]] [images ...]

Visualize one or more openQA needles and optionally create YOLO labels.

positional arguments:
  images              One or more image paths; each image needs a same-name JSON file

options:
  -h, --help          show this help message and exit
  --display           Display images (ignored with --print; default unless --convert is used alone)
  --print             Save each annotated image as <image_name>.tag.png without displaying it
  --json              Print annotation JSON contents
  --convert [CONFIG]  Create YOLO labels without displaying; optionally provide CONFIG file (default:
                      ../config/training_config.yaml)

Examples:
  needle_yolo.py image1.png image2.png
  needle_yolo.py image1.png image2.png --convert
  needle_yolo.py image1.png image2.png --display --convert
  needle_yolo.py image1.png image2.png --print
  needle_yolo.py image1.png image2.png --json
  needle_yolo.py image1.png image2.png --convert ../config/classes.yaml
```

**Input**:

- PNG screenshot image, from e.g. openQA needles repository
- Expected to be present the associated JSON file with needle annotations (coordinates, tags)

**Output**:

- Visual preview of needle with bounding boxes overlaid and/or the JSON content
- Print, as alternative, the resulting image in a new \*.tag.png image
- YOLO format label file (`.txt`) with normalized bounding box coordinates, based on CONFIG file.

**Features**:

- Visualizes needle regions directly from JSON coordinates
- Automatic conversion to YOLO normalized format (0.0-1.0 range)
- Assumes _first_ tag in annotation list as class label (_simplified_ approach)
- Outputs bounding box information for model training

**Output Files**:

- `image.png` - the png image displayed on screen, by default or using `--display`.
- `image.txt` file - YOLO format annotations, using `--convert`.
- `image.tag.png` file - image with overlapping bounding boxes, using `--print`.
- `JSON data` - the JSON file content printed on terminal, using `--json`.

**Use Case**:

- Verifying needle annotations, i.e. before training
- Preparing training datasets for Phase 2-3 of _AI needle recognition project_
- Converting existing openQA needles to ML-compatible format

**Examples**:

```bash
# Visualize needle with boxes from JSON area
python needle_yolo.py path/to/image.png [--display]

# No visualization, but create a new image like the visualized one, print the corresponding JSON data
python --print --json needle_yolo.py path/to/image.png

# Create YOLO label based on CONFIG file
python needle_yolo.py path/to/image.png --convert /path/to/config.yaml
```

---

### 2. **ntag.py**

- Select & display openQA Needles searching by tag and filename

**Purpose**: Find, select, and analyze openQA needles based on tag names and file naming patterns.

**Usage**:

```
$ ntag.py
usage: ntag.py [-h] [-t | -T] [-f | -F] [patterns ...]

Find needle images and JSON files by tag and filename patterns.

positional arguments:
  patterns              Tag regex, optionally followed by an image-filename regex

options:
  -h, --help            show this help message and exit
  -t, --show-tags       Print matching JSON filenames and their tags (default)
  -T, --show-json       Print matching JSON filenames and complete JSON content
  -f, --list-images     List matching PNG filenames
  -F, --display-images  Display matching images and JSON with needle_yolo.py
                        * Open the matched images in needle_yolo.py

Run from an openQA needles directory.

Examples:
  ntag.py 'installation.*beta'
  ntag.py -t 'installation.*beta'
  ntag.py -T 'installation.*beta'
  ntag.py -t 'installation.*beta' -F 'root.*2025'
  ntag.py -f 'root.*2025'
  ntag.py -F 'root.*2025'
```

**Features**:

- **Search by tag name**: Find needles with specific tags
- **Search by filename**: Use regular expressions to match file patterns
- **List results**: Display matching needle files
- **Visual inspection**: Display selected images with annotation boxes
- **Flexible filtering**: Combine tag and filename searches

**Input**:

- Tag name or regex pattern
- Optional filename regex pattern
- Needle repository path

**Output**:

- List of files matching tags/filename regexp and json data
- Visual display of selected screensots with related area bounds

**Use Case**:

- Discovering needles for specific test phases
- Collecting training data for particular UI elements
- Analyzing needle variations across different SUT configurations
- Preparing curated datasets for specific ML models

**Examples**:

```bash
# Find needles with specific tag
python ntag.py "login_screen"

# Find by filename pattern
python ntag.py -f ".*sles.*"

# Find by both tag and filename selection
python ntag.py -t "installation" -list-images "step_.*"

# Show json data and list images
python ntag.py --show-json "error" -f

# Show json data and display selected images with matching areas
python ntag.py -T "terminal" -F
```

---

## Requirements

- Python 3.13+
- Dependencies:
  - Pillow (image handling)
  - matplotlib (visualization)
  - pyyaml
  - json

---

## Considerations

These tools are designed to be _potentially useful additions to openQA tests management_

**Benefits**:

- Reduce manual annotation effort when updating needles
- Enable quick validation of needle regions before committing
- Support data preparation for AI-enhanced needle matching
- Provide scriptable access to needle discovery and analysis

**Potential Contributions**:

- Could be integrated as optional tools in `os-autoinst-needles` or `os-autoinst` repositories
- Useful for needle maintainers and test framework developers
- Enables community-driven improvements to needle management
- Reference tools for AI agents activities

**Future Enhancements**:

- Batch processing of needle directories
- Support for additional annotation formats
- Integration with CI/CD pipelines for needle validation
- Web UI for visual needle management

---
