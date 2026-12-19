"""Turn one image reference into the bytes preparation hands to the writer.

Resolution, measurement and the preserve-or-normalise decision happen here, one reference at a
time: measure the referenced bytes first, preserve them when the profile
verifies the encoding and the panel already fits, and otherwise transform once. Nothing is
decided by a filename, and the file written into the packaging workspace always holds the exact
bytes measured — preserved or produced.
"""

from dataclasses import dataclass, field, replace
from hashlib import sha256
from pathlib import Path

from galley.profile.compatibility import Verdict
from galley.images.normalisation import (
    ImageRule,
    image_rule,
    needs_rotation,
    normalise,
)
from galley.images.support import device_support
from galley.images.measurement import ImageMeasurement, measure_image
from galley.images.resolution import ResourceOrigin, resolved_bytes

PRESERVED = "preserved"
NORMALISED = "normalised"
EXTENSIONS = {"image/jpeg": ".jpg", "image/png": ".png"}
PNG_EXTENSION = ".png"

REASONS = {
    "existing-cover": "source declares a cover; use --replace-cover only to replace it",
    "missing-resource": "the referenced file does not exist",
    "unreadable-resource": "the referenced file could not be read",
    "unfetchable-resource": "the referenced resource could not be retrieved from the page",
    "oversize-resource": "the referenced resource is larger than Galley will read",
    "unsupported-location": "the reference does not name a resource this source can resolve",
    "malformed-inline-reference": "the inline reference is not a data URI",
    "undecodable-inline-data": "the inline reference's payload does not decode",
    "unmeasurable-bytes": "the bytes are not an image in a format Galley measures",
    "decode-failure": "the image could not be decoded for conversion",
    "render-failure": "the SVG renderer could not rasterise this image",
    "renderer-unavailable": "the pinned SVG renderer is not installed",
    "rasterisation-not-activated": "this Device Profile does not activate SVG rasterisation",
    "unexpected-encoding": "the conversion did not produce the encoding the profile asks for",
}


@dataclass(frozen=True)
class Packaged:
    """The file handed to the writer, and what its bytes measure as."""

    path: Path
    digest: str
    byte_size: int
    measurement: ImageMeasurement
    scale_percent: int = 100
    frames: int = 1
    renderer: dict[str, object] | None = None


@dataclass(frozen=True)
class PackagedResource:
    """One resolved source resource, what the profile makes of it, and what was packaged."""

    source: str
    digest: str
    byte_size: int
    measurement: ImageMeasurement
    support: Verdict
    fits: bool
    transform: str
    packaged: Packaged
    preview_source: Path | None = None


@dataclass(frozen=True)
class ResourceFailure:
    reason: str
    detail: str = ""


@dataclass
class ResourcePreparation:
    """One image pass's resolution, profile rules and content-based resource reuse.

    Body references and the cover share this store. The first resource for a source digest
    supplies the packaged identity, preserving reading-order names when a cover reuses a figure.
    """

    profile: dict[str, object]
    origin: ResourceOrigin
    workspace: Path
    prepared: dict[str, PackagedResource] = field(default_factory=dict[str, PackagedResource])
    resolved: dict[str, PackagedResource] = field(default_factory=dict, init=False)
    rule: ImageRule = field(init=False)

    def __post_init__(self) -> None:
        self.rule = image_rule(self.profile)

    def resolve(self, src: str, name: str) -> PackagedResource | str:
        if src in self.resolved:
            return self.resolved[src]
        resolved = resolved_bytes(self.origin, src)
        if isinstance(resolved, str):
            return resolved
        result = self.hold(resolved.data, resolved.display, name)
        if isinstance(result, ResourceFailure):
            return result.reason
        self.resolved[src] = result
        return result

    def hold(self, data: bytes, display: str, name: str) -> PackagedResource | ResourceFailure:
        digest = sha256(data).hexdigest()
        if digest in self.prepared:
            # Same bytes under another name: share the work, not the source attribution.
            return replace(self.prepared[digest], source=display)
        resource = _packaged_bytes(
            data,
            digest=digest,
            display=display,
            profile=self.profile,
            rule=self.rule,
            workspace=self.workspace,
            name=name,
        )
        if isinstance(resource, PackagedResource):
            self.prepared[digest] = resource
        return resource


def _packaged_bytes(
    data: bytes,
    *,
    digest: str,
    display: str,
    profile: dict[str, object],
    rule: ImageRule,
    workspace: Path,
    name: str,
) -> PackagedResource | ResourceFailure:
    """Measure and package bytes already in hand, or name the reason they produced none."""

    measurement = measure_image(data)
    if measurement.media_type is None:
        return ResourceFailure("unmeasurable-bytes")
    support = device_support(profile, measurement)
    fits = rule.fits(measurement)
    stated = _stated(rule, measurement, support, fits=fits)
    if stated is not None and not needs_rotation(data):
        packaged = _written(data, workspace / f"{name}{stated}", measurement)
        return PackagedResource(
            display,
            digest,
            len(data),
            measurement,
            support,
            fits,
            PRESERVED,
            packaged,
            packaged.path,
        )
    transformed = normalise(data, measurement, rule, workspace / name)
    if transformed.data is None or transformed.measurement is None:
        return ResourceFailure(
            transformed.reason or "decode-failure",
            transformed.renderer.detail if transformed.renderer else "",
        )
    packaged = _written(
        transformed.data,
        workspace / f"{name}{PNG_EXTENSION}",
        transformed.measurement,
        scale_percent=transformed.scale_percent,
        frames=transformed.frames,
        renderer=None if transformed.renderer is None else transformed.renderer.facts,
    )
    # A URL, inline label or changed local path cannot reproduce the measured bytes.
    # Keep one temporary raster per digest; never look up the display name as a file.
    snapshot = None
    if transformed.renderer is None:
        snapshot = workspace / f"{name}.original"
        _ = snapshot.write_bytes(data)
    return PackagedResource(
        display, digest, len(data), measurement, support, fits, NORMALISED, packaged, snapshot
    )


def _stated(
    rule: ImageRule, measurement: ImageMeasurement, support: Verdict, *, fits: bool
) -> str | None:
    """Name the suffix these bytes would be preserved under, or nothing where they would not be.

    A compatible encoding Galley cannot name this way is normalised instead of preserved, rather
    than packaged under a suffix nobody chose.
    """

    if not (rule.preserve_compatible and support == "true" and fits and measurement.intact):
        return None
    return EXTENSIONS.get(measurement.media_type or "")


def _written(
    data: bytes,
    destination: Path,
    measurement: ImageMeasurement,
    *,
    scale_percent: int = 100,
    frames: int = 1,
    renderer: dict[str, object] | None = None,
) -> Packaged:
    """Write the exact bytes the writer will package, so the book's resource is the measured one."""

    destination.parent.mkdir(parents=True, exist_ok=True)
    _ = destination.write_bytes(data)
    return Packaged(
        path=destination,
        digest=sha256(data).hexdigest(),
        byte_size=len(data),
        measurement=measurement,
        scale_percent=scale_percent,
        frames=frames,
        renderer=renderer,
    )
