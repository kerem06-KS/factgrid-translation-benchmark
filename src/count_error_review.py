"""Count the blind error review: errors per model and category.

Reads the reviewer's filled-in file (data/review/error_review_blind_completed.xlsx)
and the answer key (data/review/error_review_key.csv), unblinds the A/B/C
columns, and writes counts only (no sentence text) to
results/error_review_counts.csv.

A cell counts as a mark if it holds 1, Y or X (any case); empty means no
error. Any other value stops the script. The filled file's ids, sets,
directions, sources and translations must match the blank review file.

Usage:
    .venv/bin/python src/count_error_review.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ftmt.xlsx import read_xlsx  # noqa: E402

CATEGORIES = ["wrong_meaning", "missing_text", "wrong_name", "made_up_text", "wrong_number"]
LETTERS = ["A", "B", "C"]
MARK = {"1", "y", "x"}
DISPLAY = {"Google (Cloud API v2)": "Google", "MADLAD-400 3B": "MADLAD", "Helsinki tc-big": "tc-big"}
CHECK_COLS = ["review_id", "set", "direction", "source", "reference",
              "translation_A", "translation_B", "translation_C"]


def load(completed: Path, blank: Path, key: Path) -> pd.DataFrame:
    filled = read_xlsx(completed).fillna("")
    blank_df = pd.read_csv(blank, dtype=str, keep_default_na=False)
    key_df = pd.read_csv(key, dtype=str, keep_default_na=False)

    if len(filled) != len(blank_df):
        sys.exit(f"Row count differs: filled {len(filled)}, blank {len(blank_df)}")
    for col in CHECK_COLS:
        # xlsx drops leading/trailing spaces, so compare stripped text
        a = filled[col].str.strip().reset_index(drop=True)
        b = blank_df[col].str.strip().reset_index(drop=True)
        if not a.equals(b):
            bad = filled.loc[a != b, "review_id"].tolist()
            sys.exit(f"Column {col} differs from the blank file in rows {bad}")

    rows = []
    merged = filled.merge(key_df, on=["review_id", "set", "direction"], how="left",
                          validate="one_to_one")
    if merged[LETTERS].eq("").any().any() or merged[LETTERS].isna().any().any():
        sys.exit("Some review ids are missing from the key")
    for _, r in merged.iterrows():
        for letter in LETTERS:
            system = r[letter]
            if system not in DISPLAY:
                sys.exit(f"{r['review_id']}: unknown system {system!r} in the key")
            name = DISPLAY[system]
            row = {"review_id": r["review_id"], "set": r["set"],
                   "direction": r["direction"], "model": name}
            for cat in CATEGORIES:
                v = str(r[f"{letter}_{cat}"]).strip().lower()
                if v not in MARK and v != "":
                    sys.exit(f"{r['review_id']} {letter}_{cat}: unexpected value {v!r}")
                row[cat] = v in MARK
            rows.append(row)
    return pd.DataFrame(rows)


def count(long: pd.DataFrame) -> pd.DataFrame:
    scopes = [("all", long)]
    for s in ["general", "archaeology"]:
        scopes.append((s, long[long["set"] == s]))
    for d in ["tr-en", "en-tr"]:
        scopes.append((d, long[long["direction"] == d]))
    out = []
    for scope, part in scopes:
        for model in ["Google", "MADLAD", "tc-big"]:
            m = part[part["model"] == model]
            n = len(m)
            any_err = m[CATEGORIES].any(axis=1)
            out.append({"scope": scope, "model": model, "category": "any_error",
                        "sentences_flagged": int(any_err.sum()), "sentences": n})
            for cat in CATEGORIES:
                out.append({"scope": scope, "model": model, "category": cat,
                            "sentences_flagged": int(m[cat].sum()), "sentences": n})
            out.append({"scope": scope, "model": model, "category": "total_marks",
                        "sentences_flagged": int(m[CATEGORIES].sum().sum()), "sentences": n})
    return pd.DataFrame(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--completed", type=Path,
                    default=ROOT / "data/review/error_review_blind_completed.xlsx")
    ap.add_argument("--blank", type=Path, default=ROOT / "data/review/error_review_blind.csv")
    ap.add_argument("--key", type=Path, default=ROOT / "data/review/error_review_key.csv")
    ap.add_argument("--out", type=Path, default=ROOT / "results/error_review_counts.csv")
    args = ap.parse_args()

    long = load(args.completed, args.blank, args.key)
    counts = count(long)
    counts.to_csv(args.out, index=False)

    allc = counts[counts["scope"] == "all"].pivot(
        index="category", columns="model", values="sentences_flagged")
    allc = allc.loc[["any_error"] + CATEGORIES + ["total_marks"], ["Google", "MADLAD", "tc-big"]]
    print(f"Sentences with errors, of {long.groupby('model').size().iloc[0]} per model:")
    print(allc.to_string())
    for scope in ["general", "archaeology", "tr-en", "en-tr"]:
        sub = counts[(counts["scope"] == scope) & (counts["category"] == "any_error")]
        print(scope + ": " + ", ".join(
            f"{r.model} {r.sentences_flagged}/{r.sentences}" for r in sub.itertuples()))
    print(f"Translations flagged: {int(long[CATEGORIES].any(axis=1).sum())} of {len(long)}; "
          f"marks: {int(long[CATEGORIES].sum().sum())}")
    print(f"Wrote {args.out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
