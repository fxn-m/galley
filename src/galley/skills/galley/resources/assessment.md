# Review what the checks leave open

Use the [Report](report-fields.md) and its previews for each book. Routine conversions and Inbox
runs need judgement, not an assessment file. Explain material caveats without writing that file.

## What still needs judgement?

In Report order, take every observation with `fired: null` unless `applicability: false`, plus
every engaged preparation interlock. An empty list ends the review.

- **`flaggable`:** decide from evidence. Name what changes and whether it affects the work's
  central point. For `diagram-text-legibility`, read the smallest label in the prepared-pixel
  preview. For `colour-meaning-collapse`, compare the source and greyscale previews. Can the
  reader still tell the series apart? Check alignment, distracting page furniture and link
  clutter against the source when applicable.
- **`device-judged`:** leave it for the reader. Anything you can't settle stays open under its
  owner's name. Missing evidence isn't a `false` result.
- **Interlock:** check why a change was held back. For link stripping with unrecognised or
  skipped footnotes, compare markers and definitions as in [the worked repair](worked-repair.md).

## What does the reader need to know?

Use `preparation.images.reduction` and the previews. If the argument relies on figures that
shrank substantially, mention the measured change once: “All seven diagrams shrank to about
an eighth of their original width. Check the axis labels before settling in.” There's no fixed
threshold and the reduction alone doesn't tell you whether the labels are readable.

- **X4:** check the four-level preview. Look for distinctions carried only by colour, list
  numbers or table layout. Margins may shrink pictures further. Flag a specific risk rather
  than assuming how a firmware version will render it.
- **Kindle:** local checks cover the input, not Amazon's conversion. If a wide table, long
  code line, dense diagram or nested note carries meaning, point to that example in the
  converted book. Leave actual reflow, theme and navigation checks to the reader.

For testing or troubleshooting use [device-specific reading checks](device-read.md).

## Only for a later evaluation or device read

Write one [agent assessment](agent-assessment.schema.json) beside the Report. Hash the exact
Report bytes; a different Report needs its own assessment. Include only flaggable observations
in `findings`. Label `predicted_verdict` as a prediction, never `excellent` or a Reading Verdict.
The CLI's Report and Delivery Record, your assessment and the human's reading record can disagree.
Keep each unchanged and reference it by hash or id.

```json
{
  "schema": "galley/agent-assessment/1",
  "assessed_by": "example-agent",
  "assessed_at": "2026-08-19T11:24:06Z",
  "report_path": "workspace/ready/evidence/6b1e/report.json",
  "report_sha256": "3f8a1d94c2be07a5518d6e4b0cf39a72d15b8e6034ca7f92be1d05c8a4739e16",
  "artifact_sha256": "b7042c9e58fd13a6e0c47b825da916f3c8e02b57d94a1f6308cbe27d54a9f81b",
  "profile": { "id": "x4-crosspoint", "profile_version": "0.4.0" },
  "worklist": [
    { "source": "observation", "name": "diagram-text-legibility", "owner": "agent" },
    { "source": "interlock", "name": "link-stripping", "owner": "agent" }
  ],
  "findings": [
    {
      "observation": "diagram-text-legibility",
      "fired": true,
      "central_content": true,
      "basis": "The diagrams carry the argument, but axis labels are unreadable in the prepared preview."
    }
  ],
  "outstanding": [
    { "source": "interlock", "name": "link-stripping", "owner": "agent" }
  ],
  "predicted_verdict": "poor",
  "predicted_basis": "The reader may lose the central comparison in the diagrams."
}
```
