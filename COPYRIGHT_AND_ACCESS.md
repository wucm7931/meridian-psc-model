# Copyright and access

## What this repository redistributes

| content | included | why |
|---|---|---|
| Our transcription of each Chinese source (`notes.md`) | yes | our own labour; the quoted sentences are short and attributed |
| The publisher PDF of each paper (`source.pdf`, 49 papers) | yes, for verification only | a reviewer must be able to compare a number with the printed page. Whole PDFs are redistributed solely so that a cited value can be checked; they stay under the publishers' copyright (CNKI, 中国针灸, 安徽医学, 上海中医药杂志, 针刺研究 …), are excluded from our licences, and are removed on request |
| Page scans for items that exist only as photocopies (`pages/`, 8 papers from the 1979 anthology) | yes, for verification only | same reasoning: these eight have no publisher PDF, so the photocopy of the quoted pages is the only way to check them |
| Our code, symbol table, gate scripts | yes | MIT for code; see `LICENSE` |
| Manuscript text and figures | see the manuscript repository | not duplicated here |

The redistribution of `source.pdf` is deliberately narrow: it covers the 58 Chinese/Japanese sources actually cited, not the journals, and every file is named after the reference number so that its one purpose — checking a quoted number against the printed page — is explicit. If a rights holder objects, the file is removed within a week and the transcription, which does not reproduce the article, stays.

If a page we do not reproduce is needed to check a specific claim, open an issue naming the bracket number and the table or line, and we will quote the relevant cells (with page number) rather than the whole page.

## How to obtain the originals

Each `notes.md` gives the full citation as printed, plus a DOI where the publisher assigned one (e.g. `[14]` 10.16305/j.1007-1334.1963.11.001; `[138]` 10.13703/j.0255-2930.1994.02.028). Most of the 1960s–1990s items carry no DOI and are retrieved from CNKI by title; the title in `notes.md` is copied character for character from the printed first page, including the occasional misprint, so a title search reproduces our hit.

## Quotation policy

- Direct quotations are given in Chinese as printed, with the page number, and are translated in the English summary at the top of the file.
- Where the original has a typesetting error, the error is kept in the transcription and flagged; it is never silently corrected, because a reviewer comparing our file with the printed page must see the same characters.
- Numbers keep the dispersion measure printed (SD or SE) and its label. Conversions between SD and SE are not performed inside the transcription; if the manuscript converts, the conversion is stated in the manuscript.

## Takedown

If a rights holder objects to a page image or a quotation, open an issue and the item will be removed within a week. Removing a page image does not remove the transcription of facts (sample size, design, values), which are not protected as such.