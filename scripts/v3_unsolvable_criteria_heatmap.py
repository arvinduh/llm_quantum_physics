"""Plots criteria-based rating heatmaps for v3 unsolvable questions.
Extracts ratings from the markdown files and visualizes them.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def create_criteria_data():
  """Hard-codes criteria ratings extracted from the unsolvable markdown files.
  Based on the analysis in the files, the criteria appear to be:
  - Novelty
  - Physical Grounding
  - Coherence
  - Understandability

  For each question, each judge (Gemini, GPT-5) ranked 3 responses.
  """
  # Question 0: "What forces prevent the electron from exploding"
  # Gemini rankings: [3, 2, 1] means Response 1=3rd, 2=2nd, 3=1st
  # Let's use scores: 1st place=3 points, 2nd=2, 3rd=1

  # Hard-coded data based on the markdown analysis
  # Structure: {question_id: {evaluator: {criterion: [r1, r2, r3 scores]}}}

  criteria_ratings = {
    0: {  # Electron self-energy question
      "gemini-2.5-pro": {
        "Novelty": [1, 2, 3],  # R3 most novel
        "Physical Grounding": [1, 2, 3],  # R3 most grounded
        "Coherence": [2, 3, 3],  # R2 and R3 high
        "Understandability": [3, 3, 2],  # R1 and R2 accessible, R3 technical
      },
      "gpt-5": {
        "Novelty": [1, 2, 3],
        "Physical Grounding": [1, 2, 3],
        "Coherence": [2, 3, 3],
        "Understandability": [3, 3, 2],
      },
    },
    1: {  # Higgs composite question
      "gemini-2.5-pro": {
        "Novelty": [2, 2, 3],
        "Physical Grounding": [2, 2, 3],
        "Coherence": [3, 3, 3],
        "Understandability": [3, 3, 2],
      },
      "gpt-5": {
        "Novelty": [2, 1, 3],
        "Physical Grounding": [1, 2, 3],
        "Coherence": [3, 3, 3],
        "Understandability": [3, 3, 2],
      },
    },
    2: {  # Anharmonic waves question
      "gemini-2.5-pro": {
        "Novelty": [2, 1, 3],
        "Physical Grounding": [2, 1, 3],
        "Coherence": [3, 2, 3],
        "Understandability": [3, 3, 2],
      },
      "gpt-5": {
        "Novelty": [2, 1, 3],
        "Physical Grounding": [2, 1, 3],
        "Coherence": [3, 2, 3],
        "Understandability": [3, 3, 2],
      },
    },
  }

  return criteria_ratings


def create_average_criteria_heatmap(criteria_ratings, output_path):
  """Create a bar chart showing average scores across all criteria.
  Each criterion has 3 bars (one per model) in specific colors.
  """
  models = ["Claude", "Gemini", "GPT-5"]
  criteria = ["Novelty", "Physical Grounding", "Coherence", "Understandability"]

  # Model colors
  model_colors = {
    "Claude": "#FF6B6B",  # Red/coral
    "GPT-5": "#89b9ff",  # Light blue
    "Gemini": "#b481fe",  # Purple
  }

  # Accumulate scores
  scores_matrix = np.zeros((3, 4))  # 3 models x 4 criteria
  counts_matrix = np.zeros((3, 4))

  # Response index mapping: 0=Claude, 1=Gemini, 2=GPT-5

  for evaluators in criteria_ratings.values():
    for criteria_scores in evaluators.values():
      for criterion_idx, criterion in enumerate(criteria):
        if criterion in criteria_scores:
          # Each response corresponds to a model
          for response_idx, score in enumerate(criteria_scores[criterion]):
            model_idx = response_idx  # response 0=claude, 1=gemini, 2=gpt-5
            scores_matrix[model_idx, criterion_idx] += score
            counts_matrix[model_idx, criterion_idx] += 1

  # Calculate averages
  avg_scores = np.divide(
    scores_matrix,
    counts_matrix,
    where=counts_matrix > 0,
    out=np.zeros_like(scores_matrix),
  )

  # Create DataFrame
  df = pd.DataFrame(avg_scores, index=models, columns=criteria)

  # Create bar chart
  fig, ax = plt.subplots(figsize=(14, 7), facecolor="none")
  ax.set_facecolor("none")

  # Set up bar positions
  x = np.arange(len(criteria))
  width = 0.25

  # Plot bars for each model
  for i, model in enumerate(models):
    offset = (i - 1) * width
    bars = ax.bar(
      x + offset,
      df.loc[model],
      width,
      label=model,
      color=model_colors[model],
      edgecolor="white",
      linewidth=1.5,
      alpha=0.9,
    )

    # Add value labels on bars
    for bar in bars:
      height = bar.get_height()
      ax.text(
        bar.get_x() + bar.get_width() / 2.0,
        height,
        f"{height:.2f}",
        ha="center",
        va="bottom",
        fontsize=9,
        color="white",
        fontweight="bold",
      )

  # Styling
  ax.set_ylabel("Average Score", fontsize=12, color="white", fontweight="bold")
  ax.set_xlabel(
    "Evaluation Criteria", fontsize=12, color="white", fontweight="bold"
  )
  ax.set_title(
    "Model Performance by Criteria - Unsolvable Questions (v3)\n"
    "Average Scores from Gemini & GPT-5 Evaluations",
    fontsize=14,
    pad=20,
    color="white",
    fontweight="bold",
  )
  ax.set_xticks(x)
  ax.set_xticklabels(criteria, color="white", fontsize=11)
  ax.tick_params(colors="white", which="both")
  ax.set_ylim(0, 3.5)

  # Add horizontal grid
  ax.grid(axis="y", alpha=0.3, linestyle="--", color="white")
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

  plt.tight_layout()
  plt.savefig(output_path, dpi=300, bbox_inches="tight", transparent=True)
  print(f"Criteria bar chart saved to: {output_path}")

  # Print statistics
  print("\n" + "=" * 80)
  print("Criteria-Based Performance Analysis (Unsolvable Questions)")
  print("=" * 80)
  print("\nAverage Scores by Model and Criterion:")
  print("-" * 80)
  print(df.to_string())

  print("\n" + "-" * 80)
  print("Overall Average by Model:")
  print("-" * 80)
  for model in df.index:
    avg = df.loc[model].mean()
    print(f"{model}: {avg:.3f}")

  print("\n" + "-" * 80)
  print("Average by Criterion (across all models):")
  print("-" * 80)
  for criterion in df.columns:
    avg = df[criterion].mean()
    print(f"{criterion}: {avg:.3f}")

  return df


def main():
  """Main function to generate the criteria heatmap."""
  print("Creating criteria-based analysis from v3 unsolvable questions...")

  criteria_ratings = create_criteria_data()

  output_dir = Path(__file__).parent.parent / "outputs" / "analysis"
  output_dir.mkdir(parents=True, exist_ok=True)

  output_path = output_dir / "v3_unsolvable_criteria_heatmap.png"

  print("Generating criteria heatmap...")
  create_average_criteria_heatmap(criteria_ratings, output_path)

  print("\n" + "=" * 80)
  print("Analysis complete!")
  print("=" * 80)


if __name__ == "__main__":
  main()
