# Prepare one book

Use the validated settings, chosen profile and [preferences](customisation.md) already established.
Keep work under `work/`, separate from inputs and output. Parallelise only independent work.

## Inspect once

Read enough of the writing to understand it. If Markdown clearly uses remote pictures, including
a remote cover, [localise once](localisation.md) **instead of** running a separate inspection.
Otherwise retain one inspection in a fresh directory:

```
galley inspect SOURCE --profile PROFILE --evidence-dir INSPECTION.galley --summary
```

Use the resulting evidence for the build. For a web page, read the retained extraction or
baseline, not another fetch. Check title, byline, headings, pictures, notes and warnings against
the work. Look at the relevant parts of `report.json` or `canonical-document.json` only for a
specific question. Resolve refusals before continuing. Reuse matching evidence already in hand.

**Routine Assisted Preparation** needs no structural repair, even with artwork or downloaded
pictures. Switch to **Repairing Assisted Preparation** when a repair is needed, including later
in the run. Explain the specific finding in plain language without naming the classification.

## Decide whether to repair or ask

Repair independently only when all three hold: unambiguous, reversible and outside the original
source. Ask the user before changing Central Content, choosing between plausible authorship or
meaning, or making a material editorial decision. Apply the same rule to later failures.

## Settle the inputs

- **Pictures:** if inspection revealed remote Markdown pictures, use the localisation set from
  here on. Web articles handle their own images.
- **Repair:** check [repair conventions](repair-conventions.yaml). Follow the convention's target
  native document structure. If none fits, repair only this document. Make one coherent repair
  pass on a copy of the canonical document's `pandoc` tree, preserving its envelope,
  API version and localised image paths. Never patch the EPUB. Simple wiki-linked author names
  are unwrapped automatically. For an engaged link-stripping interlock with unrecognised or
  skipped footnotes, [check markers and definitions](worked-repair.md).
- **Cover:** Read `cover_artwork` from the successful `config validate`. A source `cover-image`
  stands unless the reader explicitly requests its replacement. Otherwise use `value` (off if
  omitted), unless “make a nice cover for this one” or “plain cover only” overrides it for this
  request only. When off, skip artwork entirely. When on, follow [the cover guide](cover-artwork.md).
  Create it directly from your understanding of the work. Delegate only for a real benefit, such
  as concurrent books or unusually ambitious artwork. Preview the SVG before packaging and add
  `--cover FILE` without rewriting title or author metadata.

## Publish once

```
galley prepare SOURCE --profile PROFILE --from-inspection INSPECTION.galley --ready --summary
```

Use the localisation directory instead of `INSPECTION.galley` for downloaded pictures. For a
repair add `--canonical-document WORKING_COPY`. Declare only exact consumed token counts via
`--expected-missing-tokens FILE`. Fix unexpected losses. See [all options](cli-contract.md).

Read compact Report facts: outcome, EPUBCheck `checked` and `valid`, warnings, text and image
preservation, requested changes and any cover checks. [Review outstanding items](assessment.md)
using the observations, interlocks and relevant previews under `evidence`. Mention material
caveats. On refusal, fix the cause or explain the blocker. Hand off only a completed build.
The summary's `path` is the Report's `artifact.path`, the immutable file to use.
A later cover change requires a new Ready Artifact. Republishing the same source and hash can
refuse at `output-exists`; preserve the earlier book and evidence.

## Hand off that file

For a local-only request, stop at the file without contacting a device. Otherwise follow
[Kindle handoff](kindle-ios-handoff.md) or [X4 delivery](x4-delivery.md), not both.
A new file needs its own delivery decision.
