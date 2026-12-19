"""Render the deterministic preview material an agent judges images from.

Two of the four image observations are the agent's to settle, and neither can be settled from
numbers: whether a diagram's text is still legible at panel size, and whether meaning carried by
colour survived the conversion path. The agent gets previews instead — a source preview,
the prepared bytes, and a viewing preview quantised to the panel's own level count.

The viewing preview is evidence about display, never about the artifact: the packaged resource
keeps its full 8-bit range, and nothing here is written into the book.
"""

from collections.abc import Callable
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps

from galley.images.artwork import render_artwork
from galley.images.resources import ResourceOrigin, ResourcePreparation
from galley.locations import display_path
from galley.images.normalisation import (
    COMPRESS_LEVEL,
    GREY,
    LEVEL_MAXIMUM,
    PNG_FORMAT,
    ImageRule,
    first_frame,
)
from galley.images.preparation import ImagePreparation
from galley.images.references import ImageReference
from galley.observations import COLOUR_MEANING, DIAGRAM_TEXT, enabled_observations, observation
from galley.report.quantities import quantity

PREVIEWS = "previews"
SOURCE = "source"
PREPARED = "prepared"
VIEWING = "viewing"
PREVIEW_NOTE = (
    "A source preview, the prepared bytes, and a viewing preview quantised to the panel's own "
    "level count where known. Previews use a white background for transparency. They approximate "
    "contrast, not reader margins, dithering, dark mode or the final device rendering."
)


@dataclass(frozen=True)
class Preview:
    """One reference's preview material, named for the evidence directory."""

    reference: str
    files: dict[str, str]
    payloads: dict[str, bytes]


def previews(preparation: ImagePreparation, rule: ImageRule) -> list[Preview]:
    """Render every reference's previews, skipping any the renderers cannot produce."""

    rendered: list[Preview] = []
    cache: dict[str, dict[str, bytes]] = {}
    for reference in preparation.references:
        resource = reference.resource
        if resource.digest not in cache:
            cache[resource.digest] = _render(reference, rule)
        previews = cache[resource.digest]
        if not previews:
            continue
        stem = reference.identifier
        suffix = resource.packaged.path.suffix
        names = {
            kind: f"{stem}-{kind}{suffix if kind == PREPARED else '.png'}" for kind in previews
        }
        files = {kind: f"{PREVIEWS}/{name}" for kind, name in names.items()}
        payloads = {names[kind]: payload for kind, payload in previews.items()}
        rendered.append(Preview(reference=stem, files=files, payloads=payloads))
    return rendered


def preview_payloads(rendered: list[Preview]) -> dict[str, bytes]:
    """Collect every preview file one run would write, keyed by its name in the bundle."""

    return {name: payload for preview in rendered for name, payload in preview.payloads.items()}


def preview_locations(rendered: list[Preview]) -> list[str]:
    """Name every preview file, for the observations an agent judges from them."""

    return [f"{PREVIEWS}/{name}" for preview in rendered for name in preview.payloads]


def preview_files(rendered: list[Preview]) -> dict[str, dict[str, str]]:
    """Map each reference to the previews it produced, for its own Report record."""

    return {preview.reference: preview.files for preview in rendered}


def _render(reference: ImageReference, rule: ImageRule) -> dict[str, bytes]:
    """Render what can be rendered for one reference, and leave out what cannot.

    A source preview is a decode of the source's own bytes, so a format Pillow does not read —
    an SVG, before resvg has rasterised it — yields none. The prepared and viewing previews still
    do, and dropping all three because one is impossible would leave the agent with nothing.
    """

    resource = reference.resource
    prepared = _read(resource.packaged.path)
    if prepared is None:
        return {}
    source = resource.preview_source
    original = prepared if source == resource.packaged.path else _read(source) if source else None
    rendered = {
        SOURCE: _rendered(_fitted, original, rule),
        PREPARED: prepared,
        VIEWING: _rendered(_viewing, prepared, rule),
    }
    return {kind: payload for kind, payload in rendered.items() if payload is not None}


def _read(path: Path) -> bytes | None:
    try:
        return path.read_bytes()
    except OSError:
        return None


def _rendered(
    render: Callable[[bytes, ImageRule], bytes | None], data: bytes | None, rule: ImageRule
) -> bytes | None:
    """Run one renderer over bytes it may not be able to read, and say nothing where it cannot."""

    if data is None:
        return None
    try:
        return render(data, rule)
    except OSError, ValueError, Image.DecompressionBombError:
        return None


