"""Script to create a heatmap of model ratings from v3 data.
X-axis: Model being evaluated (model response)
Y-axis: Model doing the evaluation (evaluator)
Values: Average rating scores (3x3: each model rated each other model once
per question)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def load_v3_data():
  """Load the v3 evaluations CSV data."""
  csv_path = (
    Path(__file__).parent.parent / "outputs" / "v3" / "csv" / "evaluations.csv"
  )
  df = pd.read_csv(csv_path)

  # Filter only solvable questions with actual evaluations
  df = df[df["question_type"] == "solvable"].copy()
  df = df[df["evaluated_model"].notna()].copy()

  return df


def create_rating_heatmap(df, output_path):
  """Create a heatmap showing average ratings.
  X-axis: evaluated_model (the model being rated)
  Y-axis: evaluator_model (the model doing the rating)
  """
  # Calculate average rating for each evaluator-evaluated pair
  heatmap_data = (
    df.groupby(["evaluator_model", "evaluated_model"])["score"]
    .mean()
    .reset_index()
  )

  # Pivot to create matrix format
  pivot_table = heatmap_data.pivot(
    index="evaluator_model", columns="evaluated_model", values="score"
  )

  # Extract model names (remove provider prefix for cleaner display)
  def clean_model_name(model):
    if "/" in model:
      return model.split("/")[-1]
    return model

  pivot_table.index = [clean_model_name(idx) for idx in pivot_table.index]
  pivot_table.columns = [clean_model_name(col) for col in pivot_table.columns]

  # Create custom colormap (black to blue - higher ratings = bluer)
  from matplotlib.colors import LinearSegmentedColormap

  colors = ["#141414", "#89b9ff"]
  n_bins = 100
  cmap = LinearSegmentedColormap.from_list("custom", colors, N=n_bins)

  # Create the heatmap with transparent background and white text
  plt.figure(figsize=(10, 8), facecolor="none")
  ax = plt.gca()
  ax.set_facecolor("none")

  sns.heatmap(
    pivot_table,
    annot=True,
    fmt=".2f",
    cmap=cmap,
    center=3.0,
    vmin=1.0,
    vmax=5.0,
    cbar_kws={"label": "Average Rating"},
    linewidths=0.5,
    linecolor="white",
    annot_kws={"color": "white", "fontsize": 10},
  )

  # Change annotation colors based on cell value
  for text in ax.texts:
    value = float(text.get_text())
    # Black text on light cells (>= 4.5), white text on dark cells (< 4.5).
    if value >= 4.5:
      text.set_color("black")
    else:
      text.set_color("white")

  plt.title(
    "Model Rating Heatmap (v3 Data)\nEvaluator vs Evaluated Model",
    fontsize=14,
    pad=20,
    color="white",
  )
  plt.xlabel(
    "Model Being Evaluated (Response Model)",
    fontsize=12,
    labelpad=10,
    color="white",
  )
  plt.ylabel("Evaluator Model", fontsize=12, labelpad=10, color="white")

  # Set tick colors to white
  ax.tick_params(colors="white", which="both")
  plt.setp(ax.get_xticklabels(), color="white")
  plt.setp(ax.get_yticklabels(), color="white")

  # Set colorbar label color to white
  cbar = ax.collections[0].colorbar
  cbar.set_label("Average Rating", color="white")
  cbar.ax.tick_params(colors="white")
  plt.setp(cbar.ax.get_yticklabels(), color="white")

  # Rotate labels for better readability
  plt.xticks(rotation=45, ha="right")
  plt.yticks(rotation=0)

  plt.tight_layout()
  plt.savefig(output_path, dpi=300, bbox_inches="tight", transparent=True)
  print(f"Heatmap saved to: {output_path}")

  # Print statistics
  print("\n" + "=" * 60)
  print("Rating Statistics:")
  print("=" * 60)
  print(f"\nTotal evaluations: {len(df)}")
  print(f"Number of questions: {df['question_id'].nunique()}")
  print(f"Number of evaluator models: {df['evaluator_model'].nunique()}")
  print(f"Number of evaluated models: {df['evaluated_model'].nunique()}")

  print("\n" + "-" * 60)
  print("Average Ratings Matrix:")
  print("-" * 60)
  print(pivot_table.to_string())

  print("\n" + "-" * 60)
  print("Count of ratings per evaluator-evaluated pair:")
  print("-" * 60)
  count_matrix = (
    df.groupby(["evaluator_model", "evaluated_model"])
    .size()
    .reset_index(name="count")
  )
  count_pivot = count_matrix.pivot(
    index="evaluator_model", columns="evaluated_model", values="count"
  )
  count_pivot.index = [clean_model_name(idx) for idx in count_pivot.index]
  count_pivot.columns = [clean_model_name(col) for col in count_pivot.columns]
  print(count_pivot.to_string())

  print("\n" + "-" * 60)
  print("Overall Statistics:")
  print("-" * 60)
  print(f"Mean rating: {df['score'].mean():.2f}")
  print(f"Median rating: {df['score'].median():.2f}")
  print(f"Std deviation: {df['score'].std():.2f}")
  print(f"Min rating: {df['score'].min():.2f}")
  print(f"Max rating: {df['score'].max():.2f}")

  return pivot_table


def main():
  """Main function to generate the heatmap."""
  print("Loading v3 evaluation data...")
  df = load_v3_data()

  output_dir = Path(__file__).parent.parent / "outputs" / "analysis"
  output_dir.mkdir(parents=True, exist_ok=True)

  output_path = output_dir / "v3_rating_heatmap.png"

  print("Creating rating heatmap...")
  create_rating_heatmap(df, output_path)

  print("\n" + "=" * 60)
  print("Analysis complete!")
  print("=" * 60)


if __name__ == "__main__":
  main()
