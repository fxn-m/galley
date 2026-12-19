# Make a cover for this work

Make the book easy to recognise, evoke the writing and give the library some personality.
Use the reader's request and relevant saved preferences first. Start with the work's argument,
subject or character, then meaningful motifs, then any relevant visual identity. An incidental
picture or page design comes last. Would the cover still make sense without seeing that picture?

Use the document and context you already have. Research only when it materially helps, such as
for an accurate historical detail, an established series or a requested reference. Typography
alone can be the artwork. A diagram, an illustration, a pattern or one geometric form might fit
better. Make an original composition, not a template. No written rationale is needed.

## Make and inspect one SVG

- Read `activation.cover_artwork.value` from `galley profiles show PROFILE --json` (filter
  stdout to that field). Compose for this reader's contrast, density, type, shapes and hierarchy.
  Another profile deserves its own composition, not just a resize or recolour.
- Keep a self-contained SVG in the work directory. Match `width`, `height` and `viewBox="0 0 W H"`
  to `canvas`. Use shapes, paths, local definitions and presentation attributes, not CSS, scripts
  or external resources. Use the exact title and known author, XML-escaped. Use the bundled
  `font_family` Regular for text, or original or licensed lettering paths. Retain licence evidence
  for derived lettering. Don't invent copy or accept font substitution.
- Run `galley cover preview cover.svg -p PROFILE --json`. **Open the PNG** at `path`. Inspect
  the whole cover at full size, the reduced-level simulation if present and the library thumbnail,
  left to right. Does the title read? Do the idea, contrast, alignment and cropping work? Revise
  only if needed. After any edit, preview to a fresh path (`-o next.png`) and inspect again.

## Attach and verify

Add `--cover cover.svg` to the planned `prepare --ready`. Galley uses the same pinned resvg,
bundled font and profile conversion and retains the editable source as `cover.svg` in evidence.
Only add `--replace-cover` when the reader explicitly requests replacing a source cover.

In `--summary`, check `cover.origin` is `cover-artwork`, `source_sha256` and `packaged_sha256`
match the preview, `artifact_sha256` matches the packaged PNG, `cover` and `referenced` are true,
and `messages` is empty. Check the canvas and 8-bit profile colour. Fix errors or mismatches;
never drop requested artwork to get a successful build. No second visual review of identical
pixels or preview EPUB is needed.
