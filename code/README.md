# Code

Scripts that produce every number in the manuscript. They read the manuscript sources (Markdown) and a reference table, and write the typeset pieces plus a set of consistency gates. No Chinese source is needed to run them: the model side is self-contained.

## Order

```text
python code/python/build_plos.py        # assemble manuscript from section sources + reference table
python code/python/run_gates.py         # 15 consistency gates (rebuilds first)
python code/python/run_gates.py --no-build   # gates only
```

## What each gate protects

| script | protects against |
|---|---|
| `check_nopy.py` | `.py` filenames leaking into the manuscript text |
| `check_units.py` | unit/dimension mismatches against `symbol_table.tsv` |
| `check_symbols.py` | symbols used but not declared, or declared twice |
| `check_refs_fingerprint.py` | a reference key silently pointing at a different paper than before |
| `check_ref_form.py` | reference entries carrying working notes (bracketed Chinese, internal labels) |
| `check_md_math_v3.py` | malformed math, CJK inside inline formulas |
| `check_pipes.py` | broken markdown tables |
| `check_xrefs.py` | `§`/equation cross-references to sections that do not exist |
| `check_mainline.py` | the one-mechanism mainline being contradicted by a section |
| `check_terms.py` | terminology drift against the glossary |
| `check_selfaudit.py` | self-assessment language ("this is not a flaw", "publishable") slipping into the body |
| `eq_checks.py` | equation-level numeric identities (Λ*, a_crit, ρ→speed, …) |
| `key_probe.py` | key numbers drifting from their canonical values |
| `score_predictions.py` | the prediction table losing its scoring column |

`symbol_table.tsv` is the single source of truth for symbol → unit → first definition.

## Not included

One-off patch scripts used while revising single sentences are not published: they encode the history of edits rather than the method. If a reviewer wants the derivation of a specific value, `eq_checks.py` and `key_probe.py` recompute it from the parameters.

## Requirements

Python 3.11, no third-party packages for the gates; the figure scripts need `numpy`, `matplotlib`, and `scipy` for the Bessel terms.