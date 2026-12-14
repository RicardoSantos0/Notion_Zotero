import ast
from pathlib import Path

from notion_zotero.analysis import paper_tables
from notion_zotero.analysis.paper_tables import _dedupe, build_paper_summary_tables
from notion_zotero.core.text_utils import clean_whitespace


LONG_EVALUATION = (
    "This evaluation description is intentionally long. "
    "It must reach the paper-facing table whole, because the manuscript "
    "reports what the source says and the raw value is not a substitute. "
    "It includes additional methodological detail, repeated "
    "dataset descriptions, and explanatory notes that run well past "
    "the old one hundred and eighty character cell cap."
)


class _FakeFrame:
    def __init__(self, rows):
        self._rows = rows

    def to_dict(self, orient):
        assert orient == "records"
        return self._rows


class _BadFrame:
    def to_dict(self, orient):
        raise TypeError("unsupported orient")


def test_paper_summary_tables_merge_duplicate_prediction_rows():
    dfs = {
        "Reading List": [
            {
                "page_id": "paper-1",
                "title": "A Prediction Study",
                "authors": ["Smith et al."],
                "year": "2024",
            }
        ],
        "PRED": [
            {
                "source_page_id": "paper-1",
                "source_title": "A Prediction Study",
                "Context": "Higherr Education",
                "Teaching Method": "Blended LEarning",
                "Data sources": "LMS logs, Student Demographics",
                "Students": "120 students",
                "Courses": "1 programming course",
                "Task": "REgression",
                "Student Performance Definition": "Final Grade in Course",
                "Target": "Final mark",
                "Moment of Prediction": "End of Course",
                "Features": "Gender, Age, LMS clicks",
                "Models": "Random Forest",
                "Assessment Strategy": "10-fold Cross Validation",
                "Performance Metric: Best Model": "RMSE: 0.20 - Random Forest",
            },
            {
                "source_page_id": "paper-1",
                "source_title": "A Prediction Study",
                "Context": "Higher Education",
                "Teaching Method": "Blended Learning",
                "Data sources": "Academic Background",
                "Students": "120 students",
                "Courses": "1 programming course",
                "Task": "Regression",
                "Student Performance Definition": "Final Grade in Course",
                "Target": "Final mark",
                "Moment of Prediction": "End of Course",
                "Features": "Prior GPA",
                "Models": "Random Forest",
                "Assessment Strategy": "10-Fold Cross-Validation",
                "Performance Metric: Best Model": "MAE: 0.15 - Random Forest",
            },
        ],
    }

    tables, audit = build_paper_summary_tables(dfs)

    assert len(tables["PRED"]) == 1
    row = tables["PRED"][0]
    assert row["Study"] == "Smith et al. (2024)"
    assert row["Context"] == "Higher Education"
    assert row["Teaching modality"] == "Blended Learning"
    assert "LMS/VLE/MOOC logs" in row["Data sources"]
    assert "Student demographics/characteristics" in row["Data sources"]
    assert "Academic background records" in row["Data sources"]
    assert row["Prediction task type"] == "Regression"
    assert "Predict the student's final grade" in row["Prediction target / timing"]
    assert "End of Course" in row["Prediction target / timing"]
    assert row["Assessment strategy"] == "K-Fold Cross-Validation"
    assert "Random Forest" in row["Algorithms / models"]
    assert "RMSE=0.20 (Random Forest)" in row["Results"]
    assert "MAE=0.15 (Random Forest)" in row["Results"]
    assert "Limitations" in row
    assert any(item["action"] == "merged_duplicate_extraction_rows" for item in audit)


def test_same_paper_can_have_multiple_distinct_prediction_rows():
    dfs = {
        "Reading List": [
            {
                "page_id": "paper-2",
                "title": "Multi-Outcome Prediction Study",
                "authors": "Santos et al.",
                "year": "2026",
            }
        ],
        "PRED": [
            {
                "source_page_id": "paper-2",
                "Task": "Classification",
                "Student Performance Definition": "Dropout",
                "Target": "Dropout vs No Dropout",
                "Models": "Random Forest",
                "Assessment Strategy": "Holdout Method",
                "Performance Metric: Best Model": "AUC: 0.82 - Random Forest",
            },
            {
                "source_page_id": "paper-2",
                "Task": "Regression",
                "Student Performance Definition": "Final Grade",
                "Target": "Final mark",
                "Models": "SVM",
                "Assessment Strategy": "10-Fold Cross-Validation",
                "Performance Metric: Best Model": "RMSE: 0.20 - SVM",
            },
        ],
    }

    tables, audit = build_paper_summary_tables(dfs)

    assert len(tables["PRED"]) == 2
    assert {row["Prediction task type"] for row in tables["PRED"]} == {
        "Classification",
        "Regression",
    }
    assert any(
        item["action"] == "preserved_distinct_paper_contribution"
        for item in audit
    )


