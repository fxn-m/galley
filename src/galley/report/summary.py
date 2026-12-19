"""A small JSON view for assisted preparation, never a substitute for retained evidence."""

import json

from galley.json_reading import mapping, sequence
from galley.report.envelope import Report
from galley.report.quantities import amount, group, nested_amount


def render_summary(report: Report, evidence: str | None) -> str:
    canonical = group(report, "canonical_document")
    preparation = group(report, "preparation")
    images = group(preparation, "images")
    artifact = group(report, "artifact")
    extraction = group(report, "extraction")
    transforms = [mapping(item) for item in sequence(preparation.get("transforms"))]
    result: dict[str, object] = {
        "outcome": report["outcome"],
        "refusal": report["refusal"],
        "warnings": report["warnings"],
        "evidence": evidence,
        "title": canonical.get("title"),
        "author": canonical.get("author"),
        "has_cover_image": canonical.get("has_cover_image"),
        "images": nested_amount(canonical, "reading", "images"),
        "headings": amount(group(canonical, "constructors"), "Header"),
        "author_occurrence": extraction.get("author_occurrence"),
        "footnote_recovery": group(extraction, "footnote_recovery").get("outcome"),
        "unmet": [
            entry.get("requirement_id")
            for item in sequence(report.get("compatibility"))
            if (entry := mapping(item)).get("verdict") == "false"
        ],
        "observations": [
            {key: entry.get(key) for key in ("name", "evidence", "fired")}
            for item in sequence(report.get("observations"))
            if (entry := mapping(item)).get("fired") is not False
            and entry.get("applicability") is not False
        ],
        "interlocks": [t["name"] for t in transforms if group(t, "interlock").get("engaged")],
        "applied": [t["name"] for t in transforms if t.get("fired")],
    }
    if artifact:
        check = group(artifact, "conformance")
        text = group(artifact, "text_preservation")
        preserved = group(images, "preservation")
        reduction = group(images, "reduction")
        result.update(
            path=artifact.get("path"),
            conformance={key: check.get(key) for key in ("checked", "valid", "counts")},
            broken_references=nested_amount(artifact, "references", "broken_count"),
            problems=artifact.get("problems"),
            text_preservation={
                "claimed": text.get("claimed"),
                "reason": text.get("reason"),
                "unexpected_missing": group(text, "tokens").get("unexpected_missing"),
            },
            image_preservation={
                "claimed": preserved.get("claimed"),
                "unmapped": amount(preserved, "unmapped"),
            },
            reduction={key: value for key, value in reduction.items() if key != "definition"},
            cover=_cover(images),
        )
    return json.dumps(result, ensure_ascii=False, sort_keys=True) + "\n"


def _cover(images: dict[str, object]) -> dict[str, object] | None:
    for item in sequence(images.get("records")):
        record = mapping(item)
        if not record.get("cover"):
            continue
        packaged = group(record, "packaged")
        renderer = group(packaged, "renderer")
        artifact = group(record, "artifact")
        return {
            "origin": record.get("origin"),
            "source_sha256": group(record, "source").get("sha256"),
            "packaged_sha256": packaged.get("sha256"),
            "artifact_sha256": artifact.get("sha256"),
            "cover": artifact.get("cover"),
            "referenced": artifact.get("referenced"),
            "width": amount(packaged, "width"),
            "height": amount(packaged, "height"),
            "sample_depth": amount(packaged, "sample_depth"),
            "colour_type": amount(packaged, "colour_type"),
            "media_type": artifact.get("measured_media_type"),
            "messages": renderer.get("messages"),
        }
    return None
