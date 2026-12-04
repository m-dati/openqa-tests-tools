# openQA Tests Tools Suite for needles improvements and ML

### Overview

This project provides utilities to improve the workflow for managing openQA test needles.

The tools could also assist in preparing needle data for machine learning training and facilitate discovery and analysis of needle assets.

This work is a spin-off of a parent Hackweek project: [openQA needles elaboration improvements](https://hackweek.opensuse.org/26/projects/openqa-tests-improve-elaboration-of-needles).
It has been created to point out tools elaborated during the work in the parent project, that could possibly be useful also in openQA testing activities.

### Goal

Enable efficient conversion, selection, and visualization of openQA needles pictures to support both traditional needle management and AI-driven image recognition projects.

---

### Documentation and references

- **Hackweek Project**: [openQA Tests Tools Suite for needles improvements and ML](https://hackweek.opensuse.org/26/projects/openqa-tests-tools-suite-for-needles-improvements-and-ml)

- **Repository**: [openqa-tests-tools](https://github.com/m-dati/openqa-tests-tools)

- **Project Description**: [PROJECT_SUMMARY](https://github.com/m-dati/openqa-tests-tools/blob/main/PROJECT_SUMMARY.md)

- **Setup Guide**: [setup.sh](https://github.com/m-dati/openqa-tests-tools/blob/main/setup.sh)

---

### Tools

---

#### **1. `needle_yolo.py`**

- Display Needle images and create YOLO Format annotation for AI treaining

**Purpose**:

- Display multiple needles images and/or JSON annotation files.
- Convert openQA needle JSON annotation to [YOLO](https://docs.ultralytics.com/datasets/detect) object format.

**Usage**

<pre><code>
$ needle\_yolo.py
usage: needle_yolo.py [-h] [--display] [--print] [--json] [--convert [CONFIG]] [images ...]

Visualize one or more openQA needles and optionally create YOLO labels.

positional arguments:
  images:              One or more image paths; each image needs a same-name JSON file

options:
  -h, --help          show this help message and exit
  --display           Display images (ignored with --print; default unless --convert is used alone)
  --print             Save each annotated image as <image_name>.tag.png without displaying it
  --json              Print annotation JSON contents
  --convert [CONFIG]  Create YOLO labels without displaying;
                      optionally provide CONFIG file (default: ../config/training_config.yaml)
</pre></code>

**Features**:

- Visualizes needle regions directly from JSON coordinates
- Automatic conversion to YOLO normalized format (0.0-1.0 range)
- Assumes _first_ tag in annotation list as class label (_simplified_ approach)
- Outputs bounding box information for model training

---

#### **2. `ntag.py`**

- Select & display Needles searching by tag and filename

**Purpose**: Find, select, and display openQA needles based on tag names and file naming patterns.

**Usage**:

<pre><code>
$ ntag.py
usage: ntag.py [-h] [-t | -T] [patterns ...] [-f | -F] [patterns ...]

Find needle images and JSON files by tag and filename patterns.

Arguments:
  patterns:              Tag regex, optionally followed by an image-filename regex

options:
  -h, --help            show this help message and exit
  -t, --show-tags       Print matching JSON filenames and their tags (default)
  -T, --show-json       Print matching JSON filenames and complete JSON content
  -f, --list-images     List matching PNG filenames
  -F, --display-images  Display matching images and JSON with needle_yolo.py
                        * Open the matched images in needle_yolo.py
</pre></code>

**Features**:

- **Search by tag name**: Find needles with specific tags
- **Search by filename**: Use regular expressions to match file patterns
- **List results**: Display matching needle files
- **Visual inspection**: Display selected images with annotation boxes
- **Flexible filtering**: Combine tag and filename searches

---

### Reusability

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

---

### Endnotes

These tools emerged from the need to efficiently prepare openQA needle data for AI-driven image recognition. They abstract away the complexity of format conversion and needle discovery, enabling generic users to participate in needle dataset preparation, like also AI agents, that could be addressed to use such tools for deeper analysis.

---

[ **Note**: this is the content of the web page above referred as: `Hackweek Project` ]
