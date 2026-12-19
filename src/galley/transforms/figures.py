"""Avoid printing placeholder alt text and captions already present in the prose.

Pandoc turns a standalone Markdown image into a figure with its alt text copied into a
visible caption. `aria-hidden` prevents double reading by assistive technology, not display.
Keep the alt attribute and the figure itself; empty only the redundant caption.
"""

from dataclasses import dataclass
from typing import cast
from urllib.parse import unquote

from galley.document.baseline import block_segments, inline_text
from galley.json_reading import mapping, sequence, text
from galley.report.quantities import quantity

DUPLICATE_CAPTIONS = "duplicate-caption-suppression"
CAPTION_NOTE = (
    "Suppress captions copied from alt text when the following paragraph repeats them, "
    "or when the only text is a generic image label or the image's own filename. "
    "The alt attribute is unchanged."
)
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif")


@dataclass(frozen=True)
class Captions:
    ast: dict[str, object]
    suppressed: list[str]

    @property
    def fired(self) -> bool:
        return bool(self.suppressed)


def suppress_derived_captions(ast: dict[str, object]) -> Captions:
    """Match siblings within their own container, including nested figures, in one walk."""

    suppressed: list[str] = []

    def visit(value: object) -> object:
        if isinstance(value, list):
            items = cast(list[object], value)
            changed: list[object] | None = None
            for index, item in enumerate(items):
                if mapping(item).get("t") == "Figure":
                    following = items[index + 1] if index + 1 < len(items) else None
                    replacement = figure(mapping(item), following)
                else:
                    replacement = visit(item)
                if replacement is not item:
                    if changed is None:
                        changed = items.copy()
                    changed[index] = replacement
            return items if changed is None else changed
        if isinstance(value, dict):
            node = cast(dict[str, object], value)
            if "t" in node:
                content = node.get("c")
                revised = visit(content)
                return node if revised is content else {**node, "c": revised}
            return {key: visit(item) for key, item in node.items()}
        return value

    def figure(node: dict[str, object], following: object) -> object:
        content = sequence(node.get("c"))
        if len(content) != 3:
            return node
        attrs, caption, body = content
        label = _redundant(caption, body, following)
        if label:
            suppressed.append(label)
            empty: list[object] = [None, []]
            return {**node, "c": [attrs, empty, visit(body)]}
        return visit(node)

    rebuilt = mapping(visit(ast))
    return Captions(rebuilt if suppressed else ast, sorted(suppressed))


def _only_inline(blocks: object, kind: str) -> dict[str, object]:
    items = sequence(blocks)
    block = mapping(items[0]) if len(items) == 1 else {}
    inlines = sequence(block.get("c")) if block.get("t") == "Plain" else []
    inline = mapping(inlines[0]) if len(inlines) == 1 else {}
    return inline if inline.get("t") == kind else {}


def _placeholder(caption: object, body: object) -> str | None:
    """Require a literal copy. Formatting, links and footnotes are editorial content."""

    word = _only_inline(caption, "Str")
    label = text(word.get("c"))
    image = sequence(_only_inline(body, "Image").get("c"))
    if not label or len(image) != 3 or image[1] != [word]:
        return None
    if label.casefold() in {"image", "img"}:
        return label
    target = sequence(image[2])
    src = text(target[0]) if target else None
    if src and label.casefold().endswith(IMAGE_SUFFIXES):
        name = unquote(src.partition("?")[0].partition("#")[0].rsplit("/", 1)[-1])
        if label == name:
            return label
    return None


def _redundant(caption: object, body: object, following: object) -> str | None:
    parts = sequence(caption)
    if len(parts) != 2 or parts[0] is not None:
        return None
    if label := _placeholder(parts[1], body):
        return label

    # Spacing around inline elements may differ after HTML extraction. A paragraph
    # that merely begins with the same words is not a duplicate.
    paragraph = mapping(following)
    if paragraph.get("t") != "Para":
        return None
    printed = "".join(block_segments(sequence(parts[1])))
    compact = "".join(printed.split())
    if not compact or compact != "".join(inline_text(sequence(paragraph.get("c"))).split()):
        return None
    images = "".join(block_segments(sequence(body)))
    return printed if compact == "".join(images.split()) else None


def caption_transform(captions: Captions) -> dict[str, object]:
    """Keep every omitted caption in the report, not just a count."""

    return {
        "name": DUPLICATE_CAPTIONS,
        "fired": captions.fired,
        "suppressed": quantity(len(captions.suppressed), "captions"),
        "captions": list(captions.suppressed),
        "note": CAPTION_NOTE,
    }
