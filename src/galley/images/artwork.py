"""The local, profile-specific SVG contract shared by cover preview and preparation."""

from dataclasses import dataclass
from pathlib import Path
from typing import cast
from xml.etree import ElementTree as ET

from galley.images.resources import PackagedResource, ResourceFailure, ResourcePreparation
from galley.json_reading import mapping
from galley.locations import display_path
from galley.profile.loading import activation

ARTWORK = "cover-artwork"
SVG = "{http://www.w3.org/2000/svg}"


@dataclass(frozen=True)
class Artwork:
    path: Path
    replace: bool = False


class ArtworkError(ValueError):
    def __init__(self, reason: str, detail: str) -> None:
        super().__init__(detail)
        self.reason = reason


def render_artwork(path: Path, resources: ResourcePreparation) -> tuple[PackagedResource, bytes]:
    """Read once, validate before rendering, and retain exactly the bytes we measured."""

    try:
        data = path.read_bytes()
    except OSError as error:
        reason = (
            "missing-resource" if isinstance(error, FileNotFoundError) else "unreadable-resource"
        )
        raise ArtworkError(reason, str(error)) from error
    direction = mapping(activation(resources.profile, "cover_artwork"))
    canvas = mapping(direction.get("canvas"))
    size = (cast(int, canvas["width_px"]), cast(int, canvas["height_px"]))
    _validate(data, size, str(direction["font_family"]))
    resource = resources.hold(data, display_path(path), "cover-image")
    if isinstance(resource, ResourceFailure):
        raise ArtworkError(resource.reason, resource.detail or resource.reason)
    packaged = resource.packaged
    renderer = packaged.renderer or {}
    if not renderer.get("matches_pinned_version"):
        raise ArtworkError("renderer-version", "Cover artwork requires the pinned resvg version")
    if renderer.get("messages"):
        raise ArtworkError("renderer-warning", f"resvg: {renderer['messages']}")
    if (packaged.measurement.width, packaged.measurement.height) != size:
        raise ArtworkError("wrong-canvas", "Rendered cover does not match the profile canvas")
    return resource, data


def _validate(data: bytes, size: tuple[int, int], family: str) -> None:
    try:
        source = data.decode("utf-8-sig")
        if "<!DOCTYPE" in source:
            raise ArtworkError("invalid-svg", "Use self-contained SVG without a DTD")
        root = ET.fromstring(source)
    except (ET.ParseError, UnicodeError) as error:
        raise ArtworkError("invalid-svg", str(error)) from error
    if root.tag != SVG + "svg":
        raise ArtworkError("invalid-svg", "Expected an SVG document")
    width, height = size
    dimensions = (root.get("width", ""), root.get("height", ""))
    view = root.get("viewBox", "").replace(",", " ").split()
    try:
        pixels = tuple(float(value.removesuffix("px")) for value in dimensions)
        box = tuple(map(float, view))
    except ValueError:
        pixels = box = ()
    if pixels != size or box != (0, 0, width, height):
        raise ArtworkError(
            "wrong-canvas",
            f'Expected width="{width}" height="{height}" viewBox="0 0 {width} {height}"',
        )
    _check_elements(root, family)


def _check_elements(root: ET.Element, family: str) -> None:
    # Presentation attributes keep font inheritance explicit. Local paint servers and
    # reusable paths are fine; there is no stylesheet or external image resolver here.
    pending: list[tuple[ET.Element, str]] = [(root, "")]
    while pending:
        node, inherited = pending.pop()
        name = node.tag.removeprefix(SVG)
        if name in {"image", "feImage", "foreignObject", "style", "script"}:
            raise ArtworkError("invalid-svg", f"Use self-contained SVG without <{name}>")
        face = inherited
        for attribute, value in node.items():
            key = attribute.split("}")[-1]
            if (
                key == "style"
                or key.startswith("on")
                or (key == "href" and not value.startswith("#"))
                or any(
                    not ref.lstrip(" \t\n'\"").startswith("#")
                    for ref in value.lower().split("url(")[1:]
                )
            ):
                raise ArtworkError(
                    "invalid-svg", f"Use local presentation attributes, not {key}={value!r}"
                )
            if key == "font-family":
                face = value.strip(" '\"")
            if (
                (key == "font-family" and face != family)
                or key == "font"
                or (key in {"font-style", "font-weight"} and value not in {"normal", "400"})
            ):
                raise ArtworkError(
                    "unsupported-font", f"Use only {family} Regular or lettering paths"
                )
        if name == "text" and face != family:
            raise ArtworkError(
                "unsupported-font", f'Set font-family="{family}" on text or an ancestor'
            )
        pending.extend((child, face) for child in node)
