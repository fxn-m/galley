"""The installed guide leads from the writing to an inspected, verified cover."""

import json
from pathlib import Path

from tests.skills.skill_fixtures import isolated_home
from tests.support.image_fixtures import artwork
from tests.support.markdown_fixtures import PLAIN_BOOK, write_markdown
from tests.support.public_cli import run_cli


def test_installed_guide_keeps_creative_choice_and_operational_checks(tmp_path: Path) -> None:
    target = tmp_path / "skills"
    result = run_cli(
        "skill",
        "install",
        "--target",
        str(target),
        "--json",
        environment=isolated_home(tmp_path / "home"),
    )
    assert (result.returncode, result.stderr) == (0, "")
    installed = target / "galley" / "resources" / "cover-artwork.md"
    guide = " ".join(installed.read_text().split())
    assert "writing" in guide and "preferences" in guide
    assert "self-contained SVG" in guide and "font_family" in guide
    assert "galley cover preview" in guide
    assert "Open the PNG" in guide
    assert all(view in guide for view in ("full size", "thumbnail", "reduced-level"))
    assert "--cover" in guide and "--replace-cover" in guide
    assert "--summary" in guide

    # Exercise the actual handoff: the hashes an agent is asked to compare must be
    # available without reading a second preview or unpacking an EPUB.
    svg = artwork(tmp_path)
    source = write_markdown(tmp_path / "book.md", PLAIN_BOOK)
    preview = run_cli("cover", "preview", str(svg), "-p", "x4", "--json")
    assert preview.returncode == 0, preview.stdout
    facts = json.loads(preview.stdout)
    assert Path(facts["path"]).is_file()
    book = run_cli(
        "prepare",
        str(source),
        "-p",
        "x4",
        "--ready",
        "--workspace",
        str(tmp_path / "books"),
        "--cover",
        str(svg),
        "--summary",
    )
    assert book.returncode == 0, book.stdout
    cover = json.loads(book.stdout)["cover"]
    for key in ("source_sha256", "packaged_sha256"):
        assert key in guide and facts[key] == cover[key]
    assert cover["artifact_sha256"] == cover["packaged_sha256"]
    assert cover["cover"] and cover["referenced"] and cover["messages"] == []
