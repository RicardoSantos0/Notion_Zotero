# M18 change report: June build to the 2026-12-13 corpus

The June numbers in the manuscript no longer describe the data. The 2026-12-13 pull grew the Notion corpus from 442 to 1351 records and the included set from 285 to 951 studies, and the Accepted-status filter (d-058) now holds every table and figure source to Notion's Accepted pages. Every count below therefore comes from the rebuilt files, never from the June text. The per-table, per-source changes sit in `docs/la_review_m18_change_deltas.csv`; this report carries the headline numbers only.

## Corpus and retrieval

| Item | June build | Now |
| --- | --- | --- |
| Retrieval date | June 2026 pull | 2026-12-13 (Notion 17:42Z, Zotero 17:55Z; read-only pulls, then promotion by move) |
| Notion records | 442 | 1351 (909 added, 0 removed, 302 changed, 140 unchanged) |
| Zotero records | 4066 | 4715 (649 added, 0 removed, 4 changed) |
| PRISMA studies included | 285 (the manuscript's included-study count) | 951 (title screening 17, abstract 98, full text 285 excluded) |
| Pages Accepted per task (PRED, KT, DESC, ERS) | 134, 54, 57, 40 | 382, 272, 159, 138 |

The manuscript's 285 is the June PRISMA included count. In the new corpus 285 is the full-text exclusion count (prisma_flow.csv), so the two are unrelated counts that happen to share a value. Pull manifests: `Notion_Zotero_baselines/2026-12-13_m18_run_notes/promoted_pull_manifest_sha256.csv` (6066 files) and `Notion_Zotero_baselines/2026-06_pre_m18/manifest_sha256.csv` (4596 files, re-hashed with 0 missing and 0 changed at the start of ho-031).

## Rulings applied

d-056: the full current Notion corpus is the corpus, the three golden fixtures are refreshed to it, the 26 override entries (15 contribution ids) are dropped, and the cell caps and item limits are removed. d-058: a page stays in a table or figure source only when its Notion Status is Accepted for some task; the PRISMA flow is exempt because it counts exclusions, and Table III keeps its own rule. The predicate is `is_accepted_for_task` in `summarizer.py` (workflow_states[0].state, else the Status property; starts with "accepted for"; a page with no Status is excluded). On the promoted pull workflow_states[0].state equals the Status property, ignoring case, for all 1351 bundles, so the choice between the two sources changes no count; 951 pages start with "Accepted for", 400 do not, and none is empty.

d-061: `build_data_source_task_heatmap` passes its Table 2 output folders through to `generate_table2`, so a caller that names an output folder no longer overwrites the default `data/analysis_outputs` Table 2 files; no rebuilt output changes.

## Record counts, tables and figure sources

| Quantity | June | Now |
| --- | --- | --- |
| Table III papers / contributions | 134 / 179 | 391 / 432 |
| Table III early-actionable / deployed papers | 84 / 14 | 133 / 35 |
| Workbook rows PRED, DESC, KT, ERS | 181, 78, 63, 44 | 433, 189, 288, 152 |
| Workbook pages per task PRED, KT, DESC, ERS | 147, 61, 76, 56 (of which 36 Rejected) | 392, 283, 181, 151 (0 Rejected) |
| shortened_cell audit rows | 191 | 0 |
| limited_display_items audit rows | 129 in the June workbook; 585 in the T8.4 full-corpus build per d-056 | 0 |
| Maximum cell length PRED, DESC, KT, ERS | 746, 1362, 503, 749 | 1362, 2631, 1991, 2387 |

The 585 comes from d-056 and cannot be re-measured, because that workbook was overwritten by the T8.4c rebuild; the June workbook itself holds 129 limited_display_items rows (699 omitted items in total).

Status filter, per task: pages removed PRED 14, KT 4, DESC 13, ERS 21 (50 page-task entries; 54 workbook rows, because the 13 DESC pages carry 15 rows). The 36 Rejected pages in the June build are listed in `run_notes/diffs/corpus_check_june.json`. Tables II, IV and V and the page-counting figure sources are built from Accepted pages by the bundle's primary task, so their per-task page counts are PRED 381, KT 271, DESC 159, ERS 138, which is Notion's Accepted set minus the two pages without an extraction table.

Figure source CSVs, June to now (rows; a changed row has at least one differing cell on a common key):

| Source | June rows | After new data | After status filter |
| --- | --- | --- | --- |
| prisma_flow | 5 | 5; 4 rows changed | 5; none removed, none changed |
| representation_usage_over_time | 17 | 17; 15 changed | 15; 2 removed, 6 changed |
| representation_by_task_over_time | 192 | 252; 63 added, 3 removed, 134 changed | 242; 10 removed, 29 changed |
| data_source_task_heatmap | 22 | 21; 1 removed, 21 changed | 21; none removed, 13 changed |
| actionability_funnel | 4 | 4; 4 changed | 4; none removed, none changed |
| model_family_by_task_year | 154 | 199; 56 added, 11 removed, 72 changed | 198; 1 removed, 26 changed |

## Corpus check

`run_notes/diffs/corpus_check_filtered.json` records, for the workbook and every table and figure source except PRISMA, the pages each builder loaded. No page outside an Accepted-for status remains in any source (not_accepted is empty), and only the PRISMA flow loads the unfiltered 1351 pages. The workbook holds PRED 392, KT 283, DESC 181, ERS 151 pages: Notion's Accepted pages for the task, plus 11, 12, 22 and 13 pages Accepted for another task that carry this task's extraction table (57 distinct pages, 58 page-task entries; the cross-task convention), minus the two Accepted pages without an extraction table (PRED 40f4750c-f3ba-81c4-9f18-ffc4e47a4c20 and KT 4094750c-f3ba-81f3-9b95-ca92afa4ad71, as explained in ho-030).

The PRED sheet holds 392 pages and Table III holds 391. The difference is page 3364750c-f3ba-80a1-abd0-ccf2a76fcba3, Accepted For Recommender Systems, which carries a PRED table, while Table III's `_is_pred_accepted` needs a prediction workflow state. Table III is unchanged by the filter (391 papers, 432 contributions).

## Moved labels

The 3 labels that moved in the June-data no-limit control came from new Notion data read through the classifier's hard-coded canonical path, not from the item-limit removal (d-059). Between `june_nocap` and `june_nocap_nolimit` only `actionability_status` (3 rows) and `classification_notes` (1 row) differ in `pred_contribution_rows.csv`; no other classifier input moved.

| contribution_id | June label | Label with the new pull read | Deployed/ Deployable, June to new | Work Nature, June to new |
| --- | --- | --- | --- | --- |
| d8d5be68c96e879d | unclear | deployed_with_intervention_evaluation | Prototype to Deployed by Instructor | Backtested with data from Previous Students to Tested on New Students |
| cdd1f7bf54261549 | deployed_or_deployable | deployed_with_intervention_evaluation | Deployable to Deployed by Instructor | Backtested with data from Previous Students to Backtested with data from Previous Students; Tested on New Students |
| c077b05d22c86fad | retrospective_only | deployed_with_intervention_evaluation | Prototype to Integrated in LMS | unchanged (Backtested with data from Previous Students) |

The first row's classification_notes also changed. June baseline against the final build: no contribution_id is common to both builds (0 of 179 June ids appear among the 432 final ids), because the id hashes the raw task, target, moment and model text and Notion rewrote that text. The by-id moved-label list is therefore empty. As a supplement, 132 papers appear in both builds; 86 have the same set of labels and 46 differ, of which 8 changed a Deployed/ Deployable or Work Nature value. The other 38 changed neither value, so their labels moved with rewritten extraction text or, for 3 of them, a dropped override. The 46 are in `run_notes/diffs/moved_labels_paper_level.csv`.

## Attribution

Each row of `docs/la_review_m18_change_deltas.csv` carries one of pipeline_drift (June build to the capped control), cap_removal (control to `june_nocap`), item_limit_removal (`june_nocap` to `june_nocap_nolimit`), new_data (`june_nocap_nolimit` to the T8.4e no-filter build), status_filter (no-filter build to the final rebuild) or unattributed. The capped control holds only the workbook, so for every other source the June-to-`june_nocap` span cannot split drift from cap removal and is written unattributed with that reason. `june_nocap_nolimit` was built after promotion, so `run_taxonomy_classification_pipeline` (`pred_horizon_summary.py:2216`) classified June rows with new-pull values; every classifier-dependent column that differs in the item-limit step is attributed to new_data with that reason. The step moved only `pred_contribution_rows.csv` (4 cells) and `taxonomy_audit.csv` (3 cells). The Table III workbook, Table V and the actionability funnel showed 0 changes in that step; none of them goes through the hard-coded path.

## Table III builder, 84 against 82

`build_table_3_manuscript.py` now holds REFERENCE_GRAND (391, 432, 133, 35), subtotals Short/Classification (221, 240, 61, 21), Short/Regression (43, 43, 21, 1), Long/Classification (118, 127, 48, 12), Long/Regression (22, 22, 6, 1), and per-cell references, and prints Self-verification PASSED. A pandas count over the rebuilt `pred_contribution_rows.csv` gives the same 391 papers, 432 contributions, 133 early and 35 deployed; the refreshed `la_table_3_counts.csv` sums to 432 contributions (its per-cell paper columns are not de-duplicated, so they sum to 410, 138 and 36).

The June baseline's `pred_contribution_rows.csv` supports 84 early-actionable papers (134 papers, 179 contributions, 84 early, 14 deployed by pandas count). REFERENCE_GRAND held 84; the docstring and the d-056 text said 82. The script's own caveat (3) attributes 82 to the state before the five June audit-recovery overrides, which I did not rebuild, so 82 is not a count of the June data.

Two edits beyond the named constants were needed for the script to describe the new data. The new data produces a cell that the script never listed, Short/Classification "Other" (33 papers, 35 contributions), so it is added to SECTION_ORDER; without it those 35 contributions would be counted in the subtotal and missing from the cell rows. REFERENCE_CELLS held June cell values and is replaced with the new ones. Changed sentences in the hard-coded notes:

- BOLD_WARNING: "27 papers appear in more than one cell; 17 span more than one section" became 18 and 13; "five Short/Classification cells sum to 107 paper-slots but the de-duplicated subtotal is only 96" became "six ... 227 ... 221".
- CAVEATS (1): the claim that the table is fully adjudicated with 10 ratified overrides applied became the statement that no overrides are applied (d-056) and `manual_override_applied=False` on all 432 rows; the parenthetical about the stale OPEN status was removed with it.
- CAVEATS (2): "FINAL at 8 papers / 9 contributions" became 21 papers / 23 contributions; the claim about A1 being reclassified out of GPA was removed because A1 was an override.
- CAVEATS (3): the claim that 5 ratified overrides lifted Early/Actionable from 82 to 84 became the statement that the June audit-recovery overrides are not applied and 133 is the classifier's own count.
- Footnote [a]: 2 contributions became 4 and 1 became 8. Footnote [b]: the construct list now carries the ten constructs of the cell with counts. Footnote [c]: now lists the 22 long-term regression contributions by target. Footnote [e]: "Others" now lists its 10 contributions by target; the next-interaction row no longer exists. New footnote [f] describes the "Other" cell (35 contributions).

`table_3_manuscript.csv` and `.md` regenerated. `table_3_manuscript.tex` and `table_3_manuscript_caption_and_intext.md` are not written by any command and are stale (June text and numbers); I did not edit them.

## Fixtures

The three June fixtures were copied to `Notion_Zotero_baselines/2026-06_pre_m18_fixtures` with a verified `manifest_sha256.csv` before any refresh (`la_table_3_counts.csv` is gitignored, so that copy is its only June version). After refresh: `la_table_3_counts.csv` 24 to 61 lines (23 to 60 rows), `la_data_source_counts.csv` 23 to 22 lines, `representation_usage_over_time.csv` 18 to 16 lines. The diff is in `run_notes/diffs/fixture_diff_filtered.txt`. The three snapshot tests pass.

## Procedure document

`docs/golden_fixture_refresh_procedure.md` Steps 1, 2, 3 and 6 are corrected to what was run in M18 (dated read-only pulls and promotion by move, never `sync`; the three generator commands; a baseline copy in place of `git diff` of the gitignored `data/`; commit by the git owner). Step 4 mismatch: it copies `tables/table_3_counts.csv`, which no generator wrote (the rebuild writes `table_3_counts.xlsx`); the corrected Step 2 writes that CSV so Step 4 works as written. The fixture table above Step 1 still names `visualization.py` for the Figure 2 builder, which does not exist (the builder is in `la_review_figure_data.py`); I did not edit it. Step 5 needed no change.

## Follow-ups and open item

- Hard-coded `data/pulled` reads, read only, not fixed in M18: `pred_horizon_summary.py:2216` (classifier, always the repo's canonical folder whatever corpus a build is given), default arguments at `pred_horizon_summary.py:803` and `original_db_summary.py:204`, and `analysis/__init__.py:128` (`export_database_snapshot`, which writes into `data/pulled`). Only the first could have contaminated a June-data control, and it did so in `june_nocap_nolimit` as attributed above.
- Notebook 02 rewrites `audits/pred_contribution_rows.csv` without the classification; the classifier step was re-run afterwards and reproduced the same file byte for byte.
- oq-007: `paper_task_summary_tables_camera_ready.xlsx` was left untouched.

## Provenance

Command log with exit codes: `Notion_Zotero_baselines/2026-12-13_m18_run_notes/command_log.txt`. Camera-ready workbook sha256 before and after: b56312e9b43d560e9d362b198b543b6cb1bac9813407a2b263e4f47be0cc2abf.
