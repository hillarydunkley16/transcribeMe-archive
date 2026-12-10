"""Tests for scripts/compare_models.py: the error-rate maths and the results report.

Nothing here calls Claude: the page-drafting function is replaced by a fake.
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import compare_models as cm  # noqa: E402


# --- edit distance, CER, WER ---

def test_identical_text_has_zero_error():
    assert cm.cer("Dear Ada", "Dear Ada") == 0
    assert cm.wer("Dear Ada", "Dear Ada") == 0


def test_one_wrong_character_out_of_eight():
    assert cm.cer("Dear Ada", "Dear Ads") == pytest.approx(1 / 8)


def test_one_wrong_word_out_of_four():
    assert cm.wer("the weather was fine", "the weather is fine") == pytest.approx(1 / 4)


def test_a_missing_word_and_an_extra_word_each_cost_one():
    assert cm.wer("a b c", "a c") == pytest.approx(1 / 3)
    assert cm.wer("a b c", "a b x c") == pytest.approx(1 / 3)


def test_error_can_go_over_one_when_the_draft_is_much_longer():
    assert cm.wer("a", "a b c") == pytest.approx(2.0)


def test_empty_reference_scores_zero_if_the_draft_is_empty_and_one_if_not():
    assert cm.cer("", "") == 0
    assert cm.wer("", "") == 0
    assert cm.cer("", "something") == 1
    assert cm.wer("", "something") == 1


def test_empty_draft_against_text_is_total_error():
    assert cm.cer("Dear Ada", "") == 1
    assert cm.wer("Dear Ada", "") == 1


def test_line_endings_and_outer_whitespace_do_not_count():
    assert cm.cer("Dear Ada,\nwell\n", "  Dear Ada,\r\nwell") == 0


def test_case_and_spelling_do_count():
    assert cm.cer("Dear Ada", "dear ada") == pytest.approx(2 / 8)


# --- markers ---

def test_marker_counts():
    text = "Dear [Martha?], the [illegible] was [fine?] and [illegible]."
    assert cm.count_markers(text) == {"illegible": 2, "uncertain": 2}


def test_plain_brackets_are_not_markers():
    assert cm.count_markers("a [note] and (what?)") == {"illegible": 0, "uncertain": 0}


# --- running the models ---

def make_pages(tmp_path, names=("page_1", "page_2")):
    pages, truth = tmp_path / "pages", tmp_path / "truth"
    pages.mkdir()
    truth.mkdir()
    for name in names:
        (pages / f"{name}.jpg").write_bytes(b"\xff\xd8\xff")
        (truth / f"{name}.txt").write_text(f"truth of {name}\n")
    return pages, truth


def test_pages_are_paired_with_truth_by_file_name(tmp_path):
    pages, truth = make_pages(tmp_path, ("page_2", "page_1"))
    found = cm.find_pages(pages, truth)
    assert [(p.name, t.name) for p, t in found] == [("page_1.jpg", "page_1.txt"), ("page_2.jpg", "page_2.txt")]


def test_a_page_without_a_truth_file_stops_the_run(tmp_path):
    pages, truth = make_pages(tmp_path)
    (truth / "page_2.txt").unlink()
    with pytest.raises(SystemExit):
        cm.find_pages(pages, truth)


def test_no_pages_stops_the_run(tmp_path):
    (tmp_path / "pages").mkdir()
    (tmp_path / "truth").mkdir()
    with pytest.raises(SystemExit):
        cm.find_pages(tmp_path / "pages", tmp_path / "truth")


def fake_draft(answers):
    """answers maps (model, page file name) to text, or to an exception to raise."""
    def draft(path, model):
        answer = answers[(model, os.path.basename(path))]
        if isinstance(answer, Exception):
            raise answer
        return answer, {"input_tokens": 100, "output_tokens": 20}
    return draft


def test_a_run_scores_every_page_for_every_model(tmp_path):
    pages, truth = make_pages(tmp_path)
    draft = fake_draft({("haiku", "page_1.jpg"): "truth of page_1", ("haiku", "page_2.jpg"): "truth of pagX_2",
                        ("sonnet", "page_1.jpg"): "truth of page_1", ("sonnet", "page_2.jpg"): "truth of page_2"})

    rows = cm.run(["haiku", "sonnet"], cm.find_pages(pages, truth), draft)

    assert [(r["model"], r["page"]) for r in rows] == [
        ("haiku", "page_1"), ("haiku", "page_2"), ("sonnet", "page_1"), ("sonnet", "page_2")]
    by = {(r["model"], r["page"]): r for r in rows}
    assert by[("haiku", "page_1")]["cer"] == 0
    assert by[("haiku", "page_2")]["cer"] > 0
    assert by[("sonnet", "page_2")]["cer"] == 0
    assert by[("haiku", "page_1")]["input_tokens"] == 100
    assert by[("haiku", "page_1")]["seconds"] >= 0


def test_a_failed_page_is_recorded_not_fatal(tmp_path):
    import drafting
    pages, truth = make_pages(tmp_path, ("page_1",))
    draft = fake_draft({("haiku", "page_1.jpg"): drafting.DraftError("Claude is busy right now.", 503)})

    rows = cm.run(["haiku"], cm.find_pages(pages, truth), draft)

    assert rows[0]["error"] == "Claude is busy right now."
    assert "cer" not in rows[0]


# --- the report ---

def row(model, page, cer, wer, **extra):
    return {"model": model, "page": page, "cer": cer, "wer": wer, "seconds": 2.0, "input_tokens": 100,
            "output_tokens": 20, "illegible": 1, "uncertain": 2, **extra}


def test_report_has_a_row_for_each_model_and_names_the_winner():
    rows = [row("haiku", "page_1", 0.30, 0.50), row("haiku", "page_2", 0.20, 0.40),
            row("sonnet", "page_1", 0.10, 0.20), row("sonnet", "page_2", 0.10, 0.20)]

    report = cm.render_report(["haiku", "sonnet"], rows)

    assert "| haiku |" in report and "| sonnet |" in report
    assert "page_1" in report and "page_2" in report
    assert "Winner: sonnet" in report
    assert "25.0%" in report  # haiku mean CER
    assert "45.0%" in report  # haiku mean WER


def test_a_tie_on_word_error_is_broken_by_character_error():
    rows = [row("a", "p", 0.20, 0.30), row("b", "p", 0.10, 0.30)]
    assert "Winner: b" in cm.render_report(["a", "b"], rows)


def test_report_shows_failed_pages_and_does_not_average_them():
    rows = [row("haiku", "page_1", 0.10, 0.10), {"model": "haiku", "page": "page_2", "error": "Claude is busy right now."}]

    report = cm.render_report(["haiku"], rows)

    assert "Claude is busy right now." in report
    assert "10.0%" in report
    assert "1 of 2 pages" in report


def test_a_model_with_no_successful_page_cannot_win():
    rows = [{"model": "a", "page": "p", "error": "x"}, row("b", "p", 0.9, 0.9)]
    assert "Winner: b" in cm.render_report(["a", "b"], rows)


def test_no_winner_is_named_when_every_page_failed():
    rows = [{"model": "a", "page": "p", "error": "x"}]
    assert "Winner: none" in cm.render_report(["a"], rows)


# --- the whole script ---

def test_main_writes_the_report_file(tmp_path, monkeypatch):
    import drafting
    pages, truth = make_pages(tmp_path)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-not-real")
    monkeypatch.setattr(drafting, "draft_with_usage",
                        lambda path, model: ("truth of " + os.path.basename(path)[:6], {"input_tokens": 1, "output_tokens": 1}))
    out = tmp_path / "RESULTS.md"

    cm.main(["--models", "haiku", "sonnet", "--pages", str(pages), "--truth", str(truth), "--out", str(out)])

    report = out.read_text()
    assert "| haiku |" in report and "| sonnet |" in report
    assert "Winner:" in report


def test_main_refuses_to_run_without_a_key(tmp_path, monkeypatch):
    pages, truth = make_pages(tmp_path)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(SystemExit):
        cm.main(["--models", "haiku", "--pages", str(pages), "--truth", str(truth), "--out", str(tmp_path / "r.md")])
    assert not (tmp_path / "r.md").exists()