def test_algorithms_features_and_results_use_consistent_display_policy():
    dfs = {
        "Reading List": [
            {"page_id": "paper-3", "title": "Policy Study", "authors": "Ng et al.", "year": "2024"}
        ],
        "PRED": [
            {
                "source_page_id": "paper-3",
                "Task": "Classification",
                "Target": "Pass vs Fail",
                "Models": "RF, SVM, kNN, Logistic Regression, XGBoost",
                "Features": "Gender, Age, GPA, quiz score, LMS clicks, forum posts, course module",
                "Assessment Strategy": "Holdout Method",
                "Performance Metric: Best Model": "{Accuracy: 0.91 - RF, F1-Score: 0.88 - SVM}",
            }
        ],
    }

    tables, _audit = build_paper_summary_tables(dfs)
    row = tables["PRED"][0]

    assert "Random Forest" in row["Algorithms / models"]
    assert "Support Vector Machine" in row["Algorithms / models"]
    assert "k-Nearest Neighbors" in row["Algorithms / models"]
    assert "Demographics" in row["Features"]
    assert "Prior academic performance" in row["Features"]
    assert "LMS activity" in row["Features"]
    assert "Forum / social interaction" in row["Features"]
    assert "Accuracy=0.91 (RF)" in row["Results"]
    assert "F1=0.88 (SVM)" in row["Results"]


def test_paper_summary_tables_sort_by_year_then_study():
    dfs = {
        "Reading List": [
            {"page_id": "paper-b", "title": "Beta Study", "authors": "Beta et al.", "year": "2024"},
            {"page_id": "paper-a", "title": "Alpha Study", "authors": "Alpha et al.", "year": "2024"},
            {"page_id": "paper-old", "title": "Old Study", "authors": "Zeta et al.", "year": "2022"},
        ],
        "PRED": [
            {"source_page_id": "paper-b", "Task": "Regression", "Target": "Grade"},
            {"source_page_id": "paper-a", "Task": "Classification", "Target": "Dropout"},
            {"source_page_id": "paper-old", "Task": "Classification", "Target": "Pass/fail"},
        ],
    }

    tables, _audit = build_paper_summary_tables(dfs)

    assert [row["Study"] for row in tables["PRED"]] == [
        "Zeta et al. (2022)",
        "Alpha et al. (2024)",
        "Beta et al. (2024)",
    ]


def test_paper_summary_tables_build_task_specific_columns():
    dfs = {
        "Reading List": [
            {"page_id": "rec-1", "title": "Recommendation Paper", "authors": "Lee et al.", "year": "2023"},
            {"page_id": "desc-1", "title": "Description Paper", "authors": "Chen et al.", "year": "2022"},
            {"page_id": "kt-1", "title": "KT Paper", "authors": "Wu et al.", "year": "2025"},
        ],
        "REC": [
            {
                "source_page_id": "rec-1",
                "Context": "MOOC",
                "Teaching Method": "Online Learning",
                "Data sources": "Forum posts",
                "Students": "200 learners",
                "Courses": "MOOC course",
                "Target of Recommendation": "Courses to take",
                "Recommender System Type": "Collaborative-Filtering",
                "Initialization Method": (
                    "The approach relies on creating course embeddings; "
                    "RL head and contrastive head use a pre-trained DKT reward signal"
                ),
                "Comments": "Matrix Factorization and IRT models were also compared for benchmarking.",
                "Recommendation types": "Top-10 course recommendations",
                "Evaluation": "Precision@10",
            }
        ],
        "DESC": [
            {
                "source_page_id": "desc-1",
                "Context": "Higher Edfucation",
                "Teaching Method": "E-Learning",
                "Data sources": "Questionnaire",
                "Students": "80 students",
                "Courses": "Chemistry",
                "Task": "Clustering",
                "Models": "k-Means",
                "Theoretical Grounding": "Winne's SRL Model",
                "Implications": "Clusters differed in final grades.",
            }
        ],
        "KT": [
            {
                "source_page_id": "kt-1",
                "Context": "ITS",
                "Teaching Method": "MOOCs",
                "Data sources": "ASSISTments",
                "Students": "500 learners",
                "Courses": "Math",
                "Student Performance Definition": "Next Question Correctedness",
                "Target": "Correct (1) vs Incorrect (0)",
                "Models": "DKT",
                "Assessment Strategy": "Prefix Split",
                "Performance Metric: Best Model": "AUC: 0.80 - DKT",
                "Novelty of Model": "Adds concept embeddings.",
            }
        ],
    }

    tables, audit = build_paper_summary_tables(dfs)

    assert set(tables) == {"ERS", "DESC", "KT"}
    assert tables["ERS"][0]["Recommendation target"] == "Recommend courses or learning paths to students"
    assert tables["ERS"][0]["Recommender type"] == "Collaborative Filtering"
    assert "Learning Embeddings" in tables["ERS"][0]["Algorithms / models"]
    assert "Reinforcement Learning" in tables["ERS"][0]["Algorithms / models"]
    assert "Contrastive Learning" in tables["ERS"][0]["Algorithms / models"]
    assert "Deep Knowledge Tracing" in tables["ERS"][0]["Algorithms / models"]
    assert "Matrix Factorization" in tables["ERS"][0]["Algorithms / models"]
    assert "Item Response Theory" in tables["ERS"][0]["Algorithms / models"]
    assert tables["DESC"][0]["Context"] == "Higher Education"
    assert tables["DESC"][0]["Theoretical grounding"] == "Self-Regulated Learning"
    assert tables["KT"][0]["Context"] == "Intelligent Tutoring System"
    assert tables["KT"][0]["KT target"] == "Predict whether the student will answer the next question correctly"
    assert tables["KT"][0]["Assessment strategy"] == "Temporal Validation"
    assert "Prior-model limitations" in tables["KT"][0]
    assert "New contribution" in tables["KT"][0]
    assert isinstance(audit, list)


