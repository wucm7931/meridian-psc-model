# Transcription plan and progress (Chinese sources)

**All 58 cited Chinese/Japanese sources now have an archive in this repository; no batch is
outstanding.** Two routes are used, and the index labels every row with the one it took.

- **`verified` (48)** — read page by page: render each page at 300 dpi, read the page, write what is
  printed, rebuild tables cell by cell, keep what is illegible marked as illegible. Nothing is quoted
  from a machine-extracted file.
- **`text-layer` (10)** — added 2026-12-22. The publisher PDF is shipped as `source.pdf`, but it is a
  scan and its OCR layer drops and misreads digits, so the text file is a search aid only: every
  number has to be read off `source.pdf`. None of these ten is the source of a number quoted in the
  manuscript.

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

## Coverage: 58 cited, 58 archived

| | count | what it means |
|---|---|---|
| cited Chinese/Japanese sources | 58 | numbered as in the manuscript and in the reference list |
| archived | 58 | one folder each: `notes.md` plus `source.pdf` (49) or `pages/` scans (8); 76 has the abstract only |
| — of which `verified` | 48 | transcribed page by page, numbers checked cell by cell |
| — of which `text-layer` | 10 | OCR text of a scanned PDF, unverified, numbers to be read off `source.pdf` |
| `no archive` | 0 | — |

## The ten `text-layer` entries

| # | source | pages | note |
|---|---|---|---|
| 144 | Xue Chongcheng, phantom limbs and phantom meridians from the stumps of 25 patients (1978) | 5 | cited once, for a qualitative statement |
| 152 | Institute of Acupuncture and Meridian, Academy of TCM et al., objective indices of pain during PSL (1977) | 1 | never cited in the text |
| 153 | Jishan County People's Hospital, body-acupuncture sensation in scalp-acupuncture-sensitive subjects (1974) | 7 | never cited; OCR is poor (≈340 chars/page) |
| 154 | Jiao Shunfa et al., preliminary study of meridian phenomena, 60,000-person survey (1975) | 15 | never cited; OCR is poor (≈800 chars/page) |
| 155 | Biyang County People's Hospital, survey of 1,530 cases (1979) | 2 | never cited |
| 156 | Heilongjiang Provincial Institute, inpatient observation of three sensitive subjects (1977) | 2 | never cited |
| 157 | Hunan Meridian Research Group, one subject in whom acupoint stimulation induced sleep (1976) | 5 | never cited |
| 158 | Wei Chijing, sensation from the jing-well point reaching the auricle (1983) | 1 | never cited |
| 159 | Fujian Institute, preliminary observation of PSL characteristics (1977) | 1 | never cited |
| 160 | Meng Jingbi et al., isotope tracing of the meridian course (1987) | 5 | never cited; OCR is poor (≈840 chars/page) |

## If a reviewer needs one of the ten as a `verified` transcription

Open an issue with the bracket number. A transcription takes one route and roughly one hour per
10 pages, so 153, 154 and 160 — the three whose OCR is weakest — can be promoted within a few days of
the request.