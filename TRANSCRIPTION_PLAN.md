# Transcription plan and progress (Chinese sources)

**All 58 cited Chinese/Japanese sources now have an archive in this repository; no batch is
outstanding.** Two reading routes are used, and the index labels every row with the mark it earned.

- **`verified` (47)** — read page by page: render each page at 300 dpi, read the page, write what is
  printed, rebuild tables cell by cell, keep what is illegible marked as illegible. Nothing is quoted
  from a machine-extracted file.
- **`page-image` (10)** — added 2026-12-22 with their publisher PDFs, and re-read on 2026-12-24 after
  the OCR layer of those scans was found to drop **every Arabic numeral** (a sentence printing
  「这 27 例」 came out as 「这 例」). All ten were therefore rendered at 300 dpi and read as page
  images: the numerals in the files now come from the printed page, and each file's English section
  lists them so they can be checked at a glance. The prose in these ten is condensed rather than
  verbatim, which is the one difference from a `verified` file.
- **`abstract-only` (1)** — [76], a 1987 Japanese paper: only the PubMed abstract could be obtained.

## Definition of done for one paper (`verified`)

1. Every page of the article appears, with `<!-- p.N -->` and the printed page number;
2. Chinese characters per printed page ≥ 700 (normal range for these two-column issues: 900–1500).
   Below that the page is re-read before the file is accepted — the check exists because the
   text-layer extraction typically produced 200–450 per page by dropping numbers;
3. Tables are rebuilt with explicit rows and columns; `±` is labelled SD or SE; figures are described
   (number, caption, readable axis labels only), never redrawn from imagination;
4. A closing section `本文可用事实` lists every number the manuscript relies on, each next to the table
   cell it came from;
5. Any disagreement between the transcription and the manuscript is listed as `与稿件差异` instead of
   being edited silently;
6. When the issue prints two articles on one page, the other one is marked so it cannot be
   cross-quoted.

For a `page-image` file, points 1, 3, 5 and 6 apply as above; point 2 is replaced by "every printed
numeral on every page was read off the rendering", and point 4 is carried by the English section.

## Coverage: 58 cited, 58 archived

| | count | what it means |
|---|---|---|
| cited Chinese/Japanese sources | 58 | numbered as in the manuscript and in the reference list |
| archived | 58 | one folder each: `notes.md` plus `source.pdf` (49) or `pages/` scans (8); 76 has the abstract only |
| — of which `verified` | 47 | transcribed page by page, numbers checked cell by cell |
| — of which `page-image` | 10 | numbers read off 300 dpi page images; OCR layer of the scan drops all numerals |
| — of which `abstract-only` | 1 | PubMed abstract only |
| `no archive` | 0 | — |

## The ten `page-image` entries

| # | source | pages | state of the scan |
|---|---|---|---|
| 144 | Xue Chongcheng, phantom limbs and phantom meridians from the stumps of 25 patients (1978) | 5 | numerals dropped throughout; 25 cases / 35 stumps / 87 sessions read off pp. 63–67 |
| 152 | Institute of Acupuncture and Meridian, Academy of TCM et al., objective indices of pain during PSL (1977) | 1 | numerals dropped throughout; 27 / 7 vs 8 / 2 / 6 subjects read off p. 69 |
| 153 | Jishan County People's Hospital, body-acupuncture sensation in scalp-acupuncture-sensitive subjects (1974) | 7 | 3 of the 7 pages are pure photographs (empty text layer); 12 cases, speeds 2.2–45 cm/s, mean 9.0 |
| 154 | Jiao Shunfa et al., preliminary study of meridian phenomena, 60,000-person survey (1975) | 15 | ≈800 chars/page after digit loss; 60,000 / 3,120 (5.2%) / 2,100 / 93 / 72 / 1 cm s⁻¹ |
| 155 | Biyang County People's Hospital, survey of 1,530 cases (1979) | 2 | numerals dropped; 1,530 / 30 / 49 / 139 / 1,312 and 1,260 vs 270 read off pp. 62–63 |
| 156 | Heilongjiang Provincial Institute, inpatient observation of three sensitive subjects (1977) | 2 | numerals dropped; 3 cases / width 14.8 cm / 30–66 and 8–25 cm s⁻¹ |
| 157 | Hunan Meridian Research Group, one subject in whom acupoint stimulation induced sleep (1976) | 5 | numerals dropped; 61 trials / 51 sleep onsets / 0.047–0.180 cm s⁻¹ |
| 158 | Wei Chijing, sensation from the jing-well point reaching the auricle (1983) | 1 | numerals dropped; 54-year-old male / 100 and 150 cm s⁻¹ / 2 mm |
| 159 | Fujian Institute, preliminary observation of PSL characteristics (1977) | 1 | numerals dropped; 15 + 21 subjects / about 20 cm s⁻¹ / width 2–5 cm |
| 160 | Meng Jingbi et al., isotope tracing of the meridian course (1987) | 5 | ≈840 chars/page after digit loss; **case count not reported**; 107 photographs; 0.035 and 0.083 cm s⁻¹ |

## If a reviewer needs one of the ten as a verbatim `verified` transcription

Open an issue with the bracket number. A verbatim transcription takes one route and roughly one hour
per 10 pages, so any of the ten can be promoted within a few days of the request; 153, 154 and 160 are
the three whose OCR layer is weakest and the ones most worth promoting first.