def test_paper_summary_tables_accept_dataframe_like_inputs_and_optional_title():
    dfs = {
        "Reading List": _FakeFrame(
            [
                {
                    "page_id": "rec-2",
                    "title": "Fallback Recommendation Paper",
                    "authors": "Garcia et al.",
                }
            ]
        ),
        "REC": _FakeFrame(
            [
                {
                    "source_page_id": "rec-2",
                    "Data sources": "Unknown platform trace",
                    "Teaching Method": "Experimental Studio",
                    "Evaluation": LONG_EVALUATION,
                }
            ]
        ),
        "MISSING": _BadFrame(),
    }

    tables, audit = build_paper_summary_tables(
        dfs,
        task_tables={"REC": "ERS", "MISSING": "UNKNOWN"},
        include_title=False,
    )

    row = tables["ERS"][0]
    assert row["Study"] == "Garcia et al."
    assert "Paper title" not in row
    assert row["Context"] == ""
    assert "Unknown platform trace" in row["Data sources"]
    assert any(item["action"] == "unmatched_token" for item in audit)
    assert row["Results"] == clean_whitespace(LONG_EVALUATION)
    assert not row["Results"].endswith("...")
    assert not any(item["action"] == "shortened_cell" for item in audit)


def test_paper_summary_tables_use_title_fallback_when_reference_metadata_missing():
    tables, _ = build_paper_summary_tables(
        {
            "REC": [
                {
                    "source_page_id": "missing-reference",
                    "source_title": "Untitled Metadata Paper",
                    "Context": "MOOC",
                }
            ]
        }
    )

    assert tables["ERS"][0]["Study"] == "Untitled Metadata Paper"


def test_paper_summary_dataframe_wrapper_reports_missing_pandas(monkeypatch):
    import builtins
    from notion_zotero.analysis.paper_tables import build_paper_summary_dataframes

    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "pandas":
            raise ImportError("pandas blocked for test")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    try:
        build_paper_summary_dataframes({})
    except ImportError as exc:
        assert "pandas is required" in str(exc)
    else:
        raise AssertionError("Expected ImportError")


def test_write_paper_summary_workbook_creates_task_and_audit_sheets(tmp_path):
    import pytest

    pytest.importorskip("pandas")
    pytest.importorskip("openpyxl")
    from openpyxl import load_workbook
    from notion_zotero.analysis.paper_tables import write_paper_summary_workbook

    out = tmp_path / "paper_tables.xlsx"
    written = write_paper_summary_workbook(
        {
            "Reading List": [
                {
                    "page_id": "paper-1",
                    "title": "Prediction Paper",
                    "authors": "Smith et al.",
                    "year": "2024",
                }
            ],
            "PRED": [
                {
                    "source_page_id": "paper-1",
                    "Task": "Classification",
                    "Target": "Pass vs Fail",
                    "Features": "Gender, LMS clicks",
                }
            ],
        },
        out,
    )

    assert written == out
    workbook = load_workbook(out, read_only=True)
    assert "PRED" in workbook.sheetnames
    assert "audit" in workbook.sheetnames


