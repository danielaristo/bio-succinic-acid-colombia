# Bio-based succinic acid market entry from an importing economy (Colombia): data and scripts

Data and code supporting the article *"Entering the bio-based succinic acid market from an importing economy: Competitive strategy and inclusive value chains in Colombia"* (submitted to *Business Strategy and Development*).

## Contents

| Folder / file | Description |
|---|---|
| `search/search_strings_2026-12-08.txt` | Search strings for Scopus and Web of Science Core Collection (search date: 8 December 2026). |
| `data/screening_records_2026-12-08.csv` | The 1,019 unique records after deduplication, with screening decision (include/exclude) and reason. 155 records were included. |
| `data/evidence_matrix_155_studies.csv` | Directed content analysis of the 155 included studies: presence (1) or absence (0) of evidence for six driver categories (I1–I6) and six restraint categories (R1–R6). |
| `data/evidence_weighting_2026-12-08.xlsx` | Weight of evidence by category, evolution over time, coding matrix, validation results (agreement and Cohen's kappa) and codebook with the regular expressions used. |
| `data/five_forces_rubric.xlsx` | Anchored scoring rubric for Porter's five forces (20 indicators), indicator scores for the global market and for a Colombian entrant, sensitivity analysis and a blank form for a second rater. |
| `data/five_forces_results.json` | Force scores and sensitivity analysis results (one-at-a-time, leave-one-out and Monte Carlo, 10,000 draws, seed 2026). |
| `data/colombia_imports_hs291719_by_period_tonnes.csv` | Colombian imports under HS subheading 291719 by origin and period, 2003–2025 (tonnes), with Herfindahl–Hirschman index. |
| `scripts/` | Python scripts for pre-screening, deduplication, dictionary coding, validation, the five forces rubric and the figures (see below). |

Column names and some labels in the spreadsheets are in Spanish; category codes follow Table 2 of the article.

## Scripts

| Script | Step |
|---|---|
| `fusion.py`, `combinar.py` | Merge Scopus and Web of Science exports; remove duplicates by DOI and normalized title. |
| `precribado.py`, `ajuste_manual.py`, `excel.py` | Rule-based pre-screening, manual adjustments and screening workbook. |
| `codificar.py`, `excel_evidencia.py` | Dictionary-based coding of the 155 included studies and evidence workbook. |
| `manual_muestra.py`, `manual_holdout.py`, `validar2.py` | Manual codes of the training (n = 30, seed 2026) and independent validation (n = 25, seed 77) samples, and agreement/kappa. |
| `rubrica_porter.py` | Five forces rubric, scores and sensitivity analysis. |
| `revision_humana.py`, `revision_resultados.py` | Human review workbook (blind coding, inclusion check, sample of exclusions) and agreement statistics. |
| `figuras_en.py`, `figuras_es.py`, `figuras_bw.py` | Figures 1 and 2 (English, Spanish and black-and-white versions). |

Requirements: Python 3.9+ with `openpyxl`, `numpy` and `matplotlib`.

## Data not redistributed

- **Bibliographic exports.** The raw Scopus and Web of Science exports (including abstracts) are not redistributed because of the providers' licence terms. They can be reproduced by running the search strings in `search/` on the stated date; the screening file lists the identifiers and DOIs of all records.
- **Trade statistics.** Annual series by partner were retrieved from Trade Map (International Trade Centre, https://www.trademap.org; subheading 291719, Colombia, imports and exports, 2003–2025, quantities and values) and are subject to ITC terms of use. Only the aggregated figures reported in the article are included here.

## Licence

Code: MIT License (see `LICENSE`). Data files created for this study: Creative Commons Attribution 4.0 International (CC BY 4.0).
