# Reading a Send to Kindle EPUB

**Check the converted library item, not just the EPUB.** Amazon lists EPUB as a Send to Kindle
input, but its [troubleshooting guide][errors] describes a particularly important outcome:
**E013/E016 means delivered without reflow or adjustable text size.** Open the item and change
font size before judging the layout. A successful upload, a library entry and a readable book
are three different results.

## Which guidance applies?

- **Send to Kindle** is the personal-document service. Amazon lists the iOS app, web, email
  and desktop among the [submission routes][send]. For web uploads it specifies **200 MB or
  smaller** and says to enable **Add to your library** for downloads to linked devices. For
  [email][email], stay under 50 MB per attachment and at or below 50 MB total ([E007][errors]).
  Neither is a documented iOS share limit. Amazon describes [conversion to Kindle format][convert],
  not an iOS contract to render the original EPUB, its CSS or its image bytes unchanged.
- **Kindle for iOS** is Galley's [personal-document target][profile]. The user submits the
  prepared reflowable EPUB. The profile records one successful Files-to-Kindle share on an
  iPhone 15 Pro, iOS 26.6, Kindle 7.65, UK account. That is one observation, not a timing,
  fidelity or compatibility guarantee. The public iOS submission page was unavailable during
  this review; the route is documented in [Amazon Help][send].