# --- M18 no-cell-cap contract (R-024; d-052, d-055) -----------------------------------

_OLD_CAP_VALUES = {80, 90, 100, 110, 120, 140, 150, 170, 180, 190, 400, 500, 5120}


def _long_text(label: str, sentences: int = 80) -> str:
    """Return a long plain-prose value, far past every old cap (5120 included)."""
    return " ".join(
        f"{label} sentence {n} carries distinct methodological detail for the study."
        for n in range(sentences)
    )


def test_no_cell_cap_remains_in_paper_tables_module():
    source = Path(paper_tables.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)

    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    names |= {node.arg for node in ast.walk(tree) if isinstance(node, ast.arg)}
    names |= {node.arg for node in ast.walk(tree) if isinstance(node, ast.keyword) and node.arg}
    assert not {name for name in names if "max_chars" in name or "MAX_CELL" in name}
    assert "DEFAULT_NARRATIVE_MAX_CHARS" not in names
    assert "_shorten" not in names

    literals = {
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, int)
    }
    assert not literals & _OLD_CAP_VALUES


def test_long_source_values_survive_verbatim_without_shortened_cell_audit():
    text = _long_text("Limitation")
    assert len(text) > 5120
    tables, audit = build_paper_summary_tables(
        {
            "Reading List": [{"page_id": "p1", "title": "T", "authors": "Lee et al.", "year": "2024"}],
            "PRED": [{"source_page_id": "p1", "Task": "Classification", "Limitations": text}],
        }
    )

    assert tables["PRED"][0]["Limitations"] == clean_whitespace(text)
    assert not any(item["action"] == "shortened_cell" for item in audit)


def test_source_equality_round_trip_for_every_long_cell():
    """Each affected cell equals clean_whitespace('; '.join(_dedupe(values))) exactly."""

    def expected(*values: str) -> str:
        return clean_whitespace("; ".join(_dedupe(list(values))))

    def two_rows(column: str, label: str, **fixed: str) -> tuple[list[dict], str]:
        first, second = _long_text(f"{label} A", 12), _long_text(f"{label} B", 12)
        rows = [
            {"source_page_id": "p1", **fixed, column: first},
            {"source_page_id": "p1", **fixed, column: f"  {first}  "},  # duplicate after cleaning
            {"source_page_id": "p1", **fixed, column: second},
        ]
        return rows, expected(first, second)

    reading = [{"page_id": "p1", "title": "T", "authors": "Lee et al.", "year": "2024"}]

    ers_rows, ers_limits = two_rows("Limitations", "ERS limits", Evaluation="solid")
    ers_rows[0]["Comments"] = _long_text("ERS note", 12)
    desc_rows, desc_results = two_rows("Performance Metric: Best Model", "DESC results", Task="Clustering")
    kt_rows, kt_comments = two_rows("Comments", "KT comments", Target="next answer")
    pred_rows, pred_limits = two_rows("Limitations", "PRED limits", Task="Classification")

    tables, audit = build_paper_summary_tables(
        {"Reading List": reading, "REC": ers_rows, "DESC": desc_rows, "KT": kt_rows, "PRED": pred_rows}
    )

    assert tables["ERS"][0]["Limitations"] == ers_limits
    assert tables["ERS"][0]["Key implementation note"] == expected(_long_text("ERS note", 12))
    assert tables["DESC"][0]["Results / patterns"] == desc_results
    assert tables["KT"][0]["New contribution"] == kt_comments
    assert tables["PRED"][0]["Limitations"] == pred_limits
    for row in (tables["ERS"][0], tables["DESC"][0], tables["KT"][0], tables["PRED"][0]):
        for value in row.values():
            assert not value.endswith("...")
    assert not any(item["action"] == "shortened_cell" for item in audit)


# --- M18 no-item-limit contract (R-026; d-056) -----------------------------------------


def test_no_item_limit_remains_in_paper_tables_module():
    source = Path(paper_tables.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)

    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    names |= {node.arg for node in ast.walk(tree) if isinstance(node, ast.arg)}
    names |= {node.arg for node in ast.walk(tree) if isinstance(node, ast.keyword) and node.arg}
    assert not {name for name in names if "DEFAULT_MAX_LIST_ITEMS" in name or "DEFAULT_MAX_RESULT_ITEMS" in name}
    assert "max_items" not in names

    strings = {
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
    }
    assert not any("more" in text and "{" in text for text in strings)
    assert "limited_display_items" not in strings


