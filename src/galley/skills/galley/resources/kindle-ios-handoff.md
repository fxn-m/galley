# Give the reader their Kindle EPUB

Start from the completed Report. For reference, this is the Kindle build from one-source
preparation, **not another step**:

```text
galley prepare SOURCE --profile kindle-ios-personal-documents --ready --json
```

By default, hand over the file in the Workspace's `ready/` directory. Use the reported file;
Galley may reuse bytes or add a suffix. Leave it in place. If the current request or saved
customisation specifies a transfer, check [its scope](customisation.md). Transfer only the
final checked EPUB after requested cover work is complete. Report confirmation or the blocker.

Routine success starts with “It passed Galley's checks.” Use the exact artifact basename as
clickable text and the absolute `artifact.path` as the link target. Then:

> Upload or share this EPUB through your preferred Send to Kindle route.

Submission to Kindle remains user-controlled. Do not contact Amazon or check sync. Sending a
file, seeing it in the library and reading the converted book are separate results. When testing
or diagnosing a problem, follow [Kindle reading checks](device-read.md#kindle-for-ios).

A routine handoff has no proactive **Technical report** link. Follow [the handoff rules](user-facing-communication.md)
for caveats and refusals. Keep `artifact.sha256`, `artifact.byte_size.value`, `profile.id` and
`profile.profile_version` in the Report unless the person asks or files need disambiguating.
