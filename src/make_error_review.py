"""Blind error-review file: 50 sentences, three systems shown as A/B/C.

Reads only saved translations (data/outputs/translations/); nothing is
translated or sent anywhere.

Sample (seed 42): 25 sentence ids per test set (general = FLORES devtest,
archaeology = AKT 6e), each id used in one direction only, split
13 tr-en / 12 en-tr for general and 13 tr-en / 12 en-tr for archaeology.
Systems: Google (Cloud API v2), Helsinki tc-big (the tr-en or en-tr
checkpoint), MADLAD-400 3B. Their order is shuffled per sentence (same
seed), and the model names appear only in the separate key file.

Error columns per translation (fill with Y where it applies, blank
otherwise): wrong_name, wrong_number, missing_text, made_up_text,
wrong_meaning; plus a free notes column per sentence.

Outputs (git-ignored, contain book text):
  data/review/error_review_blind.csv   what the reviewer sees
  data/review/error_review_key.csv     review_id -> model for A/B/C
Refuses to overwrite either file (it may hold review work).

Usage:
    .venv/bin/python src/make_error_review.py [--seed 42]
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TRANS = ROOT / "data" / "outputs" / "translations"
OUT = ROOT / "data" / "review" / "error_review_blind.csv"
KEY = ROOT / "data" / "review" / "error_review_key.csv"

# per set: how many sentences in each direction
PLAN = {"general": {"tr-en": 13, "en-tr": 12}, "archaeology": {"tr-en": 13, "en-tr": 12}}
SYSTEMS = {  # system name -> model file key per direction
    "Google (Cloud API v2)": {"tr-en": "google_cloud", "en-tr": "google_cloud"},
    "Helsinki tc-big": {"tr-en": "helsinki_tc_big", "en-tr": "helsinki_tc_big_en_tr"},
    "MADLAD-400 3B": {"tr-en": "madlad400_3b", "en-tr": "madlad400_3b"},
}
LETTERS = ["A", "B", "C"]
ERRORS = ["wrong_name", "wrong_number", "missing_text", "made_up_text", "wrong_meaning"]


def load(set_name: str, key: str, direction: str) -> pd.DataFrame:
    df = pd.read_csv(TRANS / set_name / f"{key}_{direction}.csv", dtype=str, keep_default_na=False)
    return df.set_index("id")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    for p in (OUT, KEY):
        if p.exists():
            raise SystemExit(f"refusing to overwrite {p.relative_to(ROOT)}")

    rng = random.Random(args.seed)
    picks = []  # (set, direction, id)
    for set_name, dirs in PLAN.items():
        runs = {(s, d): load(set_name, k[d], d) for s, k in SYSTEMS.items() for d in dirs}
        ids = list(next(iter(runs.values())).index)
        for (s, d), df in runs.items():
            assert list(df.index) == ids, f"{set_name} {s} {d}: ids differ"
        chosen = rng.sample(ids, sum(dirs.values()))  # distinct ids, each used once
        i = 0
        for d, n in dirs.items():
            picks += [(set_name, d, x) for x in chosen[i:i + n]]
            i += n
    rng.shuffle(picks)  # mix sets and directions in the file

    rows, key_rows = [], []
    for n, (set_name, d, sid) in enumerate(picks, start=1):
        order = list(SYSTEMS)
        rng.shuffle(order)
        first = load(set_name, SYSTEMS[order[0]][d], d).loc[sid]
        rid = f"R{n:02d}"
        row = {"review_id": rid, "set": set_name, "direction": d,
               "source": first["source"], "reference": first["reference"]}
        for letter, system in zip(LETTERS, order):
            r = load(set_name, SYSTEMS[system][d], d).loc[sid]
            assert r["source"] == first["source"] and r["reference"] == first["reference"]
            row[f"translation_{letter}"] = r["translation"]
        for letter in LETTERS:
            for e in ERRORS:
                row[f"{letter}_{e}"] = ""
        row["notes"] = ""
        rows.append(row)
        key_rows.append({"review_id": rid, "set": set_name, "direction": d, "sentence_id": sid,
                         **{letter: system for letter, system in zip(LETTERS, order)}})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    pd.DataFrame(key_rows).to_csv(KEY, index=False)
    k = pd.DataFrame(key_rows)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(rows)} sentences) and {KEY.relative_to(ROOT)}")
    print(k.groupby(["set", "direction"]).size().to_string())
    print("system per letter:", {L: k[L].value_counts().to_dict() for L in LETTERS})


if __name__ == "__main__":
    main()
