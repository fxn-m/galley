"""Reader-facing highlights from the same validated report retained with the book."""

from galley.json_reading import mapping, sequence
from galley.report.envelope import Report, validate_report
from galley.report.quantities import amount, group

READING_CHECKS = {
    "ordered-list-numbering-loss": "list numbering",
    "strikethrough-inversion": "struck-out text",
    "page-break-content-destruction": "text in page markers",
    "table-relationship-loss": "table rows and columns",
    "code-block-reflow": "code indentation and line endings",
    "unrenderable-glyphs": "unsupported characters",
    "unrenderable-images": "image compatibility",
    "alt-text-fallback-absence": "missing image descriptions",
    "footnote-target-reliability": "footnote destinations",
}


def render_brief(report: Report) -> str:
    """Summarise the result without treating successful preparation as a device read."""

    validate_report(report)
    if report["outcome"] == "refused":
        return _blocked(group(report, "refusal"))
    command = group(report, "galley")["command"]
    artifact = group(report, "artifact")
    if command == "inspect":
        lines = [f"Inspected: {group(report, 'canonical_document')['title']}"]
    else:
        action = "Created" if command == "prepare" else "Audited"
        lines = [f"{action}: {artifact['path']}", *_checks(artifact)]
    if command == "prepare":
        images = group(group(report, "preparation"), "images")
        reduction = group(images, "reduction")
        if reduced := amount(reduction, "reduced"):
            lines.append(f"Images reduced to fit: {reduced}. Check small labels.")
        if not group(artifact, "text_preservation").get("claimed"):
            lines.append("Text preservation could not be confirmed. Review the full report.")
    failed = [
        str(entry["requirement_id"])
        for value in sequence(report.get("compatibility"))
        if (entry := mapping(value)).get("verdict") == "false"
    ]
    if failed:
        lines.append("Requirements not met: " + ", ".join(failed))
    risks = [
        READING_CHECKS.get(name, name.replace("-", " "))
        for value in sequence(report.get("observations"))
        if (entry := mapping(value)).get("fired") is True
        for name in [str(entry["name"])]
    ]
    if risks:
        lines.append("Check on the reader: " + "; ".join(risks) + ".")
    if report.get("warnings"):
        lines.append("Source warnings recorded. Review the full report.")
    return "\n".join(lines) + "\n"


def _checks(artifact: dict[str, object]) -> list[str]:
    conformance = group(artifact, "conformance")
    if not conformance.get("checked"):
        lines = ["EPUBCheck unavailable. The EPUB has not been validated."]
    elif not conformance.get("valid"):
        lines = ["EPUBCheck found errors. Review the full report before sharing."]
    elif warnings := amount(group(conformance, "counts"), "warning"):
        lines = [f"EPUBCheck warnings: {warnings}. Review the full report."]
    else:
        lines = ["EPUBCheck passed."]
    if count := amount(group(artifact, "references"), "broken_count"):
        lines.append(f"Broken references: {count}.")
    if problems := sequence(artifact.get("problems")):
        lines.append(f"Book structure issues: {len(problems)}. Review the full report.")
    return lines


def _blocked(refusal: dict[str, object]) -> str:
    problem = str(refusal["summary"])
    boundary = refusal["boundary"]
    if boundary == "output-exists":
        problem += "\nChoose a new output path."
    elif boundary == "unknown-profile":
        problem += "\nChoose -p x4 or -p kindle. See galley profiles list."
    elif boundary == "image-processing-failure":
        failures = [mapping(item) for item in sequence(group(refusal, "fact").get("failures"))]
        if failures and all(
            item.get("reason") == "unsupported-location"
            and str(item.get("src")).casefold().startswith(("https://", "http://"))
            for item in failures
        ):
            problem = (
                f"Remote images: {len(failures)}. Markdown builds use local images.\n"
                "Download them first with galley localise (see galley localise --help)."
            )
    return f"Stopped: {problem}\n"
