# Aspap Serif

**[СКАЧАТЬ / DOWNLOAD — Regular + Italic, release 1.117](dist/VeryPeriSerif-latest.zip)**

This link serves **1.117**, the release the author keeps for download; it still has the former name, Very Peri Serif. Releases 1.118 to 1.130 are kept separately in `dist/`.
The single working/default branch is `claude/upbeat-faraday-mzabid`.
[Repository and archive guide](docs/repository.md).

Up to 1.128 the family was called Very Peri Serif. *Aspap* (аспап) is the Kazakh word for an instrument: the name continues that of Instrument Serif.
[What the new name changes, release 1.129](docs/release-1.129.md) (in Russian).

[Where to switch on kerning and contextual alternates in Word, InDesign, Illustrator, Figma and CSS](docs/programs.md) (in Russian, with the English menu names).

[Client presentation: PDF, PowerPoint and posters](docs/presentation/README.md).

> A Cyrillic extension of [Instrument Serif](https://github.com/Instrument/instrument-serif): Russian, Kazakh and other Cyrillic alphabets, in the Regular and the Italic.

![Aspap Serif: Regular and Italic](docs/img/header.svg)

Aspap Serif keeps the Latin of Instrument Serif exactly as it is and adds the Cyrillic it lacks. The new letters
are built from the parts of Instrument Serif's own glyphs (its stems, serifs, bowls, terminals and tails) by measured
rules, so that the Cyrillic has the same condensed proportions, contrast and display character as the Latin. Like the
original, it is made for large sizes.

[Русская версия](README.ru.md)

## Download

| | |
|---|---|
| [`dist/AspapSerif-1.130.zip`](dist/AspapSerif-1.130.zip) | everything below with the licence, in one archive |
| [`fonts/ttf`](fonts/ttf) | TrueType, for desktop apps (Windows, macOS, Linux, Figma, Adobe, Office) |
| [`fonts/otf`](fonts/otf) | OpenType CFF, the same design with the cubic curves it was drawn in (install TTF or OTF, not both) |
| [`fonts/webfonts`](fonts/webfonts) | WOFF2 and [`aspap-serif.css`](fonts/webfonts/aspap-serif.css) for websites |
| [`fonts/variable`](fonts/variable) | the family **Aspap Serif VF** with an optical size axis, `opsz` 36–144, for large headlines, TTF and WOFF2 |
| [`docs/specimen`](docs/specimen) | specimen PDF |

Regular and Italic share release **1.130**, dated 2 January 2027. The lines of the added letters are drawn anew with the
curves of Instrument Serif: one curve to a quarter of an arc instead of several pieces. The shapes, the widths, the
spacing and the features are those of 1.129, and a text keeps its length within 0.05 per cent. Seen enlarged, в я ю ы д
of the Regular and я ж в ч of the Italic gain most. The Latin is unchanged; only its thin drawing in the files with the
size axis is smoother.

Since 1.129 the family is called Aspap Serif. Programs see a new family: documents set in Very Peri Serif need the
font replaced once.

Since 1.128 м, л and ч of the Regular stand in a word as dark as the m, v and u of Instrument Serif.

Since 1.127 the letters of the Regular adjust their corners to their neighbours: one part stays full, the other
yields, and almost everywhere one gap of 33 units is kept between them. In the Italic г ғ ү ұ are handwritten
(**ss04** gives the printed г and ғ) and the tailed capitals carry a comma below. The Latin, ь ъ ы and і are not redrawn.

Kerning and contextual alternates (`calt`) have to be on. Word has both switched off by default:
[where to switch them on](docs/programs.md).

[Changes, checks and limits](docs/release-1.130.md) (in Russian).

The author’s own Italic м from 1.118 is kept in [`data/italic-author-em`](data/italic-author-em).
Since 1.126 the default т of the Regular is the printed one; **ss08** gives the three-legged т.

The rounded-arch Cyrillic **л with an exit stroke remains the default in Italic**;
**ss10** and `aalt` retain its previous diagonal form.
[The 1.115 change](docs/el-default-1.115.md).

[Test copy of 1.130](dist/AspapSerif-T1130.zip): two TTFs under
**Aspap Serif T1130**, for installation alongside the main family.
Earlier releases, including 1.117 to 1.128, remain archived under the former name.

The outlines are checked in every build: dents, breaks, kinks, nodes in the middle of an arc, narrow slits at the joins,
lines drawn twice. The places
left on purpose are listed in the release manifest. [How the outlines were cleaned](docs/release-1.120.md) (in Russian).
Nobody has judged them on paper yet.
The family includes complete Cyrillic stress-mark anchors,
full case-order and mixed-partner Italic kerning, opt-in tabular figures, and a revised narrower Italic ж.
The rounded Regular д retains its bowl with a quieter lower loop. [Acceptance and limits](docs/premium-acceptance.md).

## Language support

Latin: the 86 languages of Instrument Serif. Cyrillic: **Russian** and **Kazakh**, Ukrainian, Belarusian, Serbian,
Macedonian, Bulgarian, Rusyn, Tatar, Bashkir, Kyrgyz, Tajik, Mongolian, Chuvash, Ossetian, Udmurt, Komi and others:
92 Cyrillic languages pass the Hyperglot 0.8.1 character and shaping check. That check does not judge the drawing,
and native readers have not yet reviewed the letters outside Russian and Kazakh. Letters for Abkhaz, Kildin and Ter
Sami, Nivkh, Orok, Enets and Church Slavonic are missing.

## OpenType features

| Feature | Regular | Italic |
|---|---|---|
| `kern` | Cyrillic kerning, one gap between the yielding and the full part; every Cyrillic and mixed pair checked in HarfBuzz | Cyrillic kerning, tails below the line kept clear |
| `calt` | the upper left corner follows the letter before, the lower right one the letter after; у shortens its hook after қ ң ц щ | у shortens its hook after қ ң ц щ ү ұ |
| `ss01` | а с е ё from the native ss01 set of a c e ë | the same, from the native Italic set |
| `ss02`–`ss06` | — | д with an ascender, printed т, printed г and ғ, к and ж with an ascender, э from the native c |
| `ss07` `ss08` `ss09` | printed д, three-legged т, older angular tails | — |
| `ss11` | upright lowercase forms | — |
| `tnum` | tabular lining figures; proportional by default | the same |
| `locl` | Serbian and Macedonian: upright lowercase forms, Serbian б; Bulgarian: three-legged т | Serbian and Macedonian forms of г д п т ѓ, Serbian б |
| `frac` `numr` `dnom` | fractions from digits and a slash | the same |
| `sups` `subs` `sinf` | superscript and subscript figures | the same |
| `case` | brackets, guillemets, hyphens, dashes, @ ¡ ¿ raised to the capitals | the same |
| `dlig` | 41 Cyrillic capital ligatures (НЕ ТЕ АЛ ТТ ОО…) and the native ones | the same |
| `aalt` `ccmp` `liga` `ordn` `mark` `mkmk` | native Instrument Serif features | native Instrument Serif features |

## Building

```sh
python -m pip install -r requirements.txt -r requirements-quality.txt
make
```

For 1.130, `make family` reproduces both styles from the masters and curves in
[`data/release-1.130`](data/release-1.130) and the 1.129 archive through `tools/refined_release.py`, then the files with the size axis through `tools/variable_release.py`.
`make` then checks the family, creates proofs and packages
`fonts/`, [`docs/qa`](docs/qa) and `dist/`. `latest_pinned` in `data/params.json` keeps
the download link at 1.117.
Steps and checks: [font/README.md](font/README.md).

Editable sources (UFO, designspace) and how to open and build them: [sources/README.md](sources/README.md).

## Changelog

- 02.01.2027: family 1.130, the lines of the added letters drawn anew with the curves of Instrument Serif; shapes, widths and spacing kept; lighter OTF files.
- 02.01.2027: family 1.129, renamed from Very Peri Serif to Aspap Serif; nothing redrawn or respaced.
- 30.12.2026: family 1.128, м л ч of the Regular as dark in a word as the native m v u; the Italic unchanged.
- 29.12.2026: family 1.127, letters of the Regular adjust their corners to the neighbours with one common gap, a full ear on к, rebuilt tails; handwritten Italic г ғ ү ұ; 51 new characters; files with an optical size axis; errors of the font files fixed.
- 25.12.2026: family 1.126, printed т by default in the Regular with the three-legged т in ss08, narrower Д Ә Ъ in both styles.
- 24.12.2026: family 1.125, sharp beaks on Э Ә, fuller drops on з б, native entry strokes in the Italic, Russian and Kazakh pairs spaced by the rule of the native Latin.
- 24.12.2026: family 1.124, the native slanted entry stroke on г ғ к қ and a notch in в in the Regular, г spaced like н, аз яз тз opened; the Italic unchanged.
- 24.12.2026: family 1.123, a shorter hook of у after қ ң ц щ, Italic capitals spaced like the Regular, tight pairs opened (ОЭ, ӨЗ, Гр, әр); no existing drawing changed.
- 24.12.2026: family 1.122, even spacing after У and under the arm of Г and Ғ, punctuation clear of the Italic tails; no drawing changed.
- 24.12.2026: family 1.121, Cyrillic spacing levelled to the Latin pairs, 120 new characters, fractions and case punctuation, even letter heights at small sizes.
- 24.12.2026: family 1.120, closer upper heads in Italic м, contours of the constructed letters cleaned, new outline rules in the checks.
- 23.12.2026: family 1.119, redrawn ә Ә й Й Ф and Italic ж м, softened corners, Cyrillic spacing, capital ligatures in dlig, upright forms in ss11.
- 23.12.2026: family 1.118, the author’s final Italic м with a round right shoulder; advance, bearings, kerning and all other glyphs retained.
- 11.11.2026: family 1.117, the author’s SVG becomes Italic м; advance and layout retained, left bearing derived from the new contour.

- 10.11.2026: family 1.116, rounder upper terminals in eleven Italic glyphs and a new я ear; original м and all kerning retained.
- 27.10.2026: family 1.115, the arched Italic л becomes the default; previous diagonal form retained in ss10/aalt.
- 26.10.2026: family 1.114, arched Italic л added as an ss10/aalt alternate.
- 25.10.2026: frozen family 1.113, exact redundant-point cleanup and full author metadata.

- 25.10.2026: family 1.112, remove the transverse donor seam in Italic ч.
- 25.10.2026: family 1.111, first repair batch for the pointed Italic ц/щ/ң tail joins.
- 22.10.2026: family 1.110, wider default Italic г/ғ with unchanged stem weight.
- 21.10.2026: family 1.109, Regular я crown and Italic я stem/terminal corrections.
- 21.10.2026: family 1.108, complete glyph curve audit and reviewed corrections in both styles.
- 21.10.2026: family 1.107, the complete right-foot edge of Regular я redrawn as one convex curve.
- 21.10.2026: family 1.106, remaining kink removed from the inner edge of the right foot of Regular я.
- 21.10.2026: family 1.105, both leg-to-bowl shoulders of Regular я smoothed without changing its metrics.
- 21.10.2026: family 1.104, both donor seams of italic я smoothed without changing its metrics.
- 21.10.2026: family 1.103, italic я lower bowl strengthened from 9 to 15 units without changing its advance.
- 21.10.2026: family 1.102, consistent italic г/ғ, restored round bottom of д, rebuilt kerning and regression proofs.
- 21.10.2026: family 1.101, default italic г from the native Serbian body without the macron; locl and ss04 retained.

- 20.10.2026: family 1.100, stress marks, native hinted homoglyphs, tabular figures, broader Italic kerning, optical review and immutable archives.

- 20.10.2026: one release archive, OTF and web fonts next to TTF; licence and authors files checked.
- 19.10.2026: Regular 1.016, straight edges and fairing; Regular and Italic linked as one family.
- 17–20.10.2026: Italic test builds I001–I026.
- 17.10.2026: Regular 1.000, first release; 1.001–1.015 spacing, kerning and outline polish.

Every decision is recorded in [CLAUDE.md](CLAUDE.md); older notes in [docs/history.md](docs/history.md).

## Acknowledgements

Instrument Serif was designed by [Rodrigo Fuenzalida](https://rfuenzalida.com) with direction from
[Jordan Egstad](https://egstad.com), [JD Hooge](http://jdhooge.com/) and [Jack De Caluwé](https://jackdecaluwe.com/) on
behalf of [Instrument](https://instrument.com). The Cyrillic extension is by [Yerbolat Rakhatuly (DEW)](https://github.com/rahatulyerbolat05-dotcom).
The Cyrillic de of the Regular is a modified outline of [Cormorant Garamond](https://github.com/CatharsisFonts/Cormorant)
by the Cormorant Project Authors. Aspap Serif is not made or endorsed by Instrument.

## AI disclosure

The Cyrillic outlines, spacing and kerning were made with the assistance of AI systems (Anthropic Claude, OpenAI Codex)
under the direction of the author, who wrote the brief, selected and corrected designs, and drew some of them.
Release 1.100 was independently checked by the assistant at the author’s request; platform limits are recorded in the acceptance report. The Latin
is Instrument Serif, unchanged. Details: [FONTLOG.txt](FONTLOG.txt), [font/ai-disclosure.json](font/ai-disclosure.json).

## License

This Font Software is licensed under the SIL Open Font License, Version 1.1 ([OFL.txt](OFL.txt)). This license is
available with a FAQ at: https://openfontlicense.org

## Reusable Cyrillic-extension workflow

The methods, successful techniques and failure controls are saved as the
[Claude Code / Codex skill](skills/ofl-cyrillic-extension/README.md), with a
[standalone instruction](docs/cyrillic-extension-playbook.md) and
[portable installation ZIP](dist/skills/ofl-cyrillic-extension-1.0.0.zip).
It derives a new font model from each input instead of copying the geometry of this font.
