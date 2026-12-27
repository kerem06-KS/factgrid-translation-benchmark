# Results

Turkish ↔ English machine translation: Google Cloud Translation API vs four
open models, on general text (FLORES-200 devtest, 1,012 sentences) and
archaeology text (359 verified pairs from *AKT 6e*). Translations collected
December 2026. The numbers here come from [`results/`](results/); every one can
be regenerated with the commands under [Reproducibility](#reproducibility).

## Summary

| Question | Answer |
|---|---|
| Best on general text? | **Turkish → English:** Google, 2.1 chrF++ points ahead of MADLAD-400 (95% CI 1.4 to 2.8). **English → Turkish:** no clear winner (Helsinki tc-big 59.5, Google 59.0). |
| Best on archaeology text? | **Turkish → English:** Google, but only 1.1 points ahead of MADLAD-400 (95% CI 0.1 to 2.0). **English → Turkish:** no clear winner (Google 53.3, Helsinki tc-big 52.9). |
| Does direction change the winner? | Yes. Google's clear lead going into English disappears going into Turkish, where Google and Helsinki tc-big are too close to call. |

Two follow-up questions, kept apart from the three main ones:

| Follow-up | Answer |
|---|---|
| Do the automatic scores agree with a blind human error review? | Partly. Into Turkish, Google and MADLAD each had errors in 7 of 24 sentences and tc-big in 12. That fits COMET's ranking (Google first) better than the chrF++ tie, but the sample is very small. |
| Can a small open model compete with Google? | Into Turkish, between Helsinki tc-big and Google no statistically clear difference in chrF++ was detected. Into English, Google stays ahead of every open model. |

## Recommendation

- **Turkish → English:** use Google, if sending the text to Google is
  acceptable.
- **English → Turkish, or private text:** Helsinki tc-big is a sensible free
  choice. Between it and Google, no statistically clear difference in chrF++
  was detected, but COMET rates Google higher, and tc-big left out text more
  often in the error review.

## Points behind the best model

chrF++ points behind the best system in each column. "Tie" means the gap is
too close to call: it could be chance.

| Model | General, Turkish → English | General, English → Turkish | Archaeology, Turkish → English | Archaeology, English → Turkish |
|---|---|---|---|---|
| Google | **Best** | Tie (0.4) | **Best** | **Best** |
| MADLAD-400 3B | 2.1 | 2.4 | 1.1 | 1.9 |
| Helsinki tc-big | 2.3 | **Best** | 2.6 | Tie (0.4) |
| NLLB-200 600M | 4.1 | 6.4 | 3.5 | 5.1 |
| Helsinki opus-mt-tr-en | 7.5 | — | 6.8 | — |

— = not run: this model only translates Turkish → English.

<details>
<summary>95% confidence intervals for each gap</summary>

Gap in chrF++ points, with its 95% confidence interval in brackets. A gap is a
tie when its interval includes zero. How the intervals were computed is under
[How scoring works](#how-scoring-works).

| Model | General, Turkish → English | General, English → Turkish | Archaeology, Turkish → English | Archaeology, English → Turkish |
|---|---|---|---|---|
| Google | Best | 0.4 (−0.2 to 1.1) | Best | Best |
| MADLAD-400 3B | 2.1 (1.4 to 2.8) | 2.4 (1.7 to 3.1) | 1.1 (0.1 to 2.0) | 1.9 (0.6 to 3.2) |
| Helsinki tc-big | 2.3 (1.7 to 3.0) | Best | 2.6 (1.7 to 3.5) | 0.4 (−0.5 to 1.3) |
| NLLB-200 600M | 4.1 (3.5 to 4.8) | 6.4 (5.7 to 7.2) | 3.5 (2.5 to 4.5) | 5.1 (4.2 to 6.1) |
| Helsinki opus-mt-tr-en | 7.5 (6.8 to 8.1) | — | 6.8 (5.8 to 7.7) | — |
</details>

## Data

FactGrid cuneiform research works with Turkish and English scholarship about Old
Assyrian tablets. General benchmarks may not reflect that kind of writing, so
the models were also tested on a real bilingual scholarly text.

| | General text | Archaeology text |
|---|---|---|
| Source | FLORES-200 devtest | *AKT 6e* (Kültepe Tabletleri VI-e), bilingual introduction |
| Size | 1,012 sentences | 359 sentence pairs (118,092 characters) |
| Genre | News, travel guides and children's books (Wikinews, Wikivoyage, Wikijunior) | Modern scholarly prose about ancient tablets |
| Original language | English (the Turkish is a translation) | English (the Turkish is a translation) |

The archaeology set is the main data-engineering work:

```mermaid
flowchart LR
  A["PDF<br/>EN 23 pages · TR 25 pages"] --> B["Extract and clean<br/>headers, footnotes, tables,<br/>headings, line-end hyphens"]
  B --> C["Split into sentences<br/>EN 416 · TR 450"]
  C --> D["Align with LaBSE<br/>397 candidate pairs"]
  D --> E["Hand review<br/>38 rejected"]
  E --> F["359 verified pairs<br/>315 one-to-one<br/>34 one-to-two · 10 two-to-one"]
```

- **Cleaning** works line by line on the PDF's text layer. Footnotes are found
  by following each language's own footnote numbering. Suspected scanning
  errors that can't be fixed safely are flagged for review, not changed: for
  example, "1 O" may be "10", or the Turkish pronoun "O".
- **Alignment.** LaBSE turns each sentence into a vector that captures its
  meaning, so an English and a Turkish sentence with the same meaning end up
  close together. One pass in reading order matches sentences one-to-one,
  one-to-two or two-to-one, or leaves a sentence unmatched. A match counts
  only if its similarity beats a baseline: the 95th percentile similarity of
  sentence pairs that are far apart in the text. The baseline rule was fixed
  before looking at the results.
- **Review.** Every candidate pair was read by hand, and scanning errors were
  corrected in separate columns. 38 of the 397 candidates were rejected, mostly
  because the two sides did not say the same thing.

<details>
<summary>Archaeology pipeline: page ranges, text-layer problems and known issues</summary>

**Pages used** (PDF page numbers; printed page = PDF page − 14): English
introduction pp. 15–34, 37–39; Turkish introduction (GİRİŞ) pp. 55–75, 77–80.
Tables, corrections lists, indexes, the tablet catalogue and photographs are
left out. The catalogue has Akkadian and English only, so it can't be used for
Turkish.

**Problems in the PDF's text layer** (from optical character recognition):
- Some diacritics are missing (š, ṭ, ā, â, î, û). The core Turkish letters
  (ı, ş, ğ, ç, ö, ü, İ) are intact.
- Words are split across lines with hyphens, and there are running headers
  and footnotes.
- A zero is sometimes read as the letter O. This is flagged, never fixed
  automatically, because a real sentence uses the Turkish pronoun "O" in
  exactly the same position.
- Some numbers are split by a space, but measurement notation looks the same,
  so these are left as they are.
- Some transliterations are garbled.
- Place names are spelled differently on the two sides. No spellings are
  treated as equal automatically.

All of these were corrected by hand during review, in separate columns.

**Alternatives tried and rejected for the aligner:**
- A baseline computed at paragraph level was higher than some true matches,
  and dropped 18% of the Turkish words.
- A paragraph pass without a baseline brought back one-paragraph shifts in
  four places.
- Free skips without weighting by length dropped the second halves of
  merged pairs, leaving 23–24% unmatched.

**Known issues left for manual review** (they affect candidate pairs, not the
verified test set):
- The short-line classifier drops a few real prose lines as headings or table
  rows.
- When sentence boundaries differ between the languages in a way that would
  need two-to-two matches (not allowed), the leftover piece lands in a
  neighbouring pair.
- Weighting by length sometimes pulls a neighbouring sentence or a heading
  into a pair.
- The sentence splitter doesn't protect "i.e." and splits a Roman numeral
  off as its own sentence.
- Footnote markers glued to a word aren't removed.
</details>

## Models

| System | Runs on | Directions | License | Note |
|---|---|---|---|---|
| Google Cloud Translation API v2 (Basic) | Google's servers | both | commercial service | Required baseline. Collected 2026-12-25. Google publishes no model version for v2. |
| Helsinki-NLP opus-mt-tr-en | local | Turkish → English | Apache-2.0 | Older, smaller OPUS-MT model |
| Helsinki-NLP opus-mt-tc-big-tr-en / -en-tr | local | one model per direction | CC-BY-4.0 | Larger OPUS-MT models |
| facebook/nllb-200-distilled-600M | local | both | CC-BY-NC-4.0 (non-commercial) | Covers 200 languages |
| google/madlad400-3b-mt | local | both | Apache-2.0 | Largest local model; loaded in bfloat16 to fit in 16 GB |

**Settings.** Beam search with 5 beams (the model keeps the 5 best partial
translations while writing). Input and output are capped at 512 tokens. Every
system gets the same preprocessing (Unicode NFC) and an explicit source and
target language; nothing is auto-detected. Settings come from each model's
documentation, and differ only where a model requires it: NLLB needs a forced
first token for the output language, MADLAD a `<2xx>` prefix, and tc-big
English → Turkish a `>>tur<<` prefix. The one setting experiment (number
masking) used the FLORES dev split. Neither test set was used for training or
tuning. Every setting and the reason for it is in
[`results/model_settings.csv`](results/model_settings.csv).

Models are loaded with `AutoTokenizer` and `AutoModelForSeq2SeqLM` and run
with `generate`, because Transformers 5 has no translation pipeline. Google
gets one sentence per request through the official REST endpoint
(`format=text`), with the API key in a request header.

## How scoring works

- **chrF++ decides the winner.** It measures how closely a translation's
  characters and words match the reference. **BLEU** (word overlap) and
  **COMET** (a trained model's judgment of quality, `Unbabel/wmt22-comet-da`)
  are second opinions.
- **A winner needs a clear lead.** For each gap between the top system and
  another one, a 95% confidence interval is computed with a paired bootstrap:
  the sentences both systems translated are resampled 1,000 times (seed 42),
  and the gap is measured each time. The top system is the winner only if
  every gap's interval lies above zero. A gap whose interval includes zero is
  a tie (too close to call), and then there is no clear winner.
- **Intervals belong to gaps, not to single scores.** The bootstrap measures
  the difference between two systems on the same sentences, which is why the
  intervals appear only in the gap table. A tie is not proof that two systems
  are equally good.
- Metric signatures are in
  [`results/metric_signatures.csv`](results/metric_signatures.csv).

## Results

**General text (FLORES-200 devtest, 1,012 sentences)**

| Direction | Model | chrF++ | BLEU | COMET | Verdict |
|---|---|---|---|---|---|
| Turkish → English | Google | 64.5 | 41.0 | 90.4 | winner |
| Turkish → English | MADLAD-400 3B | 62.5 | 39.1 | 89.5 | below top |
| Turkish → English | Helsinki tc-big | 62.2 | 37.6 | 88.6 | below top |
| Turkish → English | NLLB-200 600M | 60.4 | 36.7 | 88.1 | below top |
| Turkish → English | Helsinki opus-mt-tr-en | 57.1 | 31.6 | 87.0 | below top |
| English → Turkish | Helsinki tc-big | 59.5 | 31.5 | 88.9 | top, no clear winner |
| English → Turkish | Google | 59.0 | 29.1 | 91.7 | too close to call with top |
| English → Turkish | MADLAD-400 3B | 57.1 | 26.7 | 89.9 | below top |
| English → Turkish | NLLB-200 600M | 53.0 | 23.7 | 87.5 | below top |

**Archaeology text (AKT 6e, 359 pairs)**

| Direction | Model | chrF++ | BLEU | COMET | Verdict |
|---|---|---|---|---|---|
| Turkish → English | Google | 60.8 | 37.1 | 86.5 | winner |
| Turkish → English | MADLAD-400 3B | 59.7 | 36.1 | 85.7 | below top |
| Turkish → English | Helsinki tc-big | 58.2 | 33.9 | 84.5 | below top |
| Turkish → English | NLLB-200 600M | 57.3 | 33.7 | 84.4 | below top |
| Turkish → English | Helsinki opus-mt-tr-en | 54.0 | 28.4 | 82.4 | below top |
| English → Turkish | Google | 53.3 | 24.0 | 87.9 | top, no clear winner |
| English → Turkish | Helsinki tc-big | 52.9 | 24.2 | 83.6 | too close to call with top |
| English → Turkish | MADLAD-400 3B | 51.4 | 18.2 | 84.8 | below top |
| English → Turkish | NLLB-200 600M | 48.2 | 18.7 | 83.3 | below top |

No translation failed or came back empty, for any system.

**Where the metrics disagree**

| Text | Direction | BLEU vs chrF++ order | COMET vs chrF++ order |
|---|---|---|---|
| General | Turkish → English | same | same |
| General | English → Turkish | same | differs: Google first, MADLAD second, tc-big third |
| Archaeology | Turkish → English | same | same |
| Archaeology | English → Turkish | differs: tc-big first | differs: Google first, MADLAD second, tc-big third |

Going into Turkish, COMET puts Google first, ahead of tc-big, while
BLEU puts tc-big first on archaeology text. chrF++ was chosen as the deciding
metric before the results were known, so the verdicts stay as they are; the
disagreement is part of the result.

Archaeology scores are lower than general ones, but the two can't be compared
directly: the sentences, their length and their reference translators all
differ.

<details>
<summary>Secondary chrF++ scores (number-normalized; diacritics and names folded)</summary>

These are checks, not the main result. "Folded" ignores diacritics such as ş
vs s. No name spellings were treated as equal, because none were approved for
it.

| Text | Direction | Model | Raw | Numbers normalized | Diacritics/names folded |
|---|---|---|---|---|---|
| General | Turkish → English | Google | 64.5 | 64.5 | 64.6 |
| General | Turkish → English | MADLAD-400 3B | 62.5 | 62.5 | 62.5 |
| General | Turkish → English | Helsinki tc-big | 62.2 | 62.2 | 62.2 |
| General | Turkish → English | NLLB-200 600M | 60.4 | 60.4 | 60.4 |
| General | Turkish → English | Helsinki opus-mt-tr-en | 57.1 | 57.1 | 57.1 |
| General | English → Turkish | Helsinki tc-big | 59.5 | 59.5 | 60.1 |
| General | English → Turkish | Google | 59.0 | 59.0 | 59.8 |
| General | English → Turkish | MADLAD-400 3B | 57.1 | 57.1 | 57.9 |
| General | English → Turkish | NLLB-200 600M | 53.0 | 53.0 | 53.8 |
| Archaeology | Turkish → English | Google | 60.8 | 60.8 | 60.9 |
| Archaeology | Turkish → English | MADLAD-400 3B | 59.7 | 59.7 | 59.8 |
| Archaeology | Turkish → English | Helsinki tc-big | 58.2 | 58.2 | 58.2 |
| Archaeology | Turkish → English | NLLB-200 600M | 57.3 | 57.3 | 57.3 |
| Archaeology | Turkish → English | Helsinki opus-mt-tr-en | 54.0 | 54.0 | 54.0 |
| Archaeology | English → Turkish | Google | 53.3 | 53.4 | 54.6 |
| Archaeology | English → Turkish | Helsinki tc-big | 52.9 | 52.9 | 54.2 |
| Archaeology | English → Turkish | MADLAD-400 3B | 51.4 | 51.4 | 52.9 |
| Archaeology | English → Turkish | NLLB-200 600M | 48.2 | 48.3 | 49.7 |
</details>

## Error review

50 sentences (150 translations) were checked by hand with the system names
hidden. The sample was picked at random (seed 42): 25 from each test set,
split between the two directions. Google, MADLAD-400 and Helsinki tc-big
appeared in shuffled order as A, B and C, with the answer key in a separate
file. Differences in style were not counted.

| Sentences with errors, of 50 | Google | MADLAD-400 | Helsinki tc-big |
|---|---|---|---|
| **Any error** | **10** | **13** | **18** |
| Wrong meaning | 6 | 8 | 11 |
| Missing text | 1 | 3 | 9 |
| Wrong name | 2 | 2 | 2 |
| Made-up text | 1 | 0 | 1 |

No number errors were found in this sample. In total, 41 of 150 translations
were flagged, with 46 error marks, because one translation can have several.
That is 20% of Google's translations, 26% of MADLAD's and 36% of tc-big's.

| Sentences with any error | Google | MADLAD-400 | Helsinki tc-big |
|---|---|---|---|
| Turkish → English (26) | 3 | 6 | 6 |
| English → Turkish (24) | 7 | 7 | 12 |
| General text (25) | 3 | 5 | 8 |
| Archaeology text (25) | 7 | 8 | 10 |

With 24 to 26 sentences per row, these differences are suggestive, not proof.

Examples:

| System | Source | Reference | Translation | Error |
|---|---|---|---|---|
| Google | Del Potro, ikinci sette erken avantajı vardı ancak bu da 6-6'ya gelindikten sonra bir beraberlik molasını gerektirdi. | Del Potro had the early advantage in the second set, but this too required a tie break after reaching 6-6. | Del Potro had an early advantage in the second set, but this necessitated a timeout after the score reached 6-6. | Wrong meaning: a tennis tie-break becomes a "timeout" |
| Helsinki tc-big | Montevideo, ekvatorun güneyinde olduğundan kuzey yarımkürede kış varken orada yaz, kuzey yarımkürede yaz varken orada kış olur.. | Since Montevideo is south of the Equator, it is summer there when it's winter in the Northern Hemisphere and vice versa. | Since Montevideo is south of the equator, there is winter in the northern hemisphere, there is summer, and there is winter in the northern hemisphere. | Missing text and wrong meaning: the reversed seasons are lost |
| MADLAD-400 | The researchers suggested that, even though this is the tail of a young dinosaur, the sample shows adult plumage and not a chick's down. | Bunun genç bir dinozorun kuyruğu olmasına rağmen araştırmacılar, örneğin bir civciv tüyünü değil yetişkin tüylerini işaret ettiğini iddia etti. | Araştırmacılar, bu genç bir dinazorun kuyruğu olmasına rağmen, örneğin yetişkin tüyleri gösterdiğini ve bir tavşanın tüylerini göstermediğini öne sürdüler. | Wrong meaning: "a chick's down" becomes "a rabbit's fur" (*bir tavşanın tüyleri*) |

<details>
<summary>Error categories</summary>

- **Wrong name:** a person or place is changed.
- **Wrong number:** a date, amount or text number is wrong.
- **Missing text:** part of the source is left out.
- **Made-up text:** something is added that is not in the source.
- **Wrong meaning:** the sentence says something different.
</details>

## Speed and memory

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/figures/speed_memory_dark.svg">
  <img alt="Two bar charts for the open models, Turkish to English. Seconds per sentence: Helsinki opus-mt-tr-en 0.27, Helsinki tc-big 0.39, NLLB-200 600M 1.57, MADLAD-400 3B 3.98. Peak memory: 2.0, 1.6, 6.2 and 9.6 GB. English to Turkish times: Helsinki tc-big 0.36, NLLB-200 600M 1.65, MADLAD-400 3B 4.42 seconds." src="results/figures/speed_memory_light.svg">
</picture>

Helsinki tc-big is about 10 times faster than MADLAD-400 and uses about a
sixth of the memory. Timed on 50 sentences translated fresh, three times;
middle result shown. Each run used one model at a time, in a fresh process, on
an Apple M3 with 16 GB. Other apps already had 9–11 GB of swap in use, so
absolute times may be slower than on an idle machine.

Google is left out because its speed can't be compared fairly. It runs on
Google's own servers, so the only time that can be measured here is the round
trip over the internet (typically 0.17 s per sentence), not the translation work
on the same machine as the open models.

<details>
<summary>Speed by direction, with run-to-run ranges, and Google network time</summary>

| Model | Direction | Seconds per sentence: middle of 3 runs [fastest–slowest] | Batch size | Peak memory |
|---|---|---|---|---|
| Helsinki opus-mt-tr-en | Turkish → English | 0.27 [0.27–0.30] | 16 | 2.0 GB |
| Helsinki tc-big | Turkish → English | 0.39 [0.37–0.40] | 16 | 1.6 GB |
| Helsinki tc-big | English → Turkish | 0.36 [0.36–0.37] | 16 | 1.6 GB |
| NLLB-200 600M | Turkish → English | 1.57 [1.55–1.61] | 16 | 6.2 GB |
| NLLB-200 600M | English → Turkish | 1.65 [1.61–1.68] | 16 | 6.2 GB |
| MADLAD-400 3B | Turkish → English | 3.98 [3.75–4.10] | 4 | 9.6 GB |
| MADLAD-400 3B | English → Turkish | 4.42 [4.25–4.50] | 4 | 9.6 GB |

Google network time: wall-clock seconds per request, one sentence per request,
collected 2026-12-25.

| Text | Direction | Requests | Median s | 10th–90th percentile s |
|---|---|---|---|---|
| General | Turkish → English | 1,012 | 0.17 | 0.15–0.20 |
| General | English → Turkish | 1,012 | 0.17 | 0.14–0.21 |
| Archaeology | Turkish → English | 359 | 0.18 | 0.16–0.21 |
| Archaeology | English → Turkish | 359 | 0.17 | 0.15–0.21 |
</details>

## Additional Experiments and Engineering Decisions

**Expanding the archaeology set from 98 to 359 pairs.** A first pilot of 98
pairs was scored before the rest were reviewed. The larger set roughly halved
the confidence intervals and changed the picture. Turkish → English, Google's
lead over MADLAD-400 shrank. English → Turkish, the top model swapped from
tc-big to Google, but the two stayed too close to call, and MADLAD-400 dropped
from a tie to below the top:

| Archaeology result | 98 pairs | 359 pairs |
|---|---|---|
| Turkish → English: Google ahead of MADLAD-400 | 2.5 (95% CI 0.6 to 4.7) | 1.1 (95% CI 0.1 to 2.0) |
| English → Turkish: top model | tc-big; Google 0.1 behind (−1.7 to 1.9) | Google; tc-big 0.4 behind (−0.5 to 1.3) |
| English → Turkish: MADLAD-400 | too close to call with top | below top, 1.9 behind (0.6 to 3.2) |

The lesson: on 98 sentences, Google's lead looked more than twice as large as
it did on 359.

**Number masking (rejected).** Replacing numbers with placeholders before
translation and restoring them after lowered chrF++ from 65.4 to 59.4. The
test used 40 sentences containing digits from the FLORES dev split, never the
test sets. The placeholders were split into pieces by the models' tokenizers
and did not come back intact, so masking stayed off.

**Rewriting the aligner.** The first version matched paragraphs, then
sentences. In the shipment-table pages it slipped by one paragraph and stayed
off. The final version matches all sentences in one pass and weights each
match by its length. Unmatched text fell from 12% (English) and 18% (Turkish)
to 0% and 1%.

**MADLAD-400 repetition.** On 6 English → Turkish archaeology sentences,
MADLAD repeated words until it hit the 512-token cap. These outputs were kept
and scored as they are.

**Cost control and saved translations.** Every translation is cached, keyed
by the model, its exact settings and the input text, so nothing is sent or
computed twice and an interrupted run continues where it stopped. A monthly
character limit enforced in the code capped Google API cost. Running every
local model in its own process kept memory under control on a 16 GB machine.

## Limitations

- The archaeology set is one book's introduction, by one author, translated
  by one translator. These results come from that text, not archaeology
  writing in general. It is modern scholarly writing about ancient tablets,
  not the ancient texts themselves.
- In both test sets the Turkish was translated from English. That may make
  Turkish → English easier than it would be for original Turkish writing.
- FLORES-200 is public, so some models may have seen its sentences in
  training.
- Google publishes no version number for API v2, so a later run may give
  different translations.
- The error review is small: 50 sentences.

## Reproducibility

- **Versions:** Python 3.12.13, PyTorch 2.14.1, Transformers 5.20.2,
  sentence-transformers 6.2.0, SacreBLEU 2.6.0, unbabel-comet 2.2.7 (in its own
  environment). All pinned in `requirements.txt` and `requirements-comet.txt`.
  Each model's Hugging Face commit is in
  [`results/model_versions.csv`](results/model_versions.csv). For
  opus-mt-tr-en, tc-big English → Turkish and NLLB, the weights load from
  Hugging Face's automatic safetensors conversion. Each was checked to be
  tensor-for-tensor identical to the original weights.
- **COMET environment:** unbabel-comet 2.2.7 needs Transformers 4.x and NumPy
  1.x, so it runs in its own environment (`make comet-env`), scoring the saved
  translations offline. COMET scores on Apple's GPU (MPS) and on the CPU were
  identical in a 48-segment check.
- **Settings and machine:** seed 42 for the error-review sample and the bootstrap, beam size
  5, 512-token cap, Apple M3 with 16 GB, macOS 26.6.
- **Commands:**

| Command | What it does |
|---|---|
| `make translate` | All local models, both sets, both directions (resumable) |
| `make google-count` / `make google` | Google characters still to send / send them (billed) |
| `make speed` | Speed and memory test, 3 runs per model |
| `make versions` | Record each model's Hugging Face commit |
| `make comet` | COMET scores from the saved translations |
| `make score` | Scores, bootstrap intervals, `results/results_table.md` |
| `make score-general` | Scores the general set only, into `data/outputs/scores_general/` |
| `make charts` | The charts in this file |
| `make error-review` / `make error-counts` | Build the blind review files / count a filled-in review |

- **Archaeology set:** someone with lawful access to the book can rerun the
  extraction and alignment (`make akt-clean akt-align`). They can't rebuild
  these exact 359 pairs, because the hand corrections contain book text and
  stay private.

<details>
<summary>References and licenses</summary>

- **FLORES-200:** Goyal et al. (2022), "The FLORES-101 Evaluation Benchmark for
  Low-Resource and Multilingual Machine Translation", *TACL*; NLLB Team (2022),
  "No Language Left Behind". CC-BY-SA-4.0.
- **AKT 6e:** Larsen, M. T. (2021), *Kültepe Tabletleri VI-e*, Türk Tarih
  Kurumu, Ankara. Copyrighted; not redistributed.
- **OPUS-MT:** Tiedemann and Thottingal (2020), "OPUS-MT – Building open
  translation services for the World", *EAMT*; Tiedemann et al. (2023),
  "Democratizing neural machine translation with OPUS-MT", *Language Resources
  and Evaluation*. opus-mt-tr-en Apache-2.0; tc-big models CC-BY-4.0.
- **NLLB-200:** NLLB Team (2022), "No Language Left Behind: Scaling
  Human-Centered Machine Translation". CC-BY-NC-4.0, non-commercial use only.
- **MADLAD-400:** Kudugunta et al. (2023), "MADLAD-400: A Multilingual and
  Document-Level Large Audited Dataset", *NeurIPS Datasets and Benchmarks*.
  Apache-2.0.
- **LaBSE:** Feng et al. (2022), "Language-agnostic BERT Sentence Embedding",
  *ACL*. Apache-2.0.
- **chrF++:** Popović (2017), "chrF++: words helping character n-grams",
  *WMT*.
- **BLEU:** Papineni et al. (2002), "BLEU: a Method for Automatic Evaluation of
  Machine Translation", *ACL*. Computed with SacreBLEU: Post (2018), "A Call
  for Clarity in Reporting BLEU Scores", *WMT*.
- **COMET:** Rei et al. (2022), "COMET-22: Unbabel-IST 2022 Submission for the
  Metrics Shared Task", *WMT*. Model `Unbabel/wmt22-comet-da`, Apache-2.0.
- **Google Cloud Translation API v2 (Basic):** commercial service, used under
  Google Cloud's terms.
</details>
