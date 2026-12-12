"""Compare Claude models on sample pages (SPEC-claude-drafts.md, "Model comparison").

Usage:  .venv/bin/python scripts/compare_models.py --models claude-haiku-5-5 claude-sonnet-5-5

Each model drafts every page in eval/pages/ with the same prompt and request code the app uses.
The drafts are scored against the manual transcriptions in eval/truth/ (same file name, .txt) and the
results are written to eval/RESULTS.md. Use sample pages only, never real letters.
"""
import argparse
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import drafting  # noqa: E402

PAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".pdf"}


# --- scoring ---

def edit_distance(a, b):
    """Fewest single-item insertions, deletions and substitutions that turn sequence a into b."""
    previous = list(range(len(b) + 1))
    for i, item_a in enumerate(a, start=1):
        current = [i]
        for j, item_b in enumerate(b, start=1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (item_a != item_b)))
        previous = current
    return previous[-1]


def normalise(text):
    return text.replace("\r\n", "\n").strip()


def _error_rate(reference, draft):
    if not reference:
        return 0 if not draft else 1
    return edit_distance(reference, draft) / len(reference)


def cer(reference, draft):
    """Character error rate: edit distance over characters, divided by the reference length."""
    return _error_rate(normalise(reference), normalise(draft))


def wer(reference, draft):
    """Word error rate: edit distance over words, divided by the reference word count."""
    return _error_rate(normalise(reference).split(), normalise(draft).split())


def count_markers(text):
    return {"illegible": len(re.findall(r"\[illegible\]", text)),
            "uncertain": len(re.findall(r"\[[^\[\]]+\?\]", text))}


# --- running ---

def find_pages(pages_dir, truth_dir):
    """Pair each page image with its manual transcription. Stops the run if anything is missing."""
    pages = sorted(p for p in Path(pages_dir).iterdir() if p.suffix.lower() in PAGE_SUFFIXES)
    if not pages:
        sys.exit(f"No sample pages found in {pages_dir}")
    pairs = []
    for page in pages:
        truth = Path(truth_dir) / f"{page.stem}.txt"
        if not truth.exists():
            sys.exit(f"Missing transcription {truth} for {page.name}")
        pairs.append((page, truth))
    return pairs


def run(models, pairs, draft):
    """One draft per page per model. draft(path, model) returns (text, usage) or raises DraftError."""
    rows = []
    for model in models:
        for page, truth_file in pairs:
            row = {"model": model, "page": page.stem}
            started = time.monotonic()
            try:
                text, usage = draft(str(page), model)
            except drafting.DraftError as e:
                row["error"] = e.message
            else:
                reference = truth_file.read_text()
                row.update(cer=cer(reference, text), wer=wer(reference, text),
                           seconds=time.monotonic() - started,
                           input_tokens=usage.get("input_tokens"), output_tokens=usage.get("output_tokens"),
                           **count_markers(text))
            rows.append(row)
    return rows


# --- report ---

def _mean(values):
    return sum(values) / len(values) if values else None


def _pct(value):
    return "n/a" if value is None else f"{value * 100:.1f}%"


def _summary(model, rows):
    mine = [r for r in rows if r["model"] == model]
    good = [r for r in mine if "error" not in r]
    return {
        "model": model, "pages": len(mine), "ok": len(good),
        "cer": _mean([r["cer"] for r in good]), "wer": _mean([r["wer"] for r in good]),
        "seconds": _mean([r["seconds"] for r in good]),
        "input_tokens": sum(r["input_tokens"] or 0 for r in good),
        "output_tokens": sum(r["output_tokens"] or 0 for r in good),
        "illegible": sum(r["illegible"] for r in good), "uncertain": sum(r["uncertain"] for r in good),
    }


def render_report(models, rows):
    summaries = [_summary(m, rows) for m in models]
    ranked = sorted((s for s in summaries if s["ok"]), key=lambda s: (s["wer"], s["cer"]))
    winner = ranked[0]["model"] if ranked else "none"

    lines = ["# Model comparison", "",
             f"Pages per model: {max((s['pages'] for s in summaries), default=0)}. One run per page per model, "
             "same prompt and image for every model, default temperature.", "",
             f"Winner: {winner} (lowest mean word error rate, ties broken by character error rate)", "",
             "## Averages", "",
             "| Model | Pages scored | Mean CER | Mean WER | Mean seconds | [illegible] | [word?] | Input tokens | Output tokens |",
             "|---|---|---|---|---|---|---|---|---|"]
    for s in summaries:
        seconds = "n/a" if s["seconds"] is None else f"{s['seconds']:.1f}"
        lines.append(f"| {s['model']} | {s['ok']} of {s['pages']} pages | {_pct(s['cer'])} | {_pct(s['wer'])} | "
                     f"{seconds} | {s['illegible']} | {s['uncertain']} | {s['input_tokens']} | {s['output_tokens']} |")

    lines += ["", "## Per page", "", "| Page | Model | CER | WER | Seconds | Result |", "|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["page"], models.index(r["model"]))):
        if "error" in r:
            lines.append(f"| {r['page']} | {r['model']} | n/a | n/a | n/a | Failed: {r['error']} |")
        else:
            lines.append(f"| {r['page']} | {r['model']} | {_pct(r['cer'])} | {_pct(r['wer'])} | {r['seconds']:.1f} | ok |")
    lines += ["", "CER and WER are edit distance divided by the length of the manual transcription (characters, "
              "words). Lower is better. Failed pages are left out of the averages.", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--pages", default=str(ROOT / "eval" / "pages"))
    parser.add_argument("--truth", default=str(ROOT / "eval" / "truth"))
    parser.add_argument("--out", default=str(ROOT / "eval" / "RESULTS.md"))
    args = parser.parse_args(argv)

    if not drafting.is_configured():
        sys.exit(drafting.NOT_CONFIGURED_MESSAGE + " Set ANTHROPIC_API_KEY in .env first.")
    pairs = find_pages(args.pages, args.truth)
    # drafting reads scans through storage, so point the local backend at the sample folder
    previous = os.environ.get("LETTER_ARCHIVE_UPLOADS")
    os.environ["LETTER_ARCHIVE_UPLOADS"] = str(Path(args.pages).resolve())
    try:
        rows = run(args.models, pairs, lambda path, model: drafting.draft_with_usage(Path(path).name, model))
    finally:
        if previous is None:
            os.environ.pop("LETTER_ARCHIVE_UPLOADS", None)
        else:
            os.environ["LETTER_ARCHIVE_UPLOADS"] = previous
    report = render_report(args.models, rows)
    Path(args.out).write_text(report)
    print(report)
    print(f"Written to {args.out}")


if __name__ == "__main__":
    main()
