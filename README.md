# FactGrid: Benchmarking Machine Translation for Turkish–English Archaeological Research

Which translator should a Turkish–English research project use? This repo
compares Google's Cloud Translation API with four open models that run on a
laptop, in both directions. There are two test sets: general text (FLORES-200,
1,012 sentences) and scholarly archaeology writing (359 hand-verified sentence
pairs from the bilingual introduction of the book *AKT 6e*).

## Findings

| Direction | General text | Archaeology text |
|---|---|---|
| Turkish → English | **Google** (64.5) | **Google** (60.8) |
| English → Turkish | No clear winner: Helsinki tc-big 59.5, Google 59.0 | No clear winner: Google 53.3, Helsinki tc-big 52.9 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/figures/scores_by_model_dark.svg">
  <img alt="Bar charts of chrF++ by model in four panels. Turkish to English: Google leads on general text (64.5) and archaeology text (60.8). English to Turkish: no clear winner; Helsinki tc-big 59.5 and Google 59.0 on general text, Google 53.3 and Helsinki tc-big 52.9 on archaeology text." src="results/figures/scores_by_model_light.svg">
</picture>

Scores show how closely each translation matches a human translation (chrF++,
0–100, higher is better). "No clear winner" means the top two are too close to
call: the gap could be chance. That does not mean the two are equally good.

**So the direction changes the answer.** Google is clearly ahead going into
English. Going into Turkish, Google and a small open model are too close to call.

## Recommendation

- **Turkish → English:** Google scored highest on both test sets.
- **English → Turkish, or text that must stay on your own machine:** Helsinki
  tc-big. Between it and Google, no statistically clear difference in chrF++
  was detected. It takes about 0.4 s per sentence and needs 1.6 GB of memory. A second metric (COMET) does rate Google higher, and tc-big
  left out text more often in a blind error review.
- **The trade-off:** translation quality against speed, memory, and whether
  the text may be sent to Google.

## How it works

```mermaid
flowchart LR
  F["FLORES-200 devtest<br/>1,012 sentences"] --> T
  P["AKT 6e PDF<br/>bilingual introduction"] --> C["Extract and clean<br/>headers, footnotes, tables"]
  C --> A["Align sentences with LaBSE<br/>397 candidate pairs"]
  A --> R["Hand review<br/>359 pairs kept"]
  R --> T["Translate both directions<br/>Google Cloud API + 4 open models"]
  T --> S["Saved translations<br/>cached, nothing sent twice"]
  S --> M["chrF++ · BLEU · COMET<br/>paired bootstrap"]
  M --> O["Results"]
```

Built with Python 3.12, PyTorch, Hugging Face Transformers,
sentence-transformers (LaBSE), SacreBLEU, COMET and the Google Cloud Translation
API. Started from a teammate's Colab notebook.

## Run it

```bash
brew install poppler                 # pdftotext; only needed for the archaeology set
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
make comet-env                       # COMET has its own pinned environment (.venv-comet)
```

Download FLORES-200 from Meta (CC-BY-SA-4.0):

```bash
curl -sL "https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz" -o /tmp/flores.tar.gz
tar -xzf /tmp/flores.tar.gz -C /tmp
mkdir -p data/raw/flores
cp /tmp/flores200_dataset/dev/{eng_Latn.dev,tur_Latn.dev} data/raw/flores/
cp /tmp/flores200_dataset/devtest/{eng_Latn.devtest,tur_Latn.devtest} data/raw/flores/
```

**Rerunning the full evaluation needs private files.** `make eval` and
`make score` cover both test sets. The archaeology set is built from private
review files that contain the book's text, and those aren't in this repo, so
on a fresh copy these commands stop with a "file not found" error. Without
the private files, you can run:

| Command | What it does on a fresh copy |
|---|---|
| `make charts` | Redraws the charts from the committed results in `results/` |
| `.venv/bin/python src/run_translate_eval.py --sets general` | Translates FLORES-200 with every open model (saved under `data/outputs/`) |
| `make score-general` | Scores those translations into `data/outputs/scores_general/`. It never writes to `results/`, so the published results stay as they are. Without Google's translations the verdicts can differ from the published ones |
| `make versions` | Records each model's Hugging Face commit, once the models are downloaded |

With the private files in place, `make eval` reruns everything: translations,
speed test, model versions, COMET, scores and charts. On a 16 GB machine, run
one model at a time (`--models KEY`). Translations are cached, so a stopped
run continues where it left off.

<details>
<summary>Google baseline (billed; sends the test sentences to Google)</summary>

1. In the Google Cloud console, enable the Cloud Translation API and create an
   API key restricted to it. Set a budget alert and a daily quota cap.
2. Put the key in a git-ignored `.env` file: `GOOGLE_TRANSLATE_API_KEY=...`
3. `make google-count` shows how many characters are still to send. It sends
   nothing.
4. `make google` translates both sets in both directions.
5. `make comet score charts` rescores everything.

The code refuses to send once the month's total would pass 350,000 characters
(`--budget` changes this). Every result is cached, so a rerun sends only what
is missing.
</details>

<details>
<summary>Archaeology set (needs your own copy of the book)</summary>

The archaeology code is written for AKT 6e only: its page ranges, header
words, footnote numbering and table rules all come from this one book. The
book is not in this repo. With a copy at `data/raw/akt/AKT_6e.pdf`:

```bash
make akt-clean        # extract and clean the English and Turkish introductions
make akt-align        # LaBSE alignment -> candidate pairs
make review-batches   # review files for hand checking
```

The hand corrections contain book text and stay private, so the exact 359
pairs can't be rebuilt from this repo.
</details>

## More detail

[RESULTS.md](RESULTS.md) covers the full scores, how far each model is behind
the best one, the blind error review, speed and memory, the data pipeline,
limitations and references. Raw numbers are in [`results/`](results/).

## License

The code is under the MIT License ([LICENSE](LICENSE)). The data and models
keep their own licenses: FLORES-200 is CC-BY-SA-4.0, each model's license is
listed in RESULTS.md, and the book AKT 6e is copyrighted and not included.
