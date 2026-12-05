# Project on openQA Needles Tools Suite

## General behavior

Read the general description document named PROJECT_SUMMARY.md, unless already done.

The python scripts described in that summary can be found in the `project/scripts/` folder.

Before to run the named .py files, the `venv` environment present in `project/` directory should be initialized, in any console shell. However, to be able to display pictures a graphical environment shall be available.

An user could eventually opt to install and integrate those scripts in the operating system, where many other packages could be present other those in `project/requirements.txt`, so being able to run them outside this `venv`.

## General description of openQA needles framework

### openQA documentation reference links – titles:

Repositories mostly use perl code, with yaml, json, toml, ini structures, but also python or else:

1. https://open.qa/docs/ - Documentation
2. https://open.qa/docs/#needles - Needles
3. https://github.com/os-autoinst/os-autoinst-needles-opensuse - Needles for openSUSE
4. https://github.com/os-autoinst/os-autoinst.git – Backend of a test automation for operating systems
   4b) https://github.com/os-autoinst/os-autoinst/blob/master/testapi.pm#L428 - assert_screen
5. https://github.com/os-autoinst/os-autoinst-distri-opensuse – Tests distribution

### How the openQA tests needles work, at the moment:

In the openQA test framework, general documentation in link (1), while testing a SUT, that is a virtual machine's iso-image, in order to identify a status of the installation process, we often define such status by means of a screenshot picture of an application UI or a Linux shell terminal CLI, running in that particular phase, with a particular topology present at that moment, i.e. icons images, boxes, figures, lines, menu items, radio buttons, text strings, CLI prompt, command strings, output results or else.

In the actual "needles" process, a desired "status" is referred with an associated "screen_name" string and matched with the best fitting name.png + name.json having the same "screen_name" tag, from a set of pre-loaded images, saved in a github or gitlab repository of ‘needles', like link (3), that is downloaded when an openqa test is starting.

The openqa "needles" framework, shortly described in link (2), scans the pictures in the git repository and the associated json-s containing a tag name and coordinates of target areas, to match a tag in the test code. The method (4b) is the most used for that.

For the needles management, currently we need many screenshots/picture stored, variants of GUI and CLI-terminal images, each associated with a dedicated set of data references (json): new iso versions with few test differences not present yet in the repo cause mismatch and failures; then, the needles shall be 'manually' updated to add the new expected pictures.
