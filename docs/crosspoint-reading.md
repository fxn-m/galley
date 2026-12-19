# Reading an EPUB on the Xteink X4 with CrossPoint

**Check the firmware first.** Galley's [X4 profile 0.5.0][profile] still targets the original
X4 running [1.4.1][release14], the firmware tested on hardware. The latest official release
at review was [2.1.0, 15 December 2026][release21]. Findings for [v1.5.0][release15] and
2.1.0 come from release notes and selected parts of the tagged source, not full firmware
reviews or new device reads. Compare with the original X4, not the X4 Pro or Classic.

## Images and covers

- **Prefer 8-bit PNG or baseline JPEG.** The [1.4.1 decoder selector][formats14] uses the file
  extension. Match it to the bytes. On hardware, [8-bit PNGs][png] of all five colour types
  rendered; tested 16-bit PNGs gave placeholders. [Progressive colour JPEG][jpeg] looked
  distorted: the [decoder][jpeg14] uses only low-resolution DC data. [2.1.0 still does][jpeg21].
  Its [PNG depth check][png21] also allows 1/2/4-bit greyscale and indexed PNG, not 16-bit.
- **Check the library thumbnail and opened cover separately.** On [1.4.1][reads], the OPF
  cover worked while an SVG wrapper was blank. [WebP and SVG content failed too][media].
  [Galley][settings] rasterises SVG, uses XHTML `<img>` for the cover and prefers 8-bit
  greyscale PNG when converting. [2.0.0 added non-interlaced GIF][release20]; [2.1.0 uses
  only the first frame][gif]. That doesn't extend the profile's verified formats.
- **Read the smallest label.** Galley [fits images within 480 × 800 without enlarging them][settings].
  That's the panel size, not a decoder limit. [Margins and the status bar][viewport] leave less
  room, so [the parser can shrink the image again][fit]. Use the four-level greyscale preview
  to check that series remain distinct without colour,
  put conclusions in prose and supply useful alt text: [the fallback][alt] can show
  `[Image: …]` or skip an image with no alt.

## Layout and lists

- **Keep essential text outside page markers.** Both [1.4.1][skip14] and [2.1.0][skip21]
  skip content marked `role="doc-pagebreak"` or `epub:type="pagebreak"`. That's different
  from [2.1.0 CSS breaks][css] before or after a block.
- **Check meaning, not just missing words.** In [1.4.1 reads][checks], [cells became numbered
  paragraphs][cells], code ran together and deleted text looked current. In 2.1.0 the parser
  [preserves `<pre>` whitespace by default][pre] and [handles `<del>`][del]. Its [grid limits][grid]
  are four columns, 160 words and 2,048 text bytes per row; even smaller rows can [stack if
  too narrow][stack]. Prefer simple tables. Check header/value pairs, indentation and deletions
  again at large type.
- **Check every sequence that depends on order.** [1.4.1 inserts a bullet for every `<li>`][li14].
  [Galley's numbering check][numbering] flags lists starting elsewhere than 1 or using
  non-decimal styles, not ordinary `1, 2, 3`. On [1.4.1 hardware][reads], `<li><p>…` left the
  bullet alone; inline text stayed beside it. For X4, [Galley puts the opening text of simple
  loose items directly inside `<li>`][lists], keeping later paragraphs, nested lists and ordered
  list attributes intact. Items with complex openings such as notes or raw markup keep their
  paragraph wrappers. [v1.5.0 announced bullet alignment changes][release15].
  [2.1.0 keeps the marker with a child block][loose] and [counts ordered items in decimal][li21].
  Verify restarts, Roman numerals and nesting; don't flatten meaningful paragraphs as a workaround.

## Navigation and notes

**Link the table of contents to real section headings.** A matching anchor can force a fresh
page in [1.4.1][toc14] and [2.1.0][toc21]; heading rank alone isn't the trigger. [Galley uses
three levels][settings] because a reader preferred the fuller contents to a single entry.
That comparison didn't test deeper headings or establish a firmware maximum.

Keep these four counts separate:

