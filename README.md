<p align="center">
  <img src="./assets/galley-logo.png" alt="Galley" width="200">
</p>

# Galley

Galley turns web articles and Markdown into EPUBs for two reading workflows:

- **[Xteink X4 with CrossPoint](docs/crosspoint-reading.md):** prepare a book and optionally
  send it over your local network. The profile targets firmware 1.4.1; the reading guide
  explains what changed in newer versions.
- **[Send to Kindle](docs/kindle-reading.md):** prepare an EPUB for you to share with Kindle.
  The profile is based on Kindle for iOS. Amazon converts the file, so check the result on
  the device you read on.

Tell your agent what you want to read, or [use the CLI directly](#using-the-cli).

## Inspiration

With web extractors such as [Defuddle](https://github.com/kepano/defuddle), and converters such as [Pandoc](https://pandoc.org/), turning Markdown or a URL into a valid EPUB is straightforward.

But _valid_ is not the same as _readable_: hierarchy, code, tables, footnotes, images, callouts, and navigation are where generic conversion starts to fall apart.

E-ink readers are wonderfully opinionated little machines. A book can pass [EPUBCheck](https://www.w3.org/publishing/epubcheck/) while its footnotes fail, its images disappear,
or its content is silently lost on the device in your hand.

Galley sniffs those quirks out: device behaviour lives in profiles, tooling flags violations, your agent can make surgical repairs, and uncertain calls stay with you.

## Quick start

Install Galley from GitHub with [uv](https://docs.astral.sh/uv/):

```sh
uv tool install "git+https://github.com/fxn-m/galley.git"
galley skill install
```

The last command installs Galley's two Agent Skills:

- `galley-setup` handles the first conversation
- `galley` runs the main workflow

Galley is tested on macOS. Linux and Windows support is currently experimental.

## First run

Open your coding agent and say:

```
Set up Galley.
```

The Setup Skill first checks Galley's pinned dependencies. If anything is absent or at another
version, your agent chooses the exact installation route for your machine, shows the complete plan
once, then performs and verifies it after your approval.

Then try:

```
Galley the-silmarillion.md for my X4.
```

Or, for an article on the web:

```
Galley https://mitchellh.com/writing/my-ai-adoption-journey for Kindle.
```

Or, for a reading folder:

```
Galley my inbox.
```

The main skill checks what is new, prepares the straightforward books, keeps useful evidence when
something needs attention, and shows you exactly what it wants to deliver before asking for one
approval.

## Using the CLI

With the tools installed, build a book without an agent or a configured folder:

```sh
galley prepare article.md -p x4 -o article.epub --brief
galley prepare https://mitchellh.com/writing/my-ai-adoption-journey -p kindle -o essay.epub --brief
```

`-p` selects the reader. `x4` and `kindle` are shortcuts for `x4-crosspoint` and
`kindle-ios-personal-documents`. `-o` names the output. To publish to your configured
Galley folder instead, replace `-o article.epub` with `--ready`. Neither option sends a book.

`--brief` shows the result and what to look out for. Omit it for details or use `--json`
for automation. The build still saves a full report and previews beside the book, e.g.
`article.galley/report.json`. To check a source or an existing EPUB without building:

```sh
galley inspect article.md -p x4 --brief
galley audit article.epub -p x4 --brief
```

For a shorter JSON review use `--summary` on `inspect` or `prepare`. It includes warnings,
open checks and, after a build, the book path, preservation, EPUBCheck and cover facts. Use
`--json` for the full Report. To reuse a successful inspection without parsing or fetching the
source twice, save it with `inspect --evidence-dir DIR` and give `prepare` the same source,
profile and `--from-inspection DIR`. This also accepts a `localise` directory. Galley still
checks the source, profile and baseline before using the retained document.

**Markdown with web images?** A Markdown build never downloads them implicitly. Ask your
agent to download the pictures, or follow the [localise example](src/galley/skills/galley/resources/localisation.md).

**Want a better library title?** Set `title` in Markdown front matter. Otherwise Galley uses a
single, straightforward opening `# Heading`, then falls back to the filename. This also
sets the plain cover title and the name used with `--ready`. Simple wiki-linked author names
like `"[[Ada Lovelace]]"` appear as `Ada Lovelace` in the byline without changing the note.

### Preview and attach your own cover

```sh
galley cover preview cover.svg -p x4
galley prepare article.md -p x4 --cover cover.svg -o illustrated.epub --brief
```

Open `cover.preview.png` before building. From left to right it shows the prepared pixels,
the X4 four-level simulation (omitted for Kindle), and a library thumbnail. Use `-o` to
choose a fresh preview path. The simulation approximates contrast, not the firmware's layout.

Use a self-contained SVG with matching `width`, `height` and `viewBox` (480 × 800 for X4,
1600 × 2560 for Kindle). Use SVG presentation attributes, the bundled Atkinson Hyperlegible
Regular face or original paths. Both commands use the same pinned resvg and profile conversion.
`--cover` names a local file, even for a URL, and also works with `--ready` or repair inputs.
The evidence keeps `cover.svg`; the EPUB gets the checked PNG. To deliberately replace a
source `cover-image` in the book, add `--replace-cover`. Neither input is edited.

## Reading preferences

Ask your agent to remember recurring choices, such as a cover style or a handoff destination.
It saves them in your Workspace's `galley.toml` and applies them on later runs:

```toml
[customisation]
instructions = """
Use restrained geometric artwork for custom covers.
"""
```

The agent may offer to remember useful repeatable requests; one-off requests stay one-off until
you agree. Explicit requests to remember a preference save it directly. Instructions for the
current document override saved preferences without changing them.

`galley config validate --json` exposes this text for the agent to read. The CLI validates the
section but does not execute instructions or perform transfers itself.

## How it works

Your agent starts by inspecting the source. If the conversion is routine, it prepares the book. If
meaning or structure needs repair, it makes a separate, reversible repair and will ask you before
making an ambiguous editorial choice.

Underneath that conversation, Galley applies only the changes selected for the reading device,
builds an EPUB3, and checks the finished book. It leaves a plain record of what changed, what was
measured, and what still needs an agent or a person to judge.

The original source is never edited. Network access is explicit, and delivery to an X4 stays on
the local network.

For repeatable test books and before/after timings, see [the reading benchmarks](docs/benchmarks.md).

**Galley is very much a work in progress.**

MIT licensed.
