# Prepare one book

Continue with the validated settings, selected profile and [reading preferences](customisation.md)
from the main skill. Use a fresh inspection directory under `work/`, separate from book output.

## Inspect once

```
galley inspect SOURCE --profile PROFILE --evidence-dir INSPECTION.galley --json
```

On refusal, resolve the cause before continuing. Otherwise compare the source with the Report,
`canonical-document.json` and `preservation-baseline.txt`.
For a web article use the retained `extraction.html`. Check what could change meaning: lost
headings, broken embeds, note markers without notes, missing images or an unclear byline.
An engaged link-stripping interlock plus `extraction.footnote_recovery.outcome` of
`not-recognised` or `skipped` calls for checking the references against their definitions.

Keep the distinction internal: **Routine Assisted Preparation** needs no structural repair,
even if pictures or a cover need work. Switch to **Repairing Assisted Preparation** whenever
evidence shows a repair is needed, including later in the run. Explain the specific finding
and its effect in plain language, without naming the classification.

## Decide whether to repair or ask

Repair on your own only when all three hold: the change is unambiguous, reversible and kept
outside the original source. Ask the user before changing Central Content (what the reader
came for), choosing between plausible authorship or meaning, or making a material editorial
decision. Show the alternatives and pause that change. Apply the same rule to later failures;
fix clear causes rather than retrying blindly.

## Settle the inputs

Parallelise only independent work. Combine all changes in one working copy:

1. **Remote Markdown pictures?** [Localise them](localisation.md) once, including a remote cover.
   Use that set's Report, document and baseline together from here on. Web articles handle their
   own pictures.
2. **Structure broken?** Match [repair conventions](repair-conventions.yaml) for completeness,
   ambiguity and evidence. Follow the convention's target native document structure. If none
   fits, make a document-specific repair under the same limits. Make one coherent repair pass
   on a copy of the canonical document's `pandoc` tree, keeping its envelope and API version.
   Never patch the EPUB. See [worked repair](worked-repair.md) for pairing and verification.
3. **Cover?** Read `cover_artwork` from the successful `config validate`. A source `cover-image`
   stands. Otherwise use `value` (off if omitted), unless “make a nice cover for this one” or
   “plain cover only” overrides it for this request only. When off, let Galley make the plain
   cover; skip artwork entirely. When on, follow [the cover guide](cover-artwork.md).

### Custom cover only

Normally give a focused cover subagent the guide, source, profile direction, applicable preferences
and evidence. It owns interpretation, identity-cue research, SVG creation, rendering, visual
judgment and revision. If delegation is unavailable, take the complete cover role yourself.
The author must preview the SVG before packaging. Attach the accepted SVG as `cover-image`
without rewriting title or author metadata. The main agent checks that Galley rasterised,
referenced and packaged it, without a second creative or visual review.

## Publish once

```
galley prepare SOURCE --profile PROFILE --ready --json
```

For downloaded images, repairs or an attached cover, add all three options to **that command**:
`--inspection-report REPORT --canonical-document WORKING_COPY --preservation-baseline BASELINE`.
Use the matching unchanged Report and baseline. Add `--expected-missing-tokens FILE` only for
exact token counts deliberately consumed by a repair. Fix unexpected loss rather than allowing it.

Read compact Report facts: outcome, preservation, requested changes and any cover checks.
On refusal, explain the blocker if you can't resolve it. Hand off only a completed build.
[Review outstanding items](assessment.md) and mention material caveats. On success, the
Report's `artifact.path` identifies the immutable file.
A later cover change requires a new Ready Artifact. Republishing the same source and hash can
refuse at `output-exists`; preserve the earlier book and evidence.

## Hand off that file

Follow [Kindle handoff](kindle-ios-handoff.md) or [X4 delivery](x4-delivery.md), not both.
A new file needs its own delivery decision. Use only Galley's existing public interfaces;
no extra workflow record, timer or telemetry. Report timing isn't a success measure.
