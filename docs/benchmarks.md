# Compare reading samples and conversion times

Use [the benchmark script](../scripts/benchmark.py) from a checkout with the pinned tools
installed. It builds synthetic books locally, without contacting a device, website or Amazon.
Use a new directory for `--keep`; omit it to discard the files after timing.

```sh
uv run --locked python scripts/benchmark.py --runs 5
uv run --locked python scripts/benchmark.py --profile x4 --runs 1 --keep sample-x4
uv run --locked python scripts/benchmark.py --profile kindle --runs 1 --keep sample-kindle
```

Each timed operation starts a new `python -m galley` process. The clock includes startup,
external commands, writing the book and evidence, and capturing JSON. Generating the inputs
and interpreting the result are outside the clock. A refusal or a book that did not pass
EPUBCheck stops the run. These are local CLI timings, not upload or device performance.

## What to read

- **Short:** look at the title on the cover, in the library and in the contents. It should
  say “Ferry log: short”, not just the filename stem.
- **Prose:** 30 sections, 600 paragraphs. Change the text size and jump to a late section.
  The repeated text makes this a traversal benchmark, not a storage-size comparison.
- **Technical:** check the list markers and continuation paragraph, the four-column timetable,
  code indentation, the crossed-out word and the note jump and return. Can you see the end of
  the code line? Some firmware ignores the stylesheet.
- **Illustrated:** one 1800 × 1200 chart used 12 times. The first caption should remain;
  `image` should not appear under the other 11 figures. Check the pier labels in the book
  against the previews. This deliberately stresses reuse, not 12 distinct image conversions.

See the [CrossPoint](crosspoint-reading.md) and [Kindle](kindle-reading.md) notes for what
requires a real reader. An EPUBCheck pass doesn't settle how well text or images render.

## Local comparison

X4, macOS, Python 3.14.7, Pandoc 3.10, EPUBCheck 5.3.0. Median elapsed seconds over five
runs per version per command. The original and updated source trees used the same environment,
inputs and full profile ID (`x4-crosspoint`), alternating which version ran first. The original
version predates the benchmark script; use the same sample generator for both versions.

| Operation | Original (`d80bd64`) | Updated (`62c9fa4`) |
|---|---:|---:|
| List profiles | 0.145 | 0.097 |
| Inspect short | 0.215 | 0.171 |
| Inspect prose | 0.370 | 0.295 |
| Inspect technical | 0.223 | 0.180 |
| Inspect illustrated | 0.222 | 0.177 |
| Prepare short | 1.880 | 1.855 |
| Prepare prose | 2.334 | 2.164 |
| Prepare technical | 1.883 | 1.827 |
| Prepare illustrated | 2.244 | 1.918 |

Inspection took about 20% less time. Reusing the chart, its conversion and its previews made
an appreciable difference for the illustrated book. On short builds the external checker still
dominates; the small differences there may be ordinary run-to-run variation. Compare runs on
the same machine rather than treating these numbers as thresholds.

## Assisted preparation, measured separately

Use an ordinary short article in a configured Workspace. In fresh conversations with the same
agent, model, reader and source, request a local book first without custom art, then with it.
Use separate output locations; keep network conditions and existing image caches comparable.
Time from the request to handoff, excluding time waiting for human decisions. For artwork, time
from choosing a direction through viewing the last preview, including generation and tool waits.
Check both books before comparing speed: preservation, EPUBCheck, actionable warnings, and for
custom art, recognition at thumbnail size and fidelity to the writing and profile.

Design targets, not timeouts: under 30 seconds without artwork; 30–60 seconds for artwork and
visual review; 1–2 minutes total with artwork. Normally expect one inspection (localisation can
supply it), one preview round, one full preparation, no artwork-only web requests and no artwork
subagent. Count the final packaging rasterisation separately from the preview render.

From the conversation and tool results count model turns, tool calls (including parallel calls),
inspections, renders, builds and external requests by purpose. Compare bytes returned to the
agent, not just bytes retained on disk. Note repeated lookups, manual transformations and why a
retry was necessary. Report unobserved counts as unknown. Compare several runs and give ranges
before inferring a speedup. No product telemetry or per-book timing files are needed.
