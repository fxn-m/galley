"""Keep a list marker beside its opening text without flattening the list.

Pandoc writes a Plain directly inside the li, but wraps a Para in p. Only the first block
needs to change: later paragraphs still need their boundaries and nested lists their own markers.
"""

from dataclasses import dataclass

from galley.document.baseline import inline_text
from galley.json_reading import mapping, sequence
from galley.profile.loading import activation_entry
from galley.report.quantities import quantity

INLINE_LIST_LEADS = "inline_list_leads"


@dataclass(frozen=True)
class ListAlignment:
    ast: dict[str, object]
    items: int


def align_list_markers(ast: dict[str, object], *, activated: bool) -> ListAlignment:
    """Visit ordinary block containers, leaving metadata and specialised structures alone."""

    if not activated:
        return ListAlignment(ast, 0)
    count = 0

    def block(value: object) -> object:
        node = mapping(value)
        kind = node.get("t")
        content = sequence(node.get("c"))
        if kind == "BulletList":
            return {**node, "c": [item(entry) for entry in content]}
        if kind == "OrderedList" and len(content) == 2:
            return {**node, "c": [content[0], [item(entry) for entry in sequence(content[1])]]}
        if kind == "Div" and len(content) == 2:
            return {**node, "c": [content[0], [block(child) for child in sequence(content[1])]]}
        if kind == "BlockQuote":
            return {**node, "c": [block(child) for child in content]}
        return value

    def item(value: object) -> list[object]:
        nonlocal count
        blocks = [block(child) for child in sequence(value)]
        if _simple_lead(blocks):
            blocks[0] = {**mapping(blocks[0]), "t": "Plain"}
            count += 1
        return blocks

    blocks = [block(child) for child in sequence(ast.get("blocks"))]
    return ListAlignment({**ast, "blocks": blocks}, count)


def _simple_lead(blocks: list[object]) -> bool:
    first = mapping(blocks[0]) if blocks else {}
    if first.get("t") != "Para":
        return False
    for child in blocks[1:]:
        if mapping(child).get("t") not in ("Para", "BulletList", "OrderedList"):
            return False
    inlines = sequence(first.get("c"))
    return all(_textual(inline) for inline in inlines) and bool(inline_text(inlines).strip())


def _textual(value: object) -> bool:
    """Keep raw markup, notes, images and unfamiliar constructs in their original paragraph."""

    node = mapping(value)
    kind = node.get("t")
    if kind in ("Str", "Space", "SoftBreak", "Code"):
        return True
    content = sequence(node.get("c"))
    if kind in ("Emph", "Strong", "SmallCaps", "Subscript", "Superscript"):
        return all(_textual(child) for child in content)
    if kind in ("Link", "Span", "Quoted") and len(content) >= 2:
        return all(_textual(child) for child in sequence(content[1]))
    return False


def list_transform(profile: dict[str, object], alignment: ListAlignment) -> dict[str, object]:
    """Report the number of changed items, not the number of lists or paragraphs visited."""

    entry = activation_entry(profile, INLINE_LIST_LEADS)
    return {
        "name": "list-marker-alignment",
        "fired": alignment.items > 0,
        "activation": INLINE_LIST_LEADS,
        "device_judged": entry.get("device_judged") is True,
        "justified_by": entry.get("justified_by"),
        "items": quantity(alignment.items, "items"),
        "note": (
            "Only the opening text of simple loose list items is placed beside the marker. "
            "Later paragraphs, nesting and numbering are retained."
            if entry.get("value") is True
            else "This Device Profile leaves list paragraphs as written."
        ),
    }
