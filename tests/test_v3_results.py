"""Checks the committed v3 results against the code that produced them.

outputs/v3 holds each solvable question's ground truth and the three models'
answers (markdown) next to the scores the run recorded (csv). These tests
re-score every saved answer and check the numbers match, and check that every
model judged every answer, its own included.
"""

import csv
import pathlib

import pytest

from src.evaluation import deterministic

V3 = pathlib.Path(__file__).parent.parent / "outputs" / "v3"
SOLVABLE_ROWS = list(csv.DictReader(open(V3 / "csv" / "solvable.csv")))
MODELS = sorted({row["model"] for row in SOLVABLE_ROWS})

METRICS = {
  "token_f1": deterministic.f1_score,
  "symbol_f1": deterministic.symbol_precision,
  "rouge_l": deterministic.rouge_l_score,
  "meteor": deterministic.meteor_score_eval,
}
# METEOR depends on NLTK's tokenizer and WordNet data, which shift slightly
# between NLTK releases; the other metrics are pure functions of the text.
TOLERANCE = {"token_f1": 1e-9, "symbol_f1": 1e-9, "rouge_l": 1e-9, "meteor": 5e-3}


def _read_report(question_id: str) -> tuple[str, dict[str, str]]:
  """Returns (ground truth, {model: answer}) from a saved question report.

  The layout comes from src/reporting/markdown_writer.py: the answer of each
  model follows a "### <model>" line and ends with a blank line.
  """
  text = (V3 / f"solvable_{question_id}.md").read_text()
  truth, body = text.split("## True Answer\n", 1)[1].split(
    "\n\n## Model Responses\n\n", 1
  )
  body = body.split("## Analysis Table\n", 1)[0]
  starts = sorted((body.index(f"### {model}\n"), model) for model in MODELS)
  answers = {}
  for i, (start, model) in enumerate(starts):
    end = starts[i + 1][0] if i + 1 < len(starts) else len(body)
    answers[model] = body[start + len(f"### {model}\n") : end][: -len("\n\n")]
  return truth, answers


@pytest.mark.parametrize(
  "row", SOLVABLE_ROWS, ids=lambda r: f"{r['question_id']}-{r['model']}"
)
def test_saved_answers_rescore_to_recorded_metrics(row):
  truth, answers = _read_report(row["question_id"])
  for name, metric in METRICS.items():
    score = metric(answers[row["model"]], truth).score
    assert score == pytest.approx(float(row[name]), abs=TOLERANCE[name]), name


def test_every_model_judged_every_answer_including_its_own():
  rows = list(csv.DictReader(open(V3 / "csv" / "evaluations.csv")))
  question_ids = {row["question_id"] for row in SOLVABLE_ROWS}
  for question_id in question_ids:
    pairs = {
      (row["evaluator_model"], row["evaluated_model"])
      for row in rows
      if row["question_type"] == "solvable"
      and row["question_id"] == question_id
      and row["score"]
    }
    assert pairs == {(j, m) for j in MODELS for m in MODELS}, question_id
