# Propagated Sensation along Meridians (PSC) — computational model: source-verification repository

This repository exists for one purpose: **let a reviewer check every Chinese-language number in the manuscript without having to obtain, read or trust a 1970s–1990s Chinese journal**.

The manuscript argues that PSC (循经感传) can be computed from a single mechanism — arteriole × sympathetic crossing bed → sympathetic withdrawal → VSMC BKCa K⁺ efflux → interstitial [K⁺]₀ accumulation → sensory ending threshold — with one fitted parameter (σ) and one subject-specific variable (pre-charge depth ρ). Five measured speeds (0.84, 1.06, 1.63, 1.65, 15.9 cm/s) come from Chinese literature that most reviewers cannot access. That is the weak point of the paper, and this repository is the answer to it.

**Licences, in three parts.** The code is MIT (`LICENSE`). Our transcriptions and English summaries are CC BY 4.0 (`DATA_LICENSE.md`). The source files themselves — `source.pdf` and `pages/` — are **excluded from both licences**: copyright in them stays with the original publishers and authors, they are here only so that a quoted number can be checked against the printed page, and any of them is removed on request (`COPYRIGHT_AND_ACCESS.md`). No single standard licence covers all three parts, which is why this repository carries no licence badge.

## How to check a claim in three steps

1. Find the bracketed number in the manuscript, e.g. `[137]`.
2. Open `refs/zh/137_<key>/notes.md`. The file starts with an English summary of what that paper actually reports, then the transcription with `<!-- p.N -->` markers that carry the **printed page number** of the journal.
3. If the row is marked `verified`, the transcription was made page by page from the printed pages and checked cell by cell — a table cell can be compared with the printed table directly. The source ships in the same folder: `source.pdf` where a publisher PDF exists, `pages/` (JPEG scans) for items that survive only as photocopies of the 1979 anthology. If the row is marked `text-layer`, the numbers must be read off `source.pdf`, because the OCR text drops and misreads digits. One row, [76], is marked `abstract-only`: the full text could not be obtained at all, so only the PubMed abstract is transcribed. The number in the folder name is the same number as in the manuscript and in the reference list, so the mapping is mechanical.

## Status

| | count |
|---|---|
| Chinese and Japanese sources cited | 58 |
| — transcribed page by page, checked cell by cell | 47 |
| — text layer only (OCR of a scan, unverified) | 10 |
| — abstract only (full text not obtainable) | 1 |
| source file included (`source.pdf` or `pages/`) | 57 |
| — as `source.pdf` | 49 |
| — as `pages/` JPEG scans | 8 |

Index of all of them: [`refs/zh_index.md`](refs/zh_index.md).

`verified` describes the **transcription**, not the completeness of the source. All 58 entries carry
an English section (`## For reviewers (English)`). 47 of the 58 were transcribed page by page and
checked against the printed pages cell by cell. Ten were added on 2026-12-22 with their publisher
PDFs and are marked `text-layer`, because those PDFs are scans whose OCR drops and misreads digits,
so the text file is a search aid only and every number has to be read off `source.pdf`. One entry,
a 1987 Japanese paper ([76]), is marked `abstract-only`: only the PubMed abstract could be obtained
and no source file is included with it. No number taken from the manuscript is known to rest on a
`text-layer` or an `abstract-only` file.

## Why the transcriptions had to be redone

The first pass mixed three extraction routes, and the mixture is not cosmetic:

- **PDF text layer** — the typeset OCR of these journals loses digits wholesale. One paper's first file contained 「本文通过 例循经感传者… 次对照观测」: every number was blank, and none of the three result tables survived.
- **Image OCR** — numbers survive, characters do not (`翳风`→`风穴`, `颧髎`→`颧膠`), and multi-column tables come out as one stream of cells.
- **Manual typing** — inconsistent depth between papers.

A reviewer who finds one blank where a number should be cannot tell whether the number was never printed, was lost, or was dropped by us. So the 47 core sources were read one route only: render the page at 300 dpi, read the page, write what is printed, rebuild the tables cell by cell, and record what is illegible as illegible. The ten `text-layer` files added later are labelled as such and are never the source of a number quoted in the manuscript.

## Conventions

- `#` = the bracketed reference number in the manuscript. Folder names are `<number>_<key>` so the mapping is mechanical.
- `<!-- p.N -->` = page break in the file; the printed page number follows in the same comment, e.g. `<!-- p3 | 刊页 13 -->`.
- Where a paper reports both SD and SE, both are kept and labelled; the manuscript states which one it uses. (The 1992/1994 pair below is a case where the same cohort appears twice with different dispersion measures — ±1.15 SD vs ±0.21 SE for the same 31.99 °C.)
- Typesetting errors in the original are **kept and flagged**, not silently corrected. Example: in `[137]`, Table 3 prints 30.61±1.68 while Table 1 prints 30.61±1.08 for the same point; the flag says which one the manuscript quotes.
- When a CNKI PDF page carries two different articles (common in these issues), the other article is explicitly marked so it cannot be cross-quoted.

## Source files here, and on what terms

The publisher PDF of 49 of the 58 cited items is included as `source.pdf`, plus `pages/` JPEG scans for the eight that survive only as photocopies of the 1979 anthology — **solely so that a reviewer can check the numbers**. One Japanese item ([76], abstract only) has no source file. Copyright in those files stays with the original publishers and authors; they are excluded from the CC BY licence that covers our own text (`DATA_LICENSE.md`), they are not intended for redistribution, and any of them will be removed on request from the rights holder. What is ours is the transcription, the English summaries and the index. Retrieval pointers (CNKI, DOI where one exists) are given in each `notes.md` and in the index.

See [`COPYRIGHT_AND_ACCESS.md`](COPYRIGHT_AND_ACCESS.md) for the exact policy and for how to request a specific page if it is missing.

## Reproducing the numbers

`code/` holds the scripts that generate every number in the manuscript (symbol table, unit checks, the velocity spectrum, the bifurcation scan, the Λ(h) curve). They are run by a single build + gate command; `code/README.md` gives the order. If a reviewer wants to test the claim that "46.6× speed spectrum follows from one mechanism", that is the place to start — it does not depend on any Chinese source.

## Status of the English translation of the sources

The English summaries at the top of each `notes.md` are our own, written to let a non-Chinese reader decide whether the source is relevant, not to substitute for the source. They are deliberately conservative: they state sample size, design, the numbers we quote, and the boundary of what the paper can support.