- **Kindle e-readers** need separate checks. [Amazon's notes matrix][notes] includes EPUB and
  lists highlights and text notes for non-stylus iOS and ordinary e-readers, but gives Scribe
  a separate set of handwriting features. A [Scribe handwriting limitation][convert] is not
  evidence that iOS cannot display the content. Identify the [exact model][models], including
  whether it has a colour display. Amazon lists EPUB under **wireless** transfer in its
  [USB guide][usb]; that list does not establish raw EPUB support over USB.
- **Kindle Direct Publishing (KDP)** is for store books. [Amazon's publishing FAQ, question 11][faq]
  explicitly warns that personal files sent **by email** differ from customer copies in features
  and quality. It does not compare every submission route. [Kindle Previewer][preview] can
  expose problems at phone, tablet and e-reader sizes, but its Enhanced Typesetting result
  is not a Send to Kindle test.

## Prepare for conversion

**Start with personal-document guidance.** For conversion failures, check that the file opens
without a password and review [Amazon's language and table guidance][convert]. For compatibility
errors, [Amazon recommends][errors] splitting large tables and removing problematic elements
including SVG, linear-gradient images, multimedia, equations and nested footnotes. These are
troubleshooting steps, not proof that every EPUB containing one will fail. Preserve the original;
try a simpler equivalent in a separate input, one change at a time. Never silently drop a formula,
figure or note to obtain a successful upload.

The following are **authoring recommendations drawn from KDP**, not personal-document limits.

### Images and covers

- [KDP's reflowable image guide][images] recommends at least **60% of screen width** for
  pictures and **80%** for diagrams with text on small screens. These are display proportions,
  not source pixel counts. Give dense figures the available width, then check the smallest
  label. Keep captions and separable text in HTML, supply contextual alt text and use `alt=""`
  for decoration. Distinguish series by labels or line styles as well as colour.
- KDP recommends sRGB and says it converts transparent backgrounds to white. Check light
  strokes against white and dark themes rather than relying on transparency. [Galley][settings]
  rasterises SVG and fits RGB/RGBA PNGs within **1600 × 2560 px** without enlarging them.
  Those are [local choices][choices], not evidence that Amazon preserves alpha, resolution or
  colour. KDP's similar [marketing cover recommendation][cover] concerns a separate store image,
  not a personal-document thumbnail or an inline-image ceiling.

### Layout, tables and code

- Follow [KDP's text guidance][text]: leave body size, line height, colours and margins under
  reader control. Align headings explicitly; use relative spacing, not fixed-height text boxes.
  Try `break-inside: avoid` for a short figure and caption, but keep them understandable apart.
- Prefer [simple HTML tables][tables] to screenshots. Split wide tables into smaller groups
  with repeated headers. Don't depend on the pan-and-zoom table viewer: KDP describes it for
  **Enhanced Typesetting**.
- Keep inline code in `<code>` and listings as text in `<pre><code>`. [KDP documents monospace][text],
  not a safe line length. Its [Enhanced Typesetting reference][css] lists `normal` and `nowrap`
  for `white-space`, not `pre-wrap`; it lists `word-break` as **both supported and ignored**.
  Don't depend on wrapping or horizontal scrolling. Prefer short, syntactically valid lines
  where editing is appropriate. For verbatim examples, preserve indentation and tokens; flag
  any clipped line rather than inserting characters or shrinking the whole book.

### Finding a section and getting back

- Distinguish the reader's **menu** from a **linked contents page** near the front. [KDP][nav]
  describes logical navigation via EPUB `nav epub:type="toc"` or NCX, two levels of nesting,
  and an Amazon-defined start location. Keep key sections reachable within two levels, in
  reading order. Link to visible headings rather than print page numbers. Check deeper links
  and first-open position separately; don't assume the converted menu matches the source.
- For [footnotes][text], use `epub:type="noteref"`, an `aside` marked `epub:type="footnote"`
  and a link back to the exact reference. KDP mentions pop-ups on some devices, including
  Paperwhite; plan for a page jump too. [KDP warns][links] that reciprocal links between
  ordinary sections can trigger unintended note pop-ups.

## Check the result on each target

Use the [Galley observation list][checks] with the same submitted EPUB. Record its SHA-256,
route, date, account region, device, app/OS or firmware version, and settings. The hash
identifies the **input**, not Amazon's output. No submission or device read was performed for
this review.

1. Record acceptance, delay or error separately from library appearance. Compare title,
   author, thumbnail crop and opened cover.
2. At normal and large text sizes, inspect a heading, list, callout, wide table and indented
   listing. Compare the last column, longest token and final punctuation with the source.
3. On iOS, switch light/dark themes and rotate. On e-ink, repeat on the named model; on a
   monochrome screen, check that the diagram still makes sense without hue. Check caption
   placement and label legibility before relying on zoom.
4. From first open, jump to a nested section through the menu and the in-book contents.
   Follow a cross-reference and a footnote, then return. Record missing entries, wrong
   destinations, pop-up versus page jump, and whether the reader regained the original place.

[send]: https://digprjsurvey.amazon.com/csad/help/node/G5WYD9SAF7PGXRNA
[email]: https://digprjsurvey.amazon.com/csad/help/node/G7NECT4B4ZWHQ8WV
[errors]: https://digprjsurvey.amazon.com/csad/help/node/T48rsVm3gY7KeGkKUk
[convert]: https://digprjsurvey.amazon.com/csad/help/node/TWXpUGw76dtEg2VD9P
[notes]: https://digprjsurvey.amazon.com/csad/help/node/TNtSm13k3txFI4EvDV
[models]: https://digprjsurvey.amazon.com/csad/help/node/GK33S847NN4V6Y83
[usb]: https://digprjsurvey.amazon.com/csad/help/node/TCUBEdEkbIhK07ysFu
[faq]: https://kdp.amazon.com/en_US/help/topic/GULSQMHU5MNH4EZM
[preview]: https://kdp.amazon.com/en_US/help/topic/G202131170
[images]: https://kdp.amazon.com/en_US/help/topic/G75V4YX5X8GRGXWV
[cover]: https://kdp.amazon.com/en_US/help/topic/G6GTK3T3NUHKLEFX
[text]: https://kdp.amazon.com/en_US/help/topic/GH4DRT75GWWAGBTU
[tables]: https://kdp.amazon.com/en_US/help/topic/GZ8BAXASXKB5JVML
[css]: https://kdp.amazon.com/en_US/help/topic/GB5GDY7WAJDN9GFK
[nav]: https://kdp.amazon.com/en_US/help/topic/GY3AD8C6C6GAG42N
[links]: https://kdp.amazon.com/en_US/help/topic/GQ6JQ7FM6C72HE4X
[profile]: ../profiles/kindle-ios-personal-documents/requirements/personal-document-conversion.yaml
[settings]: ../profiles/kindle-ios-personal-documents/activation.yaml
[choices]: ../profiles/kindle-ios-personal-documents/behaviour.yaml
[checks]: ../profiles/kindle-ios-personal-documents/observations.yaml
