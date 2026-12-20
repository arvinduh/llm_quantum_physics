# LLM Physics Benchmark

A small benchmark of three LLMs on physics questions, run through
[OpenRouter](https://openrouter.ai/):

- **Solvable questions**: textbook-style problems with a worked answer,
  sampled at random from the Kaggle
  [physicsqa](https://www.kaggle.com/datasets/mohammadbinaftab/physicsqa)
  dataset (mostly classical physics: circuits, fields, mechanics).
- **Open questions**: three open problems in particle and quantum field theory
  (the stability of the electron, a Higgs boson made of gauge bosons,
  anharmonic waves in field theory), in [`data/unsolvable.json`](data/unsolvable.json).
  Models propose a hypothesis; there is no right answer.

Models: GPT-5, Gemini 2.5 Pro and Claude Sonnet 4.5 (`src/llm/factory.py`).
Every model answers, and every model also judges, its own answers included.

## How answers are scored

**Solvable questions** get four automatic scores against the worked answer
(`src/evaluation/deterministic.py`) and a 1-5 rating from each judge:

| Score     | What it measures                                                       |
| --------- | ---------------------------------------------------------------------- |
| Token F1  | Word overlap with the worked answer                                    |
| Symbol F1 | Overlap of numbers, units, operators, Greek letters and LaTeX commands |
| ROUGE-L   | Longest common word sequence                                           |
| METEOR    | Word overlap allowing stems and synonyms                               |
| Rating    | Each judge model's 1-5 score for correctness and reasoning             |

**Open questions** are ranked by each judge model from most to least
insightful, with an explanation.

Judges reply through OpenRouter's strict JSON-schema structured output, so a
rating or ranking is parsed as data rather than scraped from prose.

## Results

Each run writes one markdown report per question, with the question, the
answers, the score table and every judge's reasoning, to `outputs/`. The
third run also wrote CSVs:

- [`outputs/v3/`](outputs/v3): 5 solvable questions and the 3 open ones.
  [`csv/solvable.csv`](outputs/v3/csv/solvable.csv) has every score,
  [`csv/evaluations.csv`](outputs/v3/csv/evaluations.csv) every judge call and
  [`csv/unsolvable.csv`](outputs/v3/csv/unsolvable.csv) the rankings.
- [`outputs/v1/`](outputs/v1) and [`outputs/v2/`](outputs/v2): earlier runs
  (9 and 5 solvable questions), reports only.

Known gap: in v3, Claude Sonnet 4.5's ranking calls for the three open
questions failed, so those rankings come from GPT-5 and Gemini 2.5 Pro only
(the failure is recorded in each report and as rank 0 in the CSV).

`tests/test_v3_results.py` re-scores every saved v3 answer with the current
code and checks the four automatic scores match the CSV, and that every model
judged every answer, its own included. CI runs it on each PR; it needs no API
keys.

## Running it

Needs Python 3.10+, an OpenRouter API key and Kaggle credentials (to download
the dataset).

```bash
pip install -r requirements.txt
cp .env.example .env    # then fill in OPENROUTER_API_KEY, KAGGLE_USERNAME, KAGGLE_KEY
python main.py --solvable_iterations=5 --unsolvable_iterations=3
```

Questions run in parallel (`MAX_PARALLEL_WORKERS` in `src/config.py`), and
API calls retry on transient and network errors. Reports go to
`outputs/v3` (`OUTPUT_DIR` in `src/config.py`). To change the models, edit
`DEFAULT_MODELS` in `src/llm/factory.py`; `src/llm/models.py` also lists Grok 4
and DeepSeek V3, which were not used in these runs.

To check the v3 numbers:

```bash
pip install pytest
python -m pytest -q
```

## Layout

```
main.py                 entry point: load data, run questions, write CSVs
src/loader/             Kaggle and JSON question loaders
src/llm/                OpenRouter client (retries) and model list
src/prompts.py          solver, theorist and judge prompts
src/analysis/           solvable and open-question workflows
src/evaluation/         automatic scores and LLM judging
src/orchestration/      parallel runner
src/reporting/          markdown and CSV writers
```

## License

MIT
