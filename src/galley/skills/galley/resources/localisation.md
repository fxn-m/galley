# Download pictures referenced by Markdown

`prepare` reads Markdown pictures locally. For HTTP(S) pictures, including a remote `cover-image`,
use `localise` before building. If a build already refused at `image-processing-failure`, this
is the routine fix only when **all** failures are HTTP(S) `unsupported-location` references.
Article URLs handle images during preparation instead.

## Download once for the document

Respect network permissions and local-only requests. One approval covers the document, not one
question per image. Use the chosen profile and a fresh directory separate from book output.

```
galley localise article.md --profile x4-crosspoint --evidence-dir article.localised --json
```

On exit `0`, read `references` in `galley/localisation/1`. Check the count, locators, hosts,
resolved addresses, transport results, digests, sizes and measured media types. Flag unexpected
sources before using them. The directory holds `images/` and the three files below. Stop here
for a download-only request.

## Return to the build

Use this set together. Keep a working copy of `canonical-document.json` for further edits;
retain its downloaded image locations. Localisation alone consumes no words and needs no token
declaration. Finish any repair and cover work before building.

For one book add `--from-inspection article.localised` to the planned `--ready` command.
Use `--canonical-document COPY` only for additional repairs. For an Inbox candidate keep
`--expected-source-hash` too. The equivalent explicit inputs for a standalone CLI build are:

```
galley prepare article.md --profile x4-crosspoint --output article.epub \
  --inspection-report article.localised/report.json \
  --canonical-document article.localised/canonical-document.json \
  --preservation-baseline article.localised/preservation-baseline.txt --json
```

## If retrieval stops

A refusal leaves no partial set to prepare. Report the cause:

| Boundary | Meaning |
|---|---|
| `no-remote-images` | No remote image references; check the original problem. |
| `unlocalisable-reference` | Not a local file, inline `data:` payload or HTTP(S) URL. Check the named locator. |
| `blocked-image-host` | Unresolved or private, loopback or link-local address. Respect the block. |
| `unretrievable-image` | Transport failed, redirected, exceeded 32 MiB or returned non-image bytes. |
| `unsupported-source-kind` | A live article URL, not Markdown. Return to the article workflow. |
| `output-exists` | Use a fresh directory. Replacing an existing set requires authorised `--overwrite`. |
