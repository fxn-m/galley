# Galley my inbox

One pass for X4. Stop for approval before uploading. No watcher or per-book interview.

## Check once

```
galley config validate --json
```

On any configuration refusal, pause for `galley-setup` and resume only after validation exits `0`.
Use the validated workspace throughout. Apply relevant `customisation.instructions` from
[reading preferences](customisation.md), subject to this request and the approval below.

```
galley inbox check --json
```

Read `galley/inbox-check/1`. Report `unavailable` folders as unknown, not empty. For `checked`
folders use each candidate's resolved path and SHA-256, not just its display name. Use matching
Inbox names to explain overlap.

## Prepare new and changed Markdown

For each unambiguous `new` or `changed` candidate, run without further questions:

```
galley prepare RESOLVED_PATH --profile x4-crosspoint --ready \
  --expected-source-hash HASH --json
```

Use the observed hash even on a retry: if the file changed, Galley refuses publication.
Skip the build for `already-ready` books. Inbox preparation never authors Cover Artwork,
regardless of the Workspace setting. Keep source covers or use Galley's plain cover.

- If all failed images are HTTP(S) `unsupported-location` at `image-processing-failure`,
  [download the pictures](localisation.md) once, then repeat the command with all three repair
  inputs. Summarise what came from which hosts.
- Set aside **only that item** for unclear identity (including confusing names or overlap),
  a consequential [repair](worked-repair.md) such as unmatched notes, or any other refusal.
  Retain evidence, explain the problem and collect unresolved decisions together. Keep going.
- [Review each Report](assessment.md). Check previews, engaged interlocks and material caveats,
  including heavily reduced figures. Leave on-device judgements to the reader.

## Show the plans and wait

For each eligible new or already-ready X4 book, use its exact published path:

```
galley deliver READY_ARTIFACT --plan --json
```

Show the finite list: file, device, destination and action. Skip same-name, same-size matches;
explain refusals. A name collision with a different size isn't an upload plan. If replacement
is wanted, re-plan with `--plan --overwrite` and identify the replacement explicitly. If nothing
needs uploading, stop. Otherwise wait for one approval covering only the displayed actions,
including specific permission for each replacement.

## Send approved books separately

```
galley deliver READY_ARTIFACT --json
```

Keep the planned host and destination fixed. Use `--overwrite` only for an explicitly approved
replacement. A changed plan needs fresh approval. One invocation per file, never a shell batch.
Read each `galley/delivery-record/2`:

- `delivered`: a fresh destination listing confirmed the upload.
- `already-delivered`: no upload occurred.
- `unconfirmed` (exit `5`): it may have arrived. Keep the book; start any later attempt with a
  fresh plan rather than retrying automatically.

Report results and stop. For an actual reading test use [device checks](device-read.md).
