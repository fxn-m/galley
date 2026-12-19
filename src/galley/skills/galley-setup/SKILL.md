---
name: galley-setup
description: Set up Galley, fix missing or wrong-version tools, or change the Galley folder, reading folders or CrossPoint connection.
---

# Set up Galley

**Just remembering a preference?** Use [reading preferences](../galley/resources/customisation.md)
instead. Validate the settings and save the requested change without checking tools or asking again.

## Check first, without changing anything

If setup interrupted a book, say “Galley needs setting up first.” Check the platform and run all
four [tool checks](resources/dependencies.md) before asking questions. Plan exact fixes, including
any needed npm or Java installation. Keep routine checks quiet.

Find `galley.toml` using [the settings guide](resources/workspace-config.md).

- **Existing file:** [edit existing settings](resources/reconfiguration.md) instead of asking
  first-run questions. For a tools-only fix, leave valid settings alone. Skip to approval if
  changes are needed; otherwise finish with validation.
- **Missing file:** use the first-run choices below.

## First run: ask only what's missing

Ask “Which readers will you use: **Kindle for iOS**, **Xteink X4**, or **both**?” only if the
request leaves this open. The answer scopes setup; neither save it nor use it to choose a conversion
profile. Skip the last three rows for Kindle alone.

Unless already decided, offer **All recommended defaults** or **Customise** alongside the reader
choice. Keep answers already given. If they choose defaults, accept the remaining defaults without
further questions. For custom settings, ask only what should differ, in batches of at most three questions.

| Setting | Ask if needed | Recommended |
|---|---|---|
| `workspace` | Where should the Galley folder live? | `~/Documents/Galley` |
| `inboxes` | Which folders hold your reading? | `inbox` inside the Galley folder |
| `recursion` | Include subfolders? | no (`false`) for each folder |
| `covers` | Do you want custom covers? | no |
| `host` | What's your X4's CrossPoint address? | `crosspoint.local` |
| `destination` | Where on the X4 should books go? | `/` |
| `probe` | Check the X4's status once, read-only? | no |

For choices and approval, use the native structured-question tool if available in this mode;
otherwise use ordinary chat without changing modes. Follow its schema: short headings, recommended
option first, one consequence per choice, single selection unless supported otherwise. Use built-in
free text or chat for names and paths; avoid duplicating a built-in “Other”.

## Get approval once

Check folder names and paths against the settings guide. Show one concise proposal:

- “All required tools are ready” or every change, with exact commands, download URLs and digests,
  destinations, wrappers, replacements and PATH or shell edits.
- On first run, the selected readers, Galley folder, each reading folder in order (name, path
  and subfolders), covers and applicable X4 settings. Always list everything you'll create or
  change and any requested status check.
- Full TOML under **Technical details** only for customised first runs or on request. For edits,
  show a diff instead.

Ask separately: **Proceed / Revise / Cancel**. Only **Proceed** authorises the listed installs and
writes. Respect additional host approvals. Revise the plan and ask again on changes; cancel stops.

## Apply and verify

1. Run the approved installation commands yourself. In a fresh environment rerun all four probes
   after changes. On failure, report the exact blocker and stop before writing settings.
2. For approved folder or settings changes, create only the Galley folder and approved paths
   within it: `work/`, `ready/`, `ready/evidence/`, `delivery/` and the default `inbox/`.
   Never move or delete files. Write `galley.toml` yourself. Start a new file with `version = 1`,
   `cover-artwork = true` only for custom covers, then one `[[inbox]]` per folder in order.
   For X4 omit default connection values; include `[x4-crosspoint]` only for overrides.
3. Run `galley config validate --workspace WORKSPACE --json`. On exit `3`, read `refusal.boundary`
   and `refusal.summary`, correct within approval and validate again. Only exit `0` completes setup.
4. Only for X4 with explicit permission, run `galley device status --workspace WORKSPACE --json`
   once. Report `device-unavailable` separately; it leaves valid settings valid.

Say setup is complete and resume the original request in `galley` with the validated folder.
