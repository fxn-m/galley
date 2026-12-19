---
name: galley
description: Prepare Markdown, web articles or a Galley inbox for Kindle or X4. Inspect sources, audit EPUBs, explain reports, repair documents, hand off books, check device reads or remember reading preferences.
---

# Galley

Read [how to talk to the reader](resources/user-facing-communication.md) before the first update.
Use ordinary language. Say what changes for the reader, not which commands you ran.

## Make a book from one file or article

1. **Check settings.** Run `galley config validate --json` before reading the source or listing
   profiles. On any configuration refusal (including `workspace-configuration-missing`), pause
   for `galley-setup`. Resume the same request only after validation exits `0`. Use that result;
   keep the same `--workspace` on commands that accept it. Apply
   [reading preferences](resources/customisation.md) from `customisation.instructions`;
   the current request wins.
2. **Choose the reader.** Run `galley profiles list --json`. Use **Kindle for iOS** for
   `kindle-ios-personal-documents` and **Xteink X4** for `x4-crosspoint`. Keep ids and observed
   phone models out of the conversation. If this request explicitly names Kindle or X4, state
   the choice and proceed without another question, even after setup. If it names no target,
   offer those labels, ask the user to choose and wait. Workspace configuration, setup answers,
   available hardware, prior runs, source content and list order cannot choose for them.
3. **Inspect once, then build.** Follow [one-source preparation](resources/assisted-preparation.md)
   through handoff. Keep the original untouched. Use this same path for a requested repair.
   Create requested [cover artwork](resources/cover-artwork.md) directly from the writing.
   The reader submits to Kindle. Sending to X4 needs separate approval of the actual plan.

## Other requests

- **“Galley my inbox”:** follow [the Inbox run](resources/galley-my-inbox.md) instead. One check,
  no per-file questions for routine books, one approval for the displayed X4 plans.
- **Check only:** use the requested profile (ask if missing). For Markdown or a live article URL,
  run `galley inspect SOURCE --profile PROFILE --json`. For an existing book, run
  `galley audit EPUB --profile PROFILE --json`. Explain the findings and stop. Audit can exit `0`
  with unmet requirements.
- **Download Markdown pictures:** follow [localisation](resources/localisation.md). Stop at the
  saved files unless asked to build.
- **Hand over a published book:** check settings as above and use its completed Report. Follow
  [Kindle handoff](resources/kindle-ios-handoff.md) or [X4 delivery](resources/x4-delivery.md)
  for that target without rebuilding.
- **Remember or change a preference:** use [reading preferences](resources/customisation.md)
  directly. An explicit request to remember something needs no second confirmation.
- **Test a book on the device:** use [reading checks](resources/device-read.md). Only a human
  who read the book can give a Reading Verdict.

## Read the result

Use `--summary` for assisted inspection and preparation, `--json` for full Reports and other
commands. Read compact Report facts, not just the exit code. See
[commands and refusals](resources/cli-contract.md) for options and
[Report fields](resources/report-fields.md) to interpret a result. For
`dependency-unavailable` or a missing Pandoc, Defuddle, EPUBCheck or resvg inside another refusal,
use `galley-setup` and resume when all four work.

Follow [the review checklist](resources/assessment.md) to judge previews and flag problems that
matter for reading. Leave device questions open. Write an assessment only when a later eval or
device-read needs one. Do not write a technical report, helper script, or extra note on a routine run.
