import json

from eval.breakdown import group_metrics, load_runs, to_markdown


def _row(pr, size, lang, tp, comments, gold=2):
    return {"id": pr, "rep": 0, "size_bucket": size, "language": lang, "author_kind": "human",
            "n_comments": comments, "n_gold": gold, "tp": tp, "matched_fp": 0, "sev_found": tp, "sev_total": gold,
            "found@1": tp, "found@3": tp, "found@5": tp}


def _result(tmp_path, rows, name="A"):
    path = tmp_path / "r.json"
    path.write_text(json.dumps({"benchmark": "martian", "llm": {"model": "Qwen/Qwen2.5-Coder-7B-Instruct"},
                                "systems": {name: {"per_pr": rows}}}))
    return str(path)


def test_group_metrics_pools_rows_and_counts_prs():
    rows = [_row("p1", "s", "Go", 1, 2), _row("p1", "s", "Go", 1, 2), _row("p2", "l", "Go", 0, 4)]
    out = group_metrics(rows, "size_bucket")
    assert out["s"]["n_prs"] == 1 and out["s"]["true_positives"] == 2  # repeats of one PR are pooled, counted once
    assert out["l"]["precision"] == 0.0 and out["l"]["n_prs"] == 1


def test_markdown_orders_sizes_and_skips_single_group_dimensions(tmp_path):
    rows = [_row("p1", "l", "Go", 1, 2), _row("p2", "xs", "Go", 0, 1)]
    md = to_markdown(load_runs([_result(tmp_path, rows)]))
    assert md.index("| xs ") < md.index("| l ")  # xs before l
    assert "By PR size" in md and "By language" not in md  # one language: nothing to compare


def test_files_without_systems_are_ignored(tmp_path):
    p = tmp_path / "x.json"
    p.write_text("{}")
    assert load_runs([str(p)]) == []


def test_merge_pools_repeats_run_in_separate_sessions():
    from eval.merge import merge

    def res(rep, tp):
        rows = [_row("p1", "s", "Go", tp, 2) | {"rep": rep}]
        return {"benchmark": "martian", "subset": None, "profile": None, "llm": {"model": "m"}, "repeats": 1,
                "systems": {"A": {"per_pr": rows, "seconds": 10.0}}, "skipped": {}}

    out = merge([res(0, 1), res(1, 0), res(2, 2)])
    assert out["repeats"] == 3 and len(out["systems"]["A"]["per_pr"]) == 3
    assert out["systems"]["A"]["true_positives"] == 3 and out["systems"]["A"]["seconds"] == 30.0


def test_merge_refuses_different_models():
    import pytest

    from eval.merge import merge

    a = {"benchmark": "martian", "subset": None, "profile": None, "llm": {"model": "7b"}, "systems": {}}
    with pytest.raises(ValueError):
        merge([a, a | {"llm": {"model": "32b"}}])
