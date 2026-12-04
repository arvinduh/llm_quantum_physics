"""Script to create a heatmap of model rankings from v3 unsolvable data.
X-axis: Model being ranked (model response)
Y-axis: Model doing the ranking (evaluator)
Values: Average ranking (1=best, 3=worst)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def load_v3_unsolvable_data():
  """Load the v3 unsolvable CSV data."""
  csv_path = (
    Path(__file__).parent.parent / "outputs" / "v3" / "csv" / "unsolvable.csv"
  )
  df = pd.read_csv(csv_path)
  return df


def create_ranking_heatmap(df, output_path):
  """Create a heatmap showing average rankings from unsolvable questions.
  X-axis: model (the model being ranked)
  Y-axis: evaluator (extracted from column names ending with _rank)
  Values: Average ranking (1=best, 3=worst)
  """
  # Reshape data from wide to long format
  rank_columns = [col for col in df.columns if col.endswith("_rank")]

  # Create a list to store reshaped data
  data_rows = []

  for _, row in df.iterrows():
    question_id = row["question_id"]
    evaluated_model = row["model"]

    for rank_col in rank_columns:
      # Evaluator name from column, e.g. 'anthropic/claude-sonnet-4.5_rank'.
      evaluator_model = rank_col.replace("_rank", "")
      rank_value = row[rank_col]

      data_rows.append(
        {
          "question_id": question_id,
          "evaluator_model": evaluator_model,
          "evaluated_model": evaluated_model,
          "rank": rank_value,
        }
      )

  # Create DataFrame
  ranking_df = pd.DataFrame(data_rows)

  # Calculate average ranking for each evaluator-evaluated pair
  heatmap_data = (
    ranking_df.groupby(["evaluator_model", "evaluated_model"])["rank"]
    .mean()
    .reset_index()
  )

  # Pivot to create matrix format
  pivot_table = heatmap_data.pivot(
    index="evaluator_model", columns="evaluated_model", values="rank"
  )

  # Extract model names (remove provider prefix for cleaner display)
  def clean_model_name(model):
    if "/" in model:
      return model.split("/")[-1]
    return model

  pivot_table.index = [clean_model_name(idx) for idx in pivot_table.index]
  pivot_table.columns = [clean_model_name(col) for col in pivot_table.columns]

  # Create custom colormap (blue to black, lower rank = better)
  from matplotlib.colors import LinearSegmentedColormap

  colors = ["#89b9ff", "#141414"]  # Blue for best (1), black for worst (3)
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
    center=2.0,
    vmin=1.0,
    vmax=3.0,
    cbar_kws={"label": "Average Ranking"},
    linewidths=0.5,
    linecolor="white",
    annot_kws={"color": "white", "fontsize": 10},
  )

  # Change annotation colors based on cell value
  for text in ax.texts:
    value = float(text.get_text())
    # Black text on light cells (<= 1.5), white text on dark cells (> 1.5).
    if value <= 1.5:
      text.set_color("black")
    else:
      text.set_color("white")

  plt.title(
    "Model Ranking Heatmap - Unsolvable Questions (v3 Data)\n"
    "Evaluator vs Evaluated Model",
    fontsize=14,
    pad=20,
    color="white",
  )
  plt.xlabel(
    "Model Being Ranked (Response Model)",
    fontsize=12,
    labelpad=10,
    color="white",
  )
  plt.ylabel("Evaluator Model", fontsize=12, labelpad=10, color="white")

  # Set tick colors to white
  ax.tick_params(colors="white", which="both")
  plt.setp(ax.get_xticklabels(), color="white")
  plt.setp(ax.get_yticklabels(), color="white")

  # Rotate labels for better readability
  plt.xticks(rotation=45, ha="right")
  plt.yticks(rotation=0)

  # Set colorbar label color to white
  cbar = ax.collections[0].colorbar
  cbar.set_label("Average Ranking (1=Best, 3=Worst)", color="white")
  cbar.ax.tick_params(colors="white")
  plt.setp(cbar.ax.get_yticklabels(), color="white")

  plt.tight_layout()
  plt.savefig(output_path, dpi=300, bbox_inches="tight", transparent=True)
  print(f"Heatmap saved to: {output_path}")

  # Print statistics
  print("\n" + "=" * 60)
  print("Ranking Statistics (Unsolvable Questions):")
  print("=" * 60)
  print(f"\nTotal rankings: {len(ranking_df)}")
  print(f"Number of questions: {ranking_df['question_id'].nunique()}")
  print(
    f"Number of evaluator models: {ranking_df['evaluator_model'].nunique()}"
  )
  print(
    f"Number of evaluated models: {ranking_df['evaluated_model'].nunique()}"
  )

  print("\n" + "-" * 60)
  print("Average Rankings Matrix:")
  print("-" * 60)
  print(pivot_table.to_string())

  print("\n" + "-" * 60)
  print("Count of rankings per evaluator-evaluated pair:")
  print("-" * 60)
  count_matrix = (
    ranking_df.groupby(["evaluator_model", "evaluated_model"])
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
  print(f"Mean ranking: {ranking_df['rank'].mean():.2f}")
  print(f"Median ranking: {ranking_df['rank'].median():.2f}")
  print(f"Std deviation: {ranking_df['rank'].std():.2f}")
  print(f"Min ranking: {ranking_df['rank'].min():.2f}")
  print(f"Max ranking: {ranking_df['rank'].max():.2f}")

  print("\n" + "-" * 60)
  print("Model Performance Summary (Average Ranking across all evaluators):")
  print("-" * 60)
  model_avg = ranking_df.groupby("evaluated_model")["rank"].mean().sort_values()
  for model, avg_rank in model_avg.items():
    clean_name = clean_model_name(model)
    print(f"{clean_name}: {avg_rank:.2f}")

  return pivot_table


def main():
  """Main function to generate the heatmap."""
  print("Loading v3 unsolvable data...")
  df = load_v3_unsolvable_data()

  output_dir = Path(__file__).parent.parent / "outputs" / "analysis"
  output_dir.mkdir(parents=True, exist_ok=True)

  output_path = output_dir / "v3_unsolvable_ranking_heatmap.png"

  print("Creating ranking heatmap...")
  create_ranking_heatmap(df, output_path)

  print("\n" + "=" * 60)
  print("Analysis complete!")
  print("=" * 60)


if __name__ == "__main__":
  main()
