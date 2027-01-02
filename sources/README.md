# Sources of Aspap Serif

Editable sources of release **1.130** (up to 1.128 the family was called Very Peri Serif): outlines, spacing, kerning and OpenType rules of both styles.

| File | What it holds |
|---|---|
| `AspapSerif.designspace`, `AspapSerif-Italic.designspace` | the optical size axis, `opsz` 36–144; **open these** |
| `AspapSerif-Regular.ufo`, `AspapSerif-Italic.ufo` | the letters themselves (UFO 3) |
| `config.yaml` | settings for the Google Fonts builder |

## Inside a UFO

- Outlines are cubic curves on whole units, with nodes at the extremes and at the ends of straight parts.
- The default layer is the drawing for 36 pt. The layer `Display` is the thin drawing for 144 pt. Both have the same
  points, so a node added to one has to be added to the other.
- Glyphs drawn for Aspap Serif are marked violet. Unmarked glyphs are the Latin of Instrument Serif, left as it is,
  and letters assembled from parts: А is a reference to A, ё is a letter and a mark.
- Kerning is kept in groups: `public.kern1.*` for the left letter, `public.kern2.*` for the right one.
- Features are plain text in `features.fea`. `calt` picks the corners of the letters by their neighbours.
- A lookup stands inside the feature that uses it, and the features stand in working order. Glyphs moves stand-alone
  lookups to the front, and the letters then lose part of their substitutions.
- The line `# Automatic Code` in the `kern` feature is an instruction, not a remark: the compiler puts the kerning
  there. Without it the Cyrillic pairs of shared letters lose their values.

## Editors

| Program | What to open | What was tried |
|---|---|---|
| [Fontra](https://github.com/fontra/fontra), free; [Fontra Pak](https://github.com/fontra/fontra-pak) is its application for Windows, macOS and Linux | the `.designspace` file | in Fontra on Linux a node was moved, saved and built into the font; text on screen had the glyphs and positions of 1.128; the redrawn outlines of 1.130 were not opened in it again |
| [FontForge](https://fontforge.org), free | the `.ufo` folder | outlines, both layers and kerning open; it cannot read `features.fea`, so do not export the font from it |
| Glyphs 3, macOS | the `.glyphs` export, see below | compiled back into the same text; not opened in the app itself |
| RoboFont, FontLab | the `.ufo` folder or the `.designspace` file | not tried |

## Building

From the root of the [repository](https://github.com/rahatulyerbolat05-dotcom/Very-Peri-serif):

```sh
python -m pip install -r requirements.txt -r requirements-sources.txt
make sources
```

TTF, OTF, WOFF2 and the files with the size axis appear in `build/sources`. Nothing in `fonts/` or `dist/` is touched.
`make sources` then compares them with release 1.130: glyph order, characters, widths, names, both drawings and text
in 113 OpenType modes. After an intended change it stops and names the glyphs that differ; only the ones you touched
should be in the list. `python3 -I tools/check_sources.py --full --rows 30000` compares every pair and takes longer.

```sh
python3 -I tools/build_sources.py --only glyphs
```

writes `.glyphs` files to `build/sources/glyphs`.

`gftools builder sources/config.yaml` works as well. It writes the files with the size axis to `build/gftools` and calls
the family «Aspap Serif»; the release calls it «Aspap Serif VF».

## What differs from the files of 1.130

The published fonts are made from the masters in `data/release-1.130`. The outlines drawn anew in 1.130 are the same
curves here and there: `data/release-1.130/curves.json`. A font built from these sources has the same characters,
widths, kerning and substitutions. The differences are:

- the release has the same curves converted to TrueType, at most 1.8 units away at 36 pt and in the static files (an em
  has 1000); in the thin drawing the added letters are at most 2.5 units away and the Latin 5.5, because it keeps the
  number of points of the original;
- in the thin drawing the straight strokes of Ø ø × + < ¢ $ ¥ Ħ are really straight; the release bends them by up to
  9 units;
- in the Italic an accent added to Æ or æ in Latin text stands above the letter; in the release it slips to the side;
- the list of alternates, `aalt`, covers more letters;
- a Latin and a Cyrillic letter side by side have no kerning: programs set them as separate runs and never apply it;
- TTF and OTF are lighter, WOFF2 is heavier: 190 KB against 153 KB in the Regular, 124 KB against 113 KB in the Italic.
