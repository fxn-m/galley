# Galley command reference

`inspect` and `prepare` accept `--summary` for compact JSON: source identity, warnings, fired
and outstanding observations, engaged interlocks and, after a build, `path`, `conformance`,
preservation and cover checks. Read the full `report.json` under `evidence` for details. The
summary is a view, not a repair input. `--json` on `inspect`, `prepare` and `audit` prints the
full Report (`galley/report/1`). Use `--help` for full syntax; `-p x4` and `-p kindle` work too.

## Choose by task

`SOURCE` means a local Markdown path or a live article URL, not a local HTML file.

| Command | Result |
|---|---|
| `galley profiles list` | Available reader profiles. |
| `galley profiles show PROFILE` | Full profile including `activation.cover_artwork.value`. |
| `galley cover preview FILE.svg -p PROFILE --json` | One new `FILE.preview.png` or `-o PATH`, plus renderer facts and SVG/PNG hashes. No book. |
| `galley inspect SOURCE --profile PROFILE` | What the source contains and what may happen in a build. Writes nothing unless asked. |
| `galley prepare SOURCE --profile PROFILE --ready` | An audited EPUB3 and its evidence in the Galley folder. |
| `galley audit EPUB --profile PROFILE` | Checks an existing book without modifying it. |
| `galley localise SOURCE --profile PROFILE --evidence-dir DIR` | Downloads Markdown images. Returns `galley/localisation/1` and saves a Report and repair inputs in `DIR`. |
| `galley config validate` | Resolves settings including saved preferences. No folder scan or writes. |
| `galley inbox check` | Checks each reading folder once. No builds. |
| `galley device status` | Reads CrossPoint status without touching books. |
| `galley deliver READY --plan` | Checks the device and destination without uploading. Omit `--plan` only for an authorised action. Each call records `galley/delivery-record/2`; older v1 records remain valid. |
| `galley skill install` | Installs both matching skills. `--force` replaces only their two directories. |
| `galley skill uninstall` | Removes only unchanged installed files and reports what's retained. No force option. Both skill commands accept `--target PATH`. |

## Paths and evidence

- `--workspace PATH` overrides `GALLEY_HOME`, then `~/Documents/Galley`, for settings, Inbox,
  device, delivery and `prepare --ready` commands.
- `inspect --evidence-dir DIR` saves `report.json`, `canonical-document.json`,
  `preservation-baseline.txt` and, for an extracted article, `extraction.html`.
- `prepare --cover FILE.svg` attaches [local artwork](cover-artwork.md) from the working directory
  on any route. `--replace-cover` additionally permits replacing source cover metadata, not files.
- `prepare --from-inspection DIR` reuses `inspect` or [localise](localisation.md) evidence;
  add `--canonical-document COPY` for a [repair](worked-repair.md). Alternatively pass
  `--inspection-report`, `--canonical-document` and `--preservation-baseline` together.
  `--expected-missing-tokens FILE` accepts a UTF-8 JSON object of exact word tokens and allowed
  missing counts; by default none are allowed.
- For Inbox builds, `--expected-source-hash HASH` checks the observed SHA-256 before and after
  acquisition. A mismatch blocks publication.
- `--ready` owns its paths and is immutable. Only for a named CLI output, **replace** `--ready`
  with `--output PATH`. Its evidence directory defaults to the output stem plus `.galley`;
  `--evidence-dir DIR` changes that location. Keep it separate from inputs (`output-is-input`).
- `--report-out PATH` saves an extra Report for `inspect`, `prepare` or `audit`. `--overwrite`
  permits replacing command-owned outputs, including an existing localisation set on `localise`.
  It can't replace inputs, an audited EPUB or a Ready book.

## CrossPoint options

`--host HOST[:PORT]` overrides the configured address for one status or delivery call.
`--timeout SECONDS` must be finite and positive (defaults: status 3, delivery 30).
`deliver --destination DIR` overrides the absolute device folder. A same-name, same-size file
means `already-delivered`, even with `--overwrite`. A different size requires
[explicit replacement approval](x4-delivery.md) before an overwrite.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | Completed. Check requirements separately on audit. Inspection projections don't guarantee a successful build. |
| `2` | Syntax error, such as incomplete repair inputs. No Report. |
| `3` | Refused. Read `refusal.boundary`, summary, stage and supporting facts, including any inference. |
| `4` | Internal error. No candidate EPUB published. |
| `5` | Delivery unconfirmed. The book may have arrived; use a fresh plan for any later attempt. |
