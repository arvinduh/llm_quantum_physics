"""Plots METEOR scores by question as a bar chart for v3 solvable data."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def load_v3_solvable_data():
  """Load the v3 solvable CSV data."""
  csv_path = (
    Path(__file__).parent.parent / "outputs" / "v3" / "csv" / "solvable.csv"
  )
  df = pd.read_csv(csv_path)
  return df


def create_meteor_by_question_chart(df, output_path):
  """Create a grouped bar chart showing METEOR scores by question.
  X-axis: Question ID
  Y-axis: METEOR score
  3 bars per question: Anthropic (coral), Gemini (purple), OpenAI (light blue)
  """
  # Model colors matching the specification
  model_colors = {
    "anthropic/claude-sonnet-4.5": "#FF6B6B",  # Red/coral
    "google/gemini-2.5-pro": "#b481fe",  # Purple
    "openai/gpt-5": "#89b9ff",  # Light blue
  }

  # Clean model names for legend
  model_display_names = {
    "anthropic/claude-sonnet-4.5": "Anthropic",
    "google/gemini-2.5-pro": "Gemini",
    "openai/gpt-5": "OpenAI",
  }

  # Map question ids to ordinals (e.g., "003_006_006" -> "1").
  question_ids = df["question_id"].unique()
  question_map = {qid: str(i + 1) for i, qid in enumerate(sorted(question_ids))}

  # Pivot data to get METEOR scores by question and model
  pivot_data = df.pivot(index="question_id", columns="model", values="meteor")
  pivot_data = pivot_data.reindex(sorted(question_ids))

  # Create figure with transparent background
  fig, ax = plt.subplots(figsize=(10, 6), facecolor="none")
  ax.set_facecolor("none")

  # Set up bar positions
  x = np.arange(len(question_ids))
  width = 0.25

  # Plot bars for each model in the correct order
  models_ordered = [
    "anthropic/claude-sonnet-4.5",
    "google/gemini-2.5-pro",
    "openai/gpt-5",
  ]

  for i, model in enumerate(models_ordered):
    offset = (i - 1) * width
    values = pivot_data[model].values
    ax.bar(
      x + offset,
      values,
      width,
      label=model_display_names[model],
      color=model_colors[model],
      edgecolor="white",
      linewidth=0.5,
    )

  # Styling
  ax.set_ylabel("METEOR Score", fontsize=12, color="white", fontweight="bold")
  ax.set_xlabel(
    "Question Number", fontsize=12, color="white", fontweight="bold"
  )
  ax.set_title(
    "METEOR Score by Question",
    fontsize=16,
    pad=20,
    color="white",
    fontweight="bold",
  )
  ax.set_xticks(x)
  ax.set_xticklabels(
    [question_map[qid] for qid in sorted(question_ids)],
    color="white",
    fontsize=11,
  )
  ax.tick_params(colors="white", which="both")
  ax.set_ylim(0, 0.45)

  # Add horizontal grid
  ax.grid(axis="y", alpha=0.3, linestyle="-", color="white", linewidth=0.5)
  ax.set_axisbelow(True)

  # Legend
  ax.legend(
    frameon=True,
    facecolor="#1a1a1a",
    edgecolor="white",
    labelcolor="white",
    fontsize=11,
    loc="upper right",
  )

  # Adjust spines
  for spine in ax.spines.values():
    spine.set_edgecolor("white")
    spine.set_linewidth(1)

  plt.tight_layout()
  plt.savefig(output_path, dpi=300, bbox_inches="tight", transparent=True)
  print(f"METEOR by question chart saved to: {output_path}")

  # Print statistics
  print("\n" + "=" * 80)
  print("METEOR Scores by Question")
  print("=" * 80)
  print("\nScores by Question and Model:")
  print("-" * 80)
  for qid in sorted(question_ids):
    q_num = question_map[qid]
    print(f"\nQuestion {q_num} ({qid}):")
    for model in models_ordered:
      score = pivot_data.loc[qid, model]
      print(f"  {model_display_names[model]}: {score:.4f}")

  print("\n" + "-" * 80)
  print("Average METEOR Score by Model (across all questions):")
  print("-" * 80)
  for model in models_ordered:
    avg_score = df[df["model"] == model]["meteor"].mean()
    print(f"{model_display_names[model]}: {avg_score:.4f}")

  return pivot_data


def main():
  """Main function to generate the chart."""
  print("Loading v3 solvable data...")
  df = load_v3_solvable_data()

  output_dir = Path(__file__).parent.parent / "outputs" / "analysis"
  output_dir.mkdir(parents=True, exist_ok=True)

  output_path = output_dir / "v3_meteor_by_question.png"

  print("Creating METEOR by question chart...")
  create_meteor_by_question_chart(df, output_path)

  print("\n" + "=" * 80)
  print("Analysis complete!")
  print("=" * 80)


if __name__ == "__main__":
  main()
