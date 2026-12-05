from conftest import NEEDLES_DIR

import ntag


def test_finds_needles_by_tag(capsys, monkeypatch):
    monkeypatch.chdir(NEEDLES_DIR)

    result = ntag.main(["grub-menu4"])

    output = capsys.readouterr().out
    assert result == 0
    assert "grub-menu4-agama-installer-highlighted-20241004.json" in output
    assert "grub-menu4-agama-installer-highlighted" in output


def test_show_json_prints_matching_annotation(capsys, monkeypatch):
    monkeypatch.chdir(NEEDLES_DIR)

    result = ntag.main(["-T", "grub-menu4"])

    output = capsys.readouterr().out
    assert result == 0
    assert '"tags": [' in output
    assert '"grub-menu4-agama-installer-highlighted"' in output
    assert '"xpos": 111' in output


def test_lists_images_matching_filename_regex(capsys, monkeypatch):
    monkeypatch.chdir(NEEDLES_DIR)

    result = ntag.main(["-f", "grub-menu4"])

    output = capsys.readouterr().out
    assert result == 0
    assert output.strip() == "grub-menu4-agama-installer-highlighted-20241004.png"


def test_combines_tag_and_filename_filters(capsys, monkeypatch):
    monkeypatch.chdir(NEEDLES_DIR)

    result = ntag.main(
        ["-f", "grub-menu-agama-installer-highlighted", "20241001"]
    )

    output = capsys.readouterr().out
    assert result == 0
    assert output.strip() == "grub-menu-agama-installer-highlighted-20241001.png"


def test_returns_failure_for_no_matching_needles(capsys, monkeypatch):
    monkeypatch.chdir(NEEDLES_DIR)

    result = ntag.main(["tag-that-does-not-exist"])

    assert result == 1
    assert "No matching needles found." in capsys.readouterr().err


def test_lists_matching_png_files_without_reading_annotations(capsys, monkeypatch):
    monkeypatch.chdir(NEEDLES_DIR)

    result = ntag.main(["-f", "grub-menu-agama-installer-highlighted"])

    output = capsys.readouterr().out.splitlines()
    assert result == 0
    assert "grub-menu-agama-installer-highlighted-20241001.png" in output
    assert "grub-menu-agama-installer-highlighted-20241001.tag.png" in output
