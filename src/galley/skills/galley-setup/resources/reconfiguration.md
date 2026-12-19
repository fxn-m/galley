# Edit existing settings

For a preference alone, use [reading preferences](../../galley/resources/customisation.md).
For a structural change or repair, use this instead of the first-run questions:

1. Read `galley.toml` and validate it. If unreadable, resolve access first; preserve the file.
   Briefly show the current folder, reading folders and subfolder choices, cover setting,
   preferences and any X4 overrides. These settings don't choose a reader for a book.
2. Use the requested changes. Ask only for missing decisions. Check new paths and names against
   [the settings guide](workspace-config.md). Turning custom covers on or off edits that key alone.
3. Prepare a minimal diff. Preserve comments, blank lines, table order and unrelated settings
   byte for byte. Return to **Get approval once** in the setup skill for approval, writing and
   validation. A read-only X4 check still needs permission.

## Changes that affect existing books or folders

- **Change the Galley folder:** explain that Galley will look for work, books and delivery history
  in the new location. Ask whether the reader wants to move them separately or start empty.
  Setup neither moves nor deletes existing files.
- **Add or reorder folders:** the first matching folder gets primary credit. Show the effect
  of overlap and respect the order the reader chose.
- **Remove a reading folder:** remove only its `[[inbox]]` table. Leave that directory, prepared
  books, reports, evidence and delivery records untouched.
