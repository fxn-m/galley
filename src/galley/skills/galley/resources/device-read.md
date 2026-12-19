# Check how the book reads

Only the reader can judge a book on the device. Use these checks for a reading test or a
reported problem, not as a questionnaire at handoff. Pick examples that matter to this work.

## Kindle for iOS

Check the **converted library item**. The EPUB's SHA-256 identifies what went in, not what
Amazon produced. Record the reader's submission date and time, route, region, device, app and
OS versions, and reading settings. Keep observations separate from Galley's Report. Kindle
submission has no CrossPoint delivery record.

1. Note acceptance, delay or error separately from library appearance. Compare title, author,
   thumbnail crop and opened cover. Try changing the font size first: **E013/E016** means the
   item arrived without reflow or adjustable type.
2. At normal and large type, compare a heading, list, callout, table and code sample with the
   source. Check the last column, indentation, longest token and final punctuation. Don't assume
   the reader can scroll sideways or zoom.
3. Rotate and switch light/dark themes. Can you read the smallest label, distinguish lines and
   match each caption to the right figure? Check a physical Kindle separately by model and
   firmware, including loss of colour on monochrome screens.
4. Note where the book opens. Try a nested section from the menu and the linked contents page
   separately. Follow a cross-reference and a note. Did it pop up or jump? Can you return to
   the same spot?

For a conversion error, check for a password, large tables, complex graphics, equations or
nested notes. Try one simpler equivalent at a time in a separate input. Preserve meaning and
ask before editorial changes. Store-book previews and web or email limits aren't iOS guarantees.

## Xteink X4 with CrossPoint

For a recorded read, first match the immutable `prepare --ready` EPUB and Report to the
confirmed `galley/delivery-record/2` by hash. Check device, destination, firmware and mode.
**Optimize must have been disabled** so CrossPoint didn't rewrite the audited bytes. If evidence
is missing or the file changed, say so; don't recreate records or attribute the read to that run.

Record the original X4's firmware, font, margins and image mode. Firmware changes behaviour;
repeat suspect pages at a different text size on the same book.

- **Images:** compare the library thumbnail with the opened cover. Margins and the status bar
  leave less than the 480 × 800 panel. Read the smallest label and compare series without hue.
  Check missing pictures for useful fallback text. On 1.4.1, 16-bit PNGs gave placeholders and
  progressive colour JPEGs distorted; prefer 8-bit PNG or baseline JPEG when repairing.
- **Meaning:** check header/value pairs if rows stack, indentation, deleted text, and ordered
  lists including restarts, nesting and Roman numerals. On 1.4.1 numbers can become bullets;
  later firmware handles some cases differently. Keep essential text outside page-break markers.
- **Navigation:** jump to a nested heading, then follow the last note on a crowded screen.
  Compare its number and use a short **Back** press to return. On 1.4.1 and 2.1.0, only 16 note
  entries fit per rendered screen; other internal links compete. For a wrong landing on 1.4.1,
  check the complete in-text `path#fragment`: the 1.4.1 parser can truncate it after 95 UTF-8
  bytes. Galley uses that budget for all recorded links, including the contents menu.

## Record an X4 read

Write one [reading record](reading-record.schema.json) beside the Report for each actual read.
Use the exact report and artifact hashes, delivery id, profile version and reader's observations.
Include the [assessment](assessment.md) hash only if the reader saw it; otherwise use `null`.
The human chooses `excellent`, `acceptable`, `poor` or `unusable`. No read means no record.
Keep disagreements; leave the Report, assessment and Delivery Record untouched.

```json
{
  "schema": "galley/reading-record/1",
  "reader": "reader-name",
  "read_on": "2026-08-19",
  "artifact_sha256": "b7042c9e58fd13a6e0c47b825da916f3c8e02b57d94a1f6308cbe27d54a9f81b",
  "ready_artifact_path": "workspace/ready/a-short-essay.epub",
  "report_path": "workspace/ready/evidence/6b1e/report.json",
  "report_sha256": "3f8a1d94c2be07a5518d6e4b0cf39a72d15b8e6034ca7f92be1d05c8a4739e16",
  "delivery_record_id": "0f5c7a2e91d4",
  "assessment_sha256": null,
  "profile": { "id": "x4-crosspoint", "profile_version": "0.5.0" },
  "firmware": "1.4.1",
  "optimize_disabled": true,
  "observations": [
    {
      "observation": "diagram-text-legibility",
      "fired": true,
      "central_content": false,
      "basis": "Diagram labels were unreadable, but the prose stated the same relationships."
    }
  ],
  "reading_verdict": "acceptable",
  "note": "Read end to end on the panel."
}
```
