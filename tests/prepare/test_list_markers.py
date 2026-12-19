"""Read list structure from the installed command's EPUB, not from its working copy."""

import json
from pathlib import Path
from xml.etree import ElementTree

from tests.support.markdown_fixtures import native_ast, write_markdown
from tests.support.prepared_epub import XHTML, PreparedEpub
from tests.support.public_cli import Preparation, prepare

SEQUENCES = """# Sequences

iv. Gather *fresh* fruit.

    Keep the skins.

    - Wash it.

    - **Dry** it.

v.  Serve.

A tight pair:

- One
- Two
"""


def chapter(journey: Preparation) -> ElementTree.Element:
    book = PreparedEpub(journey.output)
    for path in book.body_documents():
        root = ElementTree.fromstring(book.member(path))
        if root.find(f".//{XHTML}li") is not None:
            return root
    raise AssertionError("No list in the published book")


def test_x4_places_only_the_first_paragraph_beside_each_list_marker(tmp_path: Path) -> None:
    source = write_markdown(tmp_path / "lists.md", SEQUENCES)
    journey = prepare(tmp_path, source)
    root = chapter(journey)

    ordered = root.find(f".//{XHTML}ol")
    assert ordered is not None
    assert (ordered.get("start"), ordered.get("type")) == ("4", "i")
    first, second = ordered.findall(f"{XHTML}li")
    assert (first.text or "").strip() == "Gather"
    assert first.findtext(f"{XHTML}em") == "fresh"
    assert first.findtext(f"{XHTML}p") == "Keep the skins."
    wash, dry = first.findall(f"{XHTML}ul/{XHTML}li")
    assert (wash.text or "").strip() == "Wash it."
    assert dry.findtext(f"{XHTML}strong") == "Dry"
    assert (second.text or "").strip() == "Serve."

    report = journey.report
    transform = next(
        entry
        for entry in report["preparation"]["transforms"]
        if entry["name"] == "list-marker-alignment"
    )
    assert transform["fired"] is True
    assert transform["activation"] == "inline_list_leads"
    assert transform["justified_by"] == "loose-list-items-break-below-the-marker"
    assert transform["device_judged"] is True
    assert transform["items"] == {"basis": "measured", "unit": "items", "value": 4}
    assert report["artifact"]["text_preservation"]["tokens"]["unexpected_missing"] == []
    assert any(
        entry["name"] == "ordered-list-numbering-loss" and entry["fired"]
        for entry in report["observations"]
    )
    retained = (journey.evidence / "canonical-document.json").read_text(encoding="utf-8")
    assert json.loads(retained)["pandoc"] == native_ast(source)


def test_complex_items_keep_their_blocks_even_beside_an_ordinary_item(tmp_path: Path) -> None:
    source = write_markdown(
        tmp_path / "mixed.md",
        """# Mixed

- > A quotation

- **Press <kbd>Enter</kbd>** now.

- Read the note.[^n]

- An example:

    ```
    literal
    ```

- Ordinary text.

[^n]: Note body.
""",
    )
    journey = prepare(tmp_path, source)
    quote, raw, note, example, simple = chapter(journey).findall(f".//{XHTML}ul/{XHTML}li")
    assert quote.findtext(f"{XHTML}blockquote/{XHTML}p") == "A quotation"
    assert raw.findtext(f"{XHTML}p/{XHTML}strong/{XHTML}kbd") == "Enter"
    assert note.find(f"{XHTML}p/{XHTML}a") is not None
    assert example.findtext(f"{XHTML}p") == "An example:"
    assert example.find(f"{XHTML}pre") is not None
    assert (simple.text or "").strip() == "Ordinary text."


def test_kindle_keeps_the_same_loose_lists_as_paragraphs(tmp_path: Path) -> None:
    source = write_markdown(tmp_path / "lists.md", SEQUENCES)
    journey = prepare(tmp_path, source, profile="kindle-ios-personal-documents")
    root = chapter(journey)
    first, second = root.findall(f".//{XHTML}ol/{XHTML}li")
    lead, continuation = first.findall(f"{XHTML}p")
    assert lead.findtext(f"{XHTML}em") == "fresh"
    assert continuation.text == "Keep the skins."
    assert first.findtext(f"{XHTML}ul/{XHTML}li/{XHTML}p") == "Wash it."
    assert second.findtext(f"{XHTML}p") == "Serve."
    assert journey.report["preparation"]["canonical_document"]["transformed"] is False
    transform = next(
        entry
        for entry in journey.report["preparation"]["transforms"]
        if entry["name"] == "list-marker-alignment"
    )
    assert transform["fired"] is False
    assert transform["justified_by"] is None
    assert transform["items"]["value"] == 0