def test_lists_longer_than_old_limits_survive_whole_with_all_items():
    models = [f"Model{letter}" for letter in "ABCDEFGHIJKLM"]  # 13 > old limit 8
    metrics = [f"Metric{n}: 0.{n}{n} - Model{n}" for n in range(1, 10)]  # 9 > old limit 4
    tables, audit = build_paper_summary_tables(
        {
            "Reading List": [{"page_id": "p1", "title": "T", "authors": "Lee et al.", "year": "2024"}],
            "PRED": [
                {
                    "source_page_id": "p1",
                    "Task": "Classification",
                    "Models": "; ".join(models),
                    "Performance Metric: Best Model": "{" + ", ".join(metrics) + "}",
                }
            ],
        }
    )
    row = tables["PRED"][0]

    assert row["Algorithms / models"] == clean_whitespace("; ".join(_dedupe(models)))
    snippets = [f"Metric{n}=0.{n}{n} (Model{n})" for n in range(1, 10)]
    assert row["Results"] == clean_whitespace("; ".join(_dedupe(snippets)))
    assert not any("+" in value and " more" in value for value in row.values())
    assert not any(item["action"] == "limited_display_items" for item in audit)


# ---------------------------------------------------------------------------
# d-058 status filter (R-027): keep a page only when its Notion Status is
# "Accepted for ..." for some task; the PRISMA flow is exempt.
# ---------------------------------------------------------------------------

_STATUS_PAGES = {
    "page-a": "Accepted For Performance Prediction Task",
    "page-b": "Accepted for Descriptive Modelling",
    "page-c": "Rejected after Full Paper",
    "page-d": None,
}


def _write_status_corpus(directory):
    """Four PRED-table bundles that differ only in their Notion Status."""
    import json

    for page_id, status in _STATUS_PAGES.items():
        notion_properties = {"Status": status} if status else {}
        bundle = {
            "provenance": {"source_id": page_id},
            "references": [
                {
                    "id": page_id,
                    "title": f"Title {page_id}",
                    "authors": ["Lee et al"],
                    "year": 2022,
                    "sync_metadata": {"notion_properties": notion_properties},
                }
            ],
            "workflow_states": [{"state": status}] if status else [],
            "tasks": [{"id": "performance_prediction", "name": "performance_prediction"}],
            "reference_tasks": [{"id": f"rt-{page_id}", "reference_id": page_id, "task_id": "performance_prediction"}],
            "task_extractions": [
                {
                    "id": f"ex-{page_id}",
                    "reference_task_id": f"rt-{page_id}",
                    "template_id": "prediction_modeling",
                    "schema_name": "prediction_modeling",
                    "extracted": [
                        {
                            "Task": "Classification",
                            "Data sources": "LMS logs",
                            "Features": "Prior GPA",
                            "Models": "Random Forest",
                        }
                    ],
                }
            ],
        }
        (directory / f"{page_id}.canonical.json").write_text(json.dumps(bundle), encoding="utf-8")
    return directory


def test_status_filter_workbook_keeps_accepted_pages_only(tmp_path):
    import pandas as pd

    from notion_zotero.analysis import run_analysis, task_label_fn, write_paper_summary_workbook

    canon = _write_status_corpus(tmp_path)
    _raw, clean, _log = run_analysis(canon, task_label_fn=task_label_fn)
    out = write_paper_summary_workbook(clean, tmp_path / "out" / "summary.xlsx")

    pred = pd.read_excel(out, sheet_name="PRED")
    assert sorted(pred["Paper title"]) == ["Title page-a", "Title page-b"]


def test_status_filter_table2_counts_accepted_pages_only(tmp_path):
    from notion_zotero.analysis.paper_tables import generate_table2

    canon = _write_status_corpus(tmp_path)
    table2 = generate_table2(canon, tmp_path / "tables", tmp_path / "audits")

    assert table2["PRED"].sum() == 2  # (a) and (b); (c) Rejected and (d) no Status drop out


def test_status_filter_tables_4_and_5_drop_rejected_and_unstatused_pages(tmp_path):
    from notion_zotero.analysis.paper_tables import generate_table4, generate_table5

    canon = _write_status_corpus(tmp_path)
    table4 = generate_table4(canon, tmp_path / "tables")
    table5 = generate_table5(canon, tmp_path / "tables")

    pred_row = table4[table4["Task"] == "PRED"].iloc[0]
    assert "(2)" in pred_row["Data sources"] and "(4)" not in pred_row["Data sources"]
    assert table5.loc[table5["Task"] == "PRED", "Unique papers"].sum() == 2