- **Bytes per internal link.** [Galley allows **95 UTF-8 bytes**][href] for the complete
  `path#fragment`: [1.4.1's 96-byte field][buf14] [reserves one byte for NUL][copy]. A
  96-byte link can be truncated and now fails the X4 check. [v1.5.0 still has 96][buf15];
  [2.1.0 has 256][buf21] and [rejects targets of 256 bytes or more][targets]. This is the
  in-text link path, not the [separate contents parser][nav].
- **Anchors per chapter.** Galley [reports above 1,024][anchors], [counting every element
  with an ID][counts]. The [1.4.1 parser][ids14] and [2.1.0 parser][ids21] exempt contents
  targets from the cap and skip ordinary span IDs. Prefer a heading or paragraph target.
- **Recorded links per block.** [Galley refuses above 128][block] as a safety margin. On
  1.4.1, 256 in one block survived and 257 crashed; 512 spread across blocks survived.
  These are observations, not a portable firmware limit.
- **Notes per rendered screen.** [1.4.1][page14] and [2.1.0][page21] cap entries at **16**.
  The latter's 32 link rectangles aren't 32 notes: [selection matches entries to rectangles][select].
  [Only 16 of 20 appeared on hardware][screen]. Ordinary internal links compete for slots;
  Galley [strips cross-reference destinations when it recognises notes][strip] but cannot
  predict screen boundaries.

**Verify the landing and return.** [Galley puts each note in its own file][notes] because
same-file notes misdirected in [1.4.1 reads][reads]. It omits backlinks; [short Back][back]
restores the saved position. On the same EPUB, record firmware, font, margins and image mode.
Jump to a nested section, follow the last reference on a crowded screen, compare the note
number and press Back. Repeat at a different text size. To check the byte boundary on 1.4.1,
compare 95- and 96-byte links to distinct notes well past the first page of a chapter.

[profile]: ../profiles/x4-crosspoint/profile.yaml
[settings]: ../profiles/x4-crosspoint/activation.yaml
[reads]: ../profiles/x4-crosspoint/behaviour.yaml
[checks]: ../profiles/x4-crosspoint/observations.yaml
[media]: ../profiles/x4-crosspoint/requirements/image-media-type.yaml
[png]: ../profiles/x4-crosspoint/requirements/png-decoding.yaml
[jpeg]: ../profiles/x4-crosspoint/requirements/jpeg-decoding.yaml
[href]: ../profiles/x4-crosspoint/requirements/footnote-href-length.yaml
[anchors]: ../profiles/x4-crosspoint/requirements/anchors-per-chapter.yaml
[block]: ../profiles/x4-crosspoint/requirements/recorded-links-per-block.yaml
[screen]: ../profiles/x4-crosspoint/requirements/footnotes-per-screen.yaml
[lists]: ../src/galley/transforms/list_markers.py
[numbering]: ../src/galley/document/ast_reading.py#L253-L261
[counts]: ../src/galley/epub/link_facts.py#L19-L34
[strip]: ../src/galley/transforms/links.py#L220-L230
[notes]: ../src/galley/transforms/notes.py#L1-L11
[release14]: https://github.com/crosspoint-reader/crosspoint-reader/releases/tag/1.4.1
[release15]: https://github.com/crosspoint-reader/crosspoint-reader/releases/tag/v1.5.0
[release20]: https://github.com/crosspoint-reader/crosspoint-reader/releases/tag/2.0.0
[release21]: https://github.com/crosspoint-reader/crosspoint-reader/releases/tag/2.1.0
[formats14]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/converters/ImageDecoderFactory.cpp#L14-L39
[jpeg14]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/converters/JpegToFramebufferConverter.cpp#L425-L456
[jpeg21]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/converters/JpegToFramebufferConverter.cpp#L566-L599
[png21]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/converters/PngToFramebufferConverter.cpp#L260-L264
[gif]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/converters/GifToFramebufferConverter.cpp#L439-L442
[viewport]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/src/activities/reader/EpubReaderActivity.cpp#L825-L843
[fit]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L593-L605
[alt]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L694-L711
[skip14]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L722-L731
[skip21]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L2214-L2224
[css]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/css/CssParser.cpp#L1115-L1120
[cells]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L407-L427
[pre]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L1665-L1668
[del]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L57-L63
[grid]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.h#L170-L173
[stack]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L1370-L1390
[li14]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L823-L833
[loose]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L1005-L1014
[li21]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L2356-L2382
[toc14]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L143-L160
[toc21]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L465-L481
[buf14]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/FootnoteEntry.h#L5-L10
[copy]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L758-L759
[buf15]: https://github.com/crosspoint-reader/crosspoint-reader/blob/v1.5.0/lib/Epub/Epub/FootnoteEntry.h#L5-L10
[buf21]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/FootnoteEntry.h#L5-L13
[targets]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/ParsedText.cpp#L718-L725
[nav]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/parsers/TocNavParser.cpp#L123-L145
[ids14]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L309-L329
[ids21]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/parsers/ChapterHtmlSlimParser.cpp#L1595-L1616
[page14]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/lib/Epub/Epub/Page.h#L77-L88
[page21]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/lib/Epub/Epub/Page.h#L128-L163
[select]: https://github.com/crosspoint-reader/crosspoint-reader/blob/2.1.0/src/activities/reader/EpubReaderFootnoteSelectActivity.cpp#L24-L38
[back]: https://github.com/crosspoint-reader/crosspoint-reader/blob/1.4.1/src/activities/reader/EpubReaderActivity.cpp#L366-L373
