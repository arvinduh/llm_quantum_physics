"""Unsolvable Question Analysis
Visualizes how judge models rank response models on open research questions.
Shows potential biases and agreement patterns in creative hypothesis evaluation.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# Set dark theme styling
sns.set_style("darkgrid")
plt.rcParams["figure.dpi"] = 100
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["savefig.transparent"] = True
plt.rcParams["figure.facecolor"] = "none"
plt.rcParams["axes.facecolor"] = "none"
plt.rcParams["font.size"] = 11
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.labelsize"] = 12
plt.rcParams["legend.fontsize"] = 10
plt.rcParams["text.color"] = "white"
plt.rcParams["axes.labelcolor"] = "white"
plt.rcParams["axes.edgecolor"] = "white"
plt.rcParams["xtick.color"] = "white"
plt.rcParams["ytick.color"] = "white"
plt.rcParams["grid.color"] = "white"
plt.rcParams["grid.alpha"] = 0.2

# Consistent color mapping
MODEL_COLORS = {
  "anthropic/claude-sonnet-4.5": "#FF6B6B",
  "openai/gpt-5": "#89b9ff",
  "google/gemini-2.5-pro": "#b481fe",
}


def load_unsolvable_data():
  """Load unsolvable CSV data."""
  base_dir = Path(__file__).parent.parent / "outputs" / "v3" / "csv"
  unsolvable_path = base_dir / "unsolvable.csv"

  if not unsolvable_path.exists():
    raise FileNotFoundError(f"CSV not found: {unsolvable_path}")

  df = pd.read_csv(unsolvable_path)
  print(f"✓ Loaded unsolvable data: {len(df)} rows")
  print(f"  Models: {df['model'].unique()}")
  print(f"  Questions: {df['question_id'].nunique()}")

  return df


def create_ranking_heatmap(df, output_dir):
  """Create a heatmap showing average rankings.
  Rows: Response writers (models generating hypotheses)
  Columns: Judges (models ranking hypotheses)
  Values: Average rank (1=best, higher=worse)
  """
  # Get ranking columns
  rank_cols = [col for col in df.columns if "_rank" in col]

  # Pivot: rows=response models, columns=judge models, values=avg rank
  pivot_data = []

  for response_model in df["model"].unique():
    row_data = {"Response Model": response_model.split("/")[-1]}
    model_df = df[df["model"] == response_model]

    for rank_col in rank_cols:
      judge_name = rank_col.replace("_rank", "").split("/")[-1]
      # Average rank across all questions (exclude 0s which mean "didn't rank")
      ranks = model_df[rank_col]
      non_zero_ranks = ranks[ranks > 0]
      avg_rank = non_zero_ranks.mean() if len(non_zero_ranks) > 0 else np.nan
      row_data[judge_name] = avg_rank

    pivot_data.append(row_data)

  pivot_df = pd.DataFrame(pivot_data)
  pivot_df = pivot_df.set_index("Response Model")

  # Create figure
  fig, ax = plt.subplots(figsize=(10, 8))
  fig.patch.set_alpha(0)

  # Create heatmap (lower numbers = better rank = darker color)
  # Use reversed colormap so lower ranks (better) are more intense
  sns.heatmap(
    pivot_df,
    annot=True,
    fmt=".2f",
    cmap="RdYlGn_r",
    linewidths=2,
    linecolor="white",
    cbar_kws={"label": "Average Rank (1=Best, 3=Worst)"},
    vmin=1,
    vmax=3,
    center=2,
    ax=ax,
    annot_kws={"fontsize": 12, "fontweight": "bold"},
  )

  ax.set_title(
    "Unsolvable Questions: Judge Rankings of Response Models\n"
    "Lower Rank = Better Hypothesis",
    fontweight="bold",
    fontsize=14,
    pad=20,
    color="white",
  )
  ax.set_xlabel(
    "Judge Model (Evaluator)", fontweight="bold", fontsize=13, color="white"
  )
  ax.set_ylabel(
    "Response Model (Hypothesis Writer)",
    fontweight="bold",
    fontsize=13,
    color="white",
  )

  # Style the colorbar
  cbar = ax.collections[0].colorbar
  cbar.ax.yaxis.set_tick_params(color="white")
  cbar.ax.yaxis.label.set_color("white")
  plt.setp(plt.getp(cbar.ax.axes, "yticklabels"), color="white")

  # Rotate labels
  ax.set_xticklabels(
    ax.get_xticklabels(), rotation=45, ha="right", color="white", fontsize=11
  )
  ax.set_yticklabels(
    ax.get_yticklabels(), rotation=0, color="white", fontsize=11
  )

  plt.tight_layout()
  output_path = output_dir / "unsolvable_ranking_heatmap.png"
  plt.savefig(output_path, dpi=300, bbox_inches="tight")
  print(f"✓ Saved: {output_path.name}")
  plt.close()


def create_bias_analysis(df, output_dir):
  """Analyze potential self-bias: Do models rank their own responses higher?"""
  rank_cols = [col for col in df.columns if "_rank" in col]

  bias_data = []

  for model in df["model"].unique():
    model_short = model.split("/")[-1]
    model_df = df[df["model"] == model]

    # Check if this model has a ranking column (i.e., was also a judge)
    model_rank_col = f"{model}_rank"
    if model_rank_col in rank_cols:
      # Self-ranking
      self_ranks = model_df[model_rank_col]
      self_ranks = self_ranks[self_ranks > 0]
      avg_self_rank = self_ranks.mean() if len(self_ranks) > 0 else np.nan

      # Other rankings (average across other judges)
      other_cols = [col for col in rank_cols if col != model_rank_col]
      other_ranks = []
      for col in other_cols:
        ranks = model_df[col]
        ranks = ranks[ranks > 0]
        if len(ranks) > 0:
          other_ranks.extend(ranks.tolist())
      avg_other_rank = np.mean(other_ranks) if len(other_ranks) > 0 else np.nan

      bias_data.append(
        {
          "Model": model_short,
          "Self-Rank": avg_self_rank,
          "Peer-Rank": avg_other_rank,
          "Bias": avg_self_rank - avg_other_rank
          if not np.isnan(avg_self_rank) and not np.isnan(avg_other_rank)
          else 0,
        }
      )

  bias_df = pd.DataFrame(bias_data)

  # Create grouped bar chart
  fig, ax = plt.subplots(figsize=(12, 7))
  fig.patch.set_alpha(0)

  x = np.arange(len(bias_df))
  width = 0.35

  # Get colors for each model
  colors_list = [
    MODEL_COLORS.get(
      "anthropic/claude-sonnet-4.5"
      if "claude" in m.lower()
      else "openai/gpt-5"
      if "gpt" in m.lower()
      else "google/gemini-2.5-pro",
      "#999999",
    )
    for m in bias_df["Model"]
  ]

  bars1 = ax.bar(
    x - width / 2,
    bias_df["Self-Rank"],
    width,
    label="Self-Rank (How model ranks itself)",
    alpha=0.85,
    edgecolor="white",
    linewidth=1.5,
    color=colors_list,
  )
  bars2 = ax.bar(
    x + width / 2,
    bias_df["Peer-Rank"],
    width,
    label="Peer-Rank (How others rank it)",
    alpha=0.85,
    edgecolor="white",
    linewidth=1.5,
    color=["#cccccc"] * len(bias_df),
  )

  ax.set_xlabel("Model", fontweight="bold", fontsize=13, color="white")
  ax.set_ylabel(
    "Average Rank (1=Best, 3=Worst)",
    fontweight="bold",
    fontsize=13,
    color="white",
  )
  ax.set_title(
    "Self-Bias Analysis: Do Models Favor Their Own Hypotheses?\n"
    "Lower Rank = Better",
    fontweight="bold",
    fontsize=14,
    pad=20,
    color="white",
  )
  ax.set_xticks(x)
  ax.set_xticklabels(bias_df["Model"], color="white", fontsize=11)
  ax.legend(
    loc="upper left",
    framealpha=0.9,
    facecolor="#1a1a1a",
    edgecolor="white",
    labelcolor="white",
  )
  ax.grid(axis="y", alpha=0.25, color="white")
  ax.spines["top"].set_visible(False)
  ax.spines["right"].set_visible(False)
  ax.spines["left"].set_color("white")
  ax.spines["bottom"].set_color("white")

  # Add value labels
  for bars in [bars1, bars2]:
    for bar in bars:
      height = bar.get_height()
      if not np.isnan(height):
        ax.text(
          bar.get_x() + bar.get_width() / 2.0,
          height,
          f"{height:.2f}",
          ha="center",
          va="bottom",
          fontsize=10,
          fontweight="bold",
          color="white",
        )

  # Add a reference line at rank 2 (middle)
  ax.axhline(y=2, color="white", linestyle="--", alpha=0.5, linewidth=1)

  plt.tight_layout()
  output_path = output_dir / "unsolvable_bias_analysis.png"
  plt.savefig(output_path, dpi=300, bbox_inches="tight")
  print(f"✓ Saved: {output_path.name}")
  plt.close()


def create_agreement_matrix(df, output_dir):
  """Create a correlation matrix showing agreement between judges.
  Higher correlation = judges agree more on rankings.
  """
  rank_cols = [col for col in df.columns if "_rank" in col]

  # Create correlation matrix between judges
  rank_data = df[rank_cols].replace(0, np.nan)  # Treat 0 as missing

  # Rename columns for clarity
  renamed_cols = {
    col: col.replace("_rank", "").split("/")[-1] for col in rank_cols
  }
  rank_data = rank_data.rename(columns=renamed_cols)

  # Calculate correlation
  corr_matrix = rank_data.corr(
    method="spearman"
  )  # Spearman for rank correlation

  # Create figure
  fig, ax = plt.subplots(figsize=(9, 8))
  fig.patch.set_alpha(0)

  # Create heatmap
  sns.heatmap(
    corr_matrix,
    annot=True,
    fmt=".3f",
    cmap="coolwarm",
    linewidths=2,
    linecolor="white",
    cbar_kws={"label": "Spearman's Rank Correlation"},
    vmin=-1,
    vmax=1,
    center=0,
    ax=ax,
    annot_kws={"fontsize": 11, "fontweight": "bold"},
  )

  ax.set_title(
    "Judge Agreement Matrix\nHow Similarly Do Judges Rank Hypotheses?",
    fontweight="bold",
    fontsize=14,
    pad=20,
    color="white",
  )
  ax.set_xlabel("Judge Model", fontweight="bold", fontsize=13, color="white")
  ax.set_ylabel("Judge Model", fontweight="bold", fontsize=13, color="white")

  # Style the colorbar
  cbar = ax.collections[0].colorbar
  cbar.ax.yaxis.set_tick_params(color="white")
  cbar.ax.yaxis.label.set_color("white")
  plt.setp(plt.getp(cbar.ax.axes, "yticklabels"), color="white")

  # Rotate labels
  ax.set_xticklabels(
    ax.get_xticklabels(), rotation=45, ha="right", color="white", fontsize=11
  )
  ax.set_yticklabels(
    ax.get_yticklabels(), rotation=0, color="white", fontsize=11
  )

  plt.tight_layout()
  output_path = output_dir / "unsolvable_judge_agreement.png"
  plt.savefig(output_path, dpi=300, bbox_inches="tight")
  print(f"✓ Saved: {output_path.name}")
  plt.close()


def generate_statistical_summary(df, output_dir):
  """Generate text summary with key statistics."""
  output_path = output_dir / "unsolvable_statistics.txt"

  rank_cols = [col for col in df.columns if "_rank" in col]

  with open(output_path, "w", encoding="utf-8") as f:
    f.write("=" * 80 + "\n")
    f.write("UNSOLVABLE QUESTIONS ANALYSIS - STATISTICAL SUMMARY\n")
    f.write("=" * 80 + "\n\n")

    f.write("Dataset: v3 - 3 unsolvable physics research questions\n")
    f.write(f"Models: {', '.join(df['model'].unique())}\n\n")

    f.write("RANKING OVERVIEW:\n")
    f.write("-" * 80 + "\n")
    f.write("Ranking scale: 1 = Best hypothesis, 2 = Middle, 3 = Worst\n")
    f.write("(Rankings of 0 indicate the model didn't rank that response)\n\n")

    f.write("AVERAGE RANKINGS BY RESPONSE MODEL:\n")
    f.write("-" * 80 + "\n")
    for model in df["model"].unique():
      model_short = model.split("/")[-1]
      model_df = df[df["model"] == model]

      f.write(f"\n{model_short} (as hypothesis writer):\n")

      for rank_col in rank_cols:
        judge_name = rank_col.replace("_rank", "").split("/")[-1]
        ranks = model_df[rank_col]
        non_zero_ranks = ranks[ranks > 0]
        avg_rank = non_zero_ranks.mean() if len(non_zero_ranks) > 0 else 0

        f.write(f"  Ranked by {judge_name}: {avg_rank:.2f}\n")

    f.write("\n\nSELF-BIAS ANALYSIS:\n")
    f.write("-" * 80 + "\n")
    f.write(
      "Do models rank their own hypotheses differently than peers do?\n\n"
    )

    for model in df["model"].unique():
      model_short = model.split("/")[-1]
      model_df = df[df["model"] == model]
      model_rank_col = f"{model}_rank"

      if model_rank_col in rank_cols:
        self_ranks = model_df[model_rank_col]
        self_ranks = self_ranks[self_ranks > 0]
        avg_self = self_ranks.mean() if len(self_ranks) > 0 else np.nan

        other_cols = [col for col in rank_cols if col != model_rank_col]
        other_ranks = []
        for col in other_cols:
          ranks = model_df[col]
          ranks = ranks[ranks > 0]
          if len(ranks) > 0:
            other_ranks.extend(ranks.tolist())
        avg_other = np.mean(other_ranks) if len(other_ranks) > 0 else np.nan

        if not np.isnan(avg_self) and not np.isnan(avg_other):
          bias = avg_self - avg_other
          f.write(f"{model_short}:\n")
          f.write(f"  Self-rank: {avg_self:.2f}\n")
          f.write(f"  Peer-rank: {avg_other:.2f}\n")
          f.write(f"  Bias: {bias:+.2f} ")
          if bias < -0.1:
            f.write("(ranks itself BETTER than peers do)\n")
          elif bias > 0.1:
            f.write("(ranks itself WORSE than peers do - modest!)\n")
          else:
            f.write("(neutral - ranks itself similarly to peers)\n")
          f.write("\n")

    f.write("\n" + "=" * 80 + "\n")
    f.write("KEY INSIGHTS:\n")
    f.write("=" * 80 + "\n\n")
    f.write(
      "1. RANKING CONSISTENCY: Check if all judges agree on the best "
      "hypotheses\n"
    )
    f.write(
      "   or if there's significant disagreement "
      "(visible in heatmap colors)\n\n"
    )
    f.write(
      "2. SELF-BIAS: Models may show modesty (rank themselves worse) or\n"
    )
    f.write(
      "   overconfidence (rank themselves better) compared to "
      "peer evaluations\n\n"
    )
    f.write(
      "3. JUDGE AGREEMENT: High correlation between judges suggests objective\n"
    )
    f.write(
      "   quality differences; low correlation suggests "
      "subjective preferences\n\n"
    )

    f.write("=" * 80 + "\n")

  print(f"✓ Saved: {output_path.name}")


def main():
  """Main execution."""
  print("\n" + "=" * 80)
  print("UNSOLVABLE QUESTIONS ANALYSIS")
  print("=" * 80 + "\n")

  # Load data
  df = load_unsolvable_data()

  # Create output directory
  output_dir = Path(__file__).parent.parent / "outputs" / "analysis"
  output_dir.mkdir(parents=True, exist_ok=True)

  print("\nGenerating visualizations...")
  print("-" * 80)

  # Generate all plots
  create_ranking_heatmap(df, output_dir)
  create_bias_analysis(df, output_dir)
  create_agreement_matrix(df, output_dir)

  print("-" * 80)

  # Generate statistics
  print("\nGenerating statistical summary...")
  generate_statistical_summary(df, output_dir)

  print("\n" + "=" * 80)
  print("✓ ANALYSIS COMPLETE!")
  print("=" * 80)
  print(f"\nOutputs saved to: {output_dir}")
  print("\nGenerated files:")
  print("  • unsolvable_ranking_heatmap.png - Judge × Response model rankings")
  print("  • unsolvable_bias_analysis.png - Self-bias comparison")
  print("  • unsolvable_judge_agreement.png - Inter-judge correlation")
  print("  • unsolvable_statistics.txt - Detailed numerical analysis")
  print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
  main()
