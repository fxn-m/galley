"""Read the published book as a reader would: library, contents, text and stylesheet."""

from pathlib import Path
from xml.etree import ElementTree

import pytest

from tests.support.markdown_fixtures import write_markdown
from tests.support.prepared_epub import XHTML, PreparedEpub
from tests.support.public_cli import prepare


@pytest.mark.parametrize("profile", ["x4-crosspoint", "kindle-ios-personal-documents"])
def test_reflowable_code_keeps_indentation_without_phantom_links(
    tmp_path: Path, profile: str
) -> None:
    code = (
        "for row in rows:\n    print(row.start_time, row.end_time, row.distance_in_nautical_miles)"
    )
    source = write_markdown(
        tmp_path / "export-921.md", f"# Ferry *times*\n\n```python\n{code}\n```\n"
    )
    journey = prepare(tmp_path, source, profile=profile)
    book = PreparedEpub(journey.output)
    assert book.metadata("title") == ["Ferry times"]
    assert journey.report["canonical_document"]["title_source"] == "heading"
    assert journey.report["preparation"]["images"]["cover"]["title"] == "Ferry times"
    assert book.navigation_entries() == ["Ferry times"]
    chapter = next(path for path in book.body_documents() if b"<pre" in book.member(path))
    root = ElementTree.fromstring(book.member(chapter))
    block = root.find(f".//{XHTML}pre")
    assert block is not None
    assert "".join(block.itertext()).rstrip("\n") == code
    assert block.find(f".//{XHTML}a") is None
    styles = [
        book.member(path.removeprefix("EPUB/")) for path in book.names() if path.endswith(".css")
    ]
    assert len(styles) == 1
    css = styles[0].decode()
    assert "white-space: pre-wrap" in css
    assert "max-width: 100%" in css
    assert "overflow: auto" not in css
    assert "Georgia" not in css
    assert journey.report["artifact"]["conformance"]["valid"] is True


@pytest.mark.parametrize(
    ("content", "title"),
    [
        ("---\ntitle: Library title\n---\n\n# Opening chapter", "Library title"),
        ("# Part one\n\nNotes.\n\n# Part two", "collection"),
        ("Introduction.\n\n# First trip", "collection"),
        ("# Routes[^n]\n\n[^n]: This is a footnote.", "collection"),
    ],
)
def test_only_an_unambiguous_opening_heading_can_replace_the_filename(
    tmp_path: Path, content: str, title: str
) -> None:
    source = write_markdown(tmp_path / "collection.md", content + "\n\nRead on.\n")
    journey = prepare(tmp_path, source)
    assert PreparedEpub(journey.output).metadata("title") == [title]