def _fitted(data: bytes, rule: ImageRule) -> bytes | None:
    """Show the source at panel size with its own colour intact, for the colour comparison."""

    with Image.open(BytesIO(data)) as opened:
        return _encoded(_contained(_on_paper(first_frame(opened)), rule))


def _on_paper(image: Image.Image) -> Image.Image:
    """Show transparent ink against white, not the colour hidden under the alpha mask."""

    if image.has_transparency_data:
        rgba = image.convert("RGBA")
        paper = Image.new("RGB", image.size, "white")
        paper.paste(rgba, mask=rgba.getchannel("A"))
        return paper
    return image if image.mode in {GREY, "RGB"} else image.convert("RGB")


def _viewing(data: bytes, rule: ImageRule) -> bytes | None:
    """Quantise the prepared bytes to the number of levels the Device Profile states.

    A profile that states no level count gets no viewing preview rather than one rendered at a
    level count Galley chose for it.
    """

    levels = rule.viewing_levels
    if levels is None or levels < 2:
        return None
    with Image.open(BytesIO(data)) as opened:
        image = _contained(_on_paper(opened).convert(GREY), rule)
        return _encoded(_quantised(image, levels))


def _quantised(image: Image.Image, levels: int) -> Image.Image:
    step = LEVEL_MAXIMUM / (levels - 1)
    table = bytes(round(round(value / step) * step) for value in range(LEVEL_MAXIMUM + 1))
    return Image.frombytes(GREY, image.size, image.tobytes().translate(table))


def preview_cover(source: Path, output: Path, profile: dict[str, object]) -> dict[str, object]:
    """Render once through the same store as the writer, never replacing a file."""

    with TemporaryDirectory() as workspace:
        resources = ResourcePreparation(profile, ResourceOrigin(), Path(workspace))
        resource, _ = render_artwork(source, resources)
        packaged = resource.packaged
        sheet = _cover_sheet(packaged.path, resources.rule)
    with output.open("xb") as stream:
        _ = stream.write(sheet)
    return {
        "outcome": "completed",
        "path": display_path(output),
        "source_sha256": resource.digest,
        "packaged_sha256": packaged.digest,
        "width": packaged.measurement.width,
        "height": packaged.measurement.height,
        "viewing_levels": resources.rule.viewing_levels,
        "renderer": packaged.renderer,
    }


def _cover_sheet(prepared: Path, rule: ImageRule) -> bytes:
    """Keep full-resolution pixels beside a library-sized view, all on white paper."""

    with Image.open(prepared) as opened:
        original = _on_paper(opened)
        thumbnail = ImageOps.contain(original, (120, 200), Image.Resampling.LANCZOS)
        views = [original]
        levels = rule.viewing_levels
        if levels is not None:
            views.append(_quantised(original.convert(GREY), levels))
            thumbnail = _quantised(thumbnail.convert(GREY), levels)
        views.append(thumbnail)
        gap = 12
        width = sum(view.width + gap for view in views) + gap
        sheet = Image.new(original.mode, (width, original.height + 2 * gap), "#aaaaaa")
        x = gap
        for view in views:
            sheet.paste(view, (x, gap))
            x += view.width + gap
        return _encoded(sheet)


def _contained(image: Image.Image, rule: ImageRule) -> Image.Image:
    width, height = rule.max_width, rule.max_height
    if width is None or height is None or (image.width <= width and image.height <= height):
        return image
    return ImageOps.contain(image, (width, height), Image.Resampling.LANCZOS)


def _encoded(image: Image.Image) -> bytes:
    destination = BytesIO()
    image.save(
        destination,
        format=PNG_FORMAT,
        compress_level=COMPRESS_LEVEL,
        icc_profile=None,
        transparency=None,
    )
    return destination.getvalue()


def preview_observations(
    profile: dict[str, object], rendered: list[Preview]
) -> list[dict[str, object]]:
    """Offer the agent's two image observations the material they are judged from.

    Both observations belong to the agent, so the CLI states applicability, evidence and nothing
    else. The entries replace the artifact layer's, which knows the resources but not the
    previews, rather than being appended beside them.
    """

    enabled = enabled_observations(profile)
    return [
        observation(
            name,
            applicability=bool(rendered),
            fired=None,
            measurement=quantity(len(rendered), "images"),
            locations=preview_locations(rendered),
            note=PREVIEW_NOTE,
        )
        for name in (COLOUR_MEANING, DIAGRAM_TEXT)
        if name in enabled and rendered
    ]
