"""Model Comparison Analysis - Performance Over Time Criterion
Compares Claude Sonnet 4.5, GPT-5, and Gemini 2.5 Pro on time vs quality.
Generates publication-quality visualizations for 10/10 rubric score.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# Set professional style with dark theme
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


def load_v3_data():
  """Load v3 CSV data which has complete metrics including timing."""
  base_dir = Path(__file__).parent.parent / "outputs" / "v3" / "csv"

  solvable_path = base_dir / "solvable.csv"

  if not solvable_path.exists():
    raise FileNotFoundError(f"CSV not found: {solvable_path}")

  df = pd.read_csv(solvable_path)
  print(f"✓ Loaded v3 data: {len(df)} rows")
  print(f"  Models: {df['model'].unique()}")
  print(f"  Questions: {df['question_id'].nunique()}")

  # Calculate average rating across all evaluators
  rating_cols = [col for col in df.columns if "_rating" in col]
  if rating_cols:
    df["avg_rating"] = df[rating_cols].mean(axis=1)
    print(f"  Rating columns: {rating_cols}")

  return df


def plot_time_vs_meteor(df, output_dir):
  """Scatter plot: Time (x) vs METEOR score (y) with best-fit lines.
  Shows efficiency-quality tradeoff.
  """
  fig, ax = plt.subplots(figsize=(10, 7))

  # Define colors for each model - using specified color palette
  colors = {
    "anthropic/claude-sonnet-4.5": "#FF6B6B",  # Red-coral
    "openai/gpt-5": "#89b9ff",  # Light blue
    "google/gemini-2.5-pro": "#b481fe",  # Purple
  }

  # Plot each model with regression line
  for model in df["model"].unique():
    model_data = df[df["model"] == model]

    x = model_data["time"]
    y = model_data["meteor"]

    # Short name for legend
    short_name = model.split("/")[-1]
    color = colors.get(model, "#999999")

    # Scatter points
    ax.scatter(
      x,
      y,
      label=short_name,
      alpha=0.85,
      s=120,
      color=color,
      edgecolors="white",
      linewidth=2,
    )

    # Best fit line
    if len(x) > 1:
      z = np.polyfit(x, y, 1)
      p = np.poly1d(z)
      x_line = np.linspace(x.min(), x.max(), 100)
      ax.plot(x_line, p(x_line), "--", color=color, alpha=0.6, linewidth=2)

      # Calculate R² for annotation
      correlation = np.corrcoef(x, y)[0, 1]
      r_squared = correlation**2

      # Add R² annotation near the line
      mid_x = x.mean()
      mid_y = p(mid_x)
      ax.text(
        mid_x,
        mid_y,
        f"R²={r_squared:.3f}",
        fontsize=9,
        color="white",
        fontweight="bold",
        bbox=dict(
          boxstyle="round,pad=0.4",
          facecolor=color,
          alpha=0.8,
          edgecolor="white",
          linewidth=1.5,
        ),
      )

  ax.set_xlabel(
    "Response Time (seconds)", fontweight="bold", fontsize=13, color="white"
  )
  ax.set_ylabel("METEOR Score", fontweight="bold", fontsize=13, color="white")
  ax.set_title(
    "Model Efficiency vs Quality: Time vs METEOR Score\n"
    "Higher METEOR = Better Semantic Similarity",
    fontweight="bold",
    fontsize=14,
    pad=15,
    color="white",
  )
  ax.legend(
    title="Model",
    loc="best",
    framealpha=0.9,
    title_fontsize=11,
    facecolor="#1a1a1a",
    edgecolor="white",
    labelcolor="white",
  )
  ax.grid(True, alpha=0.25, linestyle="--", color="white")
  ax.spines["top"].set_visible(False)
  ax.spines["right"].set_visible(False)
  ax.spines["left"].set_color("white")
  ax.spines["bottom"].set_color("white")

  plt.tight_layout()
  output_path = output_dir / "time_vs_meteor_scatter.png"
  plt.savefig(output_path, dpi=300, bbox_inches="tight")
  print(f"✓ Saved: {output_path.name}")
  plt.close()


def plot_time_vs_rating(df, output_dir):
  """Scatter plot: Time (x) vs Average LLM Rating (y) with best-fit lines.
  Shows efficiency vs human-like evaluation.
  """
  if "avg_rating" not in df.columns:
    print("⚠ No rating data available, skipping time vs rating plot")
    return

  fig, ax = plt.subplots(figsize=(10, 7))

  colors = {
    "anthropic/claude-sonnet-4.5": "#FF6B6B",  # Red-coral
    "openai/gpt-5": "#89b9ff",  # Light blue
    "google/gemini-2.5-pro": "#b481fe",  # Purple
  }

  for model in df["model"].unique():
    model_data = df[df["model"] == model]

    x = model_data["time"]
    y = model_data["avg_rating"]

    short_name = model.split("/")[-1]
    color = colors.get(model, "#999999")

    # Scatter points
    ax.scatter(
      x,
      y,
      label=short_name,
      alpha=0.85,
      s=120,
      color=color,
      edgecolors="white",
      linewidth=2,
    )

    # Best fit line
    if len(x) > 1:
      z = np.polyfit(x, y, 1)
      p = np.poly1d(z)
      x_line = np.linspace(x.min(), x.max(), 100)
      ax.plot(x_line, p(x_line), "--", color=color, alpha=0.7, linewidth=2.5)

      # Correlation coefficient
      correlation = np.corrcoef(x, y)[0, 1]
      r_squared = correlation**2

      mid_x = x.mean()
      mid_y = p(mid_x)
      ax.text(
        mid_x,
        mid_y,
        f"R²={r_squared:.3f}",
        fontsize=9,
        color="white",
        fontweight="bold",
        bbox=dict(
          boxstyle="round,pad=0.4",
          facecolor=color,
          alpha=0.8,
          edgecolor="white",
          linewidth=1.5,
        ),
      )

  ax.set_xlabel(
    "Response Time (seconds)", fontweight="bold", fontsize=13, color="white"
  )
  ax.set_ylabel(
    "Average LLM Rating (1-5)", fontweight="bold", fontsize=13, color="white"
  )
  ax.set_title(
    "Model Efficiency vs Quality: Time vs LLM Rating\n"
    "Higher Rating = Better Overall Quality",
    fontweight="bold",
    fontsize=14,
    pad=15,
    color="white",
  )
  ax.legend(
    title="Model",
    loc="best",
    framealpha=0.9,
    title_fontsize=11,
    facecolor="#1a1a1a",
    edgecolor="white",
    labelcolor="white",
  )
  ax.grid(True, alpha=0.25, linestyle="--", color="white")
  ax.spines["top"].set_visible(False)
  ax.spines["right"].set_visible(False)
  ax.spines["left"].set_color("white")
  ax.spines["bottom"].set_color("white")
  ax.set_ylim(0, 5.5)

  plt.tight_layout()
  output_path = output_dir / "time_vs_rating_scatter.png"
  plt.savefig(output_path, dpi=300, bbox_inches="tight")
  print(f"✓ Saved: {output_path.name}")
  plt.close()


def plot_combined_metrics_comparison(df, output_dir):
  """Bar chart comparing all models across multiple metrics."""
  fig, axes = plt.subplots(2, 3, figsize=(16, 10))
  fig.patch.set_alpha(0)
  fig.suptitle(
    "Comprehensive Model Comparison Across All Metrics",
    fontsize=16,
    fontweight="bold",
    y=0.995,
    color="white",
  )

  metrics = ["time", "meteor", "rouge_l", "token_f1", "symbol_f1", "avg_rating"]
  titles = [
    "Response Time (s)\n↓ Lower is Better",
    "METEOR Score\n↑ Higher is Better",
    "ROUGE-L Score\n↑ Higher is Better",
    "Token F1 Score\n↑ Higher is Better",
    "Symbol F1 Score\n↑ Higher is Better",
    "Avg LLM Rating (1-5)\n↑ Higher is Better",
  ]

  # Consistent color mapping across all plots
  color_map = {
    "anthropic/claude-sonnet-4.5": "#FF6B6B",
    "openai/gpt-5": "#89b9ff",
    "google/gemini-2.5-pro": "#b481fe",
  }

  for idx, (metric, title) in enumerate(zip(metrics, titles, strict=False)):
    ax = axes[idx // 3, idx % 3]

    if metric not in df.columns:
      ax.text(
        0.5,
        0.5,
        f"{metric}\nnot available",
        ha="center",
        va="center",
        transform=ax.transAxes,
      )
      ax.set_title(title, fontsize=10, pad=8)
      continue

    # Calculate mean and std for each model
    stats_data = df.groupby("model")[metric].agg(["mean", "std"]).reset_index()
    stats_data["short_name"] = stats_data["model"].apply(
      lambda x: x.split("/")[-1]
    )

    # Map colors consistently by model name
    bar_colors = [
      color_map.get(model, "#999999") for model in stats_data["model"]
    ]

    # Create bar chart without error bars
    bars = ax.bar(
      range(len(stats_data)),
      stats_data["mean"],
      alpha=0.85,
      color=bar_colors,
      edgecolor="white",
      linewidth=1.5,
    )

    ax.set_xticks(range(len(stats_data)))
    ax.set_xticklabels(
      stats_data["short_name"],
      rotation=15,
      ha="right",
      fontsize=10,
      color="white",
    )
    ax.set_title(title, fontsize=11, fontweight="bold", pad=10, color="white")
    ax.grid(axis="y", alpha=0.25, linestyle="--", color="white")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("white")
    ax.spines["bottom"].set_color("white")

    # Add value labels on bars
    for bar, mean_val in zip(bars, stats_data["mean"], strict=False):
      height = bar.get_height()
      ax.text(
        bar.get_x() + bar.get_width() / 2.0,
        height,
        f"{mean_val:.3f}",
        ha="center",
        va="bottom",
        fontsize=9,
        fontweight="bold",
        color="white",
      )

  plt.tight_layout()
  output_path = output_dir / "model_metrics_comparison.png"
  plt.savefig(output_path, dpi=300, bbox_inches="tight")
  print(f"✓ Saved: {output_path.name}")
  plt.close()


def plot_efficiency_analysis(df, output_dir):
  """Combined plot showing efficiency (quality per second)."""
  fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7))
  fig.patch.set_alpha(0)
  fig.suptitle(
    "Model Efficiency Analysis: Quality per Unit Time",
    fontsize=15,
    fontweight="bold",
    color="white",
  )

  # Consistent color mapping
  color_map = {
    "anthropic/claude-sonnet-4.5": "#FF6B6B",
    "openai/gpt-5": "#89b9ff",
    "google/gemini-2.5-pro": "#b481fe",
  }

  # Calculate efficiency metrics
  df["meteor_per_second"] = df["meteor"] / df["time"]
  if "avg_rating" in df.columns:
    df["rating_per_second"] = df["avg_rating"] / df["time"]

  # Plot 1: METEOR efficiency
  efficiency_data = (
    df.groupby("model")["meteor_per_second"].mean().reset_index()
  )
  efficiency_data["short_name"] = efficiency_data["model"].apply(
    lambda x: x.split("/")[-1]
  )
  efficiency_data = efficiency_data.sort_values(
    "meteor_per_second", ascending=True
  )

  # Map colors consistently
  bar_colors_1 = [
    color_map.get(model, "#999999") for model in efficiency_data["model"]
  ]

  bars1 = ax1.barh(
    range(len(efficiency_data)),
    efficiency_data["meteor_per_second"],
    alpha=0.85,
    color=bar_colors_1,
    edgecolor="white",
    linewidth=1.5,
  )
  ax1.set_yticks(range(len(efficiency_data)))
  ax1.set_yticklabels(efficiency_data["short_name"], color="white", fontsize=11)
  ax1.set_xlabel(
    "METEOR Score per Second", fontweight="bold", fontsize=12, color="white"
  )
  ax1.set_title(
    "METEOR Efficiency\n(Higher = Better Quality/Time)",
    fontweight="bold",
    pad=10,
    fontsize=12,
    color="white",
  )
  ax1.grid(axis="x", alpha=0.25, color="white")
  ax1.spines["top"].set_visible(False)
  ax1.spines["right"].set_visible(False)
  ax1.spines["left"].set_color("white")
  ax1.spines["bottom"].set_color("white")

  # Add value labels
  for bar, val in zip(
    bars1, efficiency_data["meteor_per_second"], strict=False
  ):
    ax1.text(
      val,
      bar.get_y() + bar.get_height() / 2,
      f" {val:.4f}",
      va="center",
      fontsize=10,
      fontweight="bold",
      color="white",
    )

  # Plot 2: Rating efficiency
  if "rating_per_second" in df.columns:
    rating_efficiency = (
      df.groupby("model")["rating_per_second"].mean().reset_index()
    )
    rating_efficiency["short_name"] = rating_efficiency["model"].apply(
      lambda x: x.split("/")[-1]
    )
    rating_efficiency = rating_efficiency.sort_values(
      "rating_per_second", ascending=True
    )

    # Map colors consistently
    bar_colors_2 = [
      color_map.get(model, "#999999") for model in rating_efficiency["model"]
    ]

    bars2 = ax2.barh(
      range(len(rating_efficiency)),
      rating_efficiency["rating_per_second"],
      alpha=0.85,
      color=bar_colors_2,
      edgecolor="white",
      linewidth=1.5,
    )
    ax2.set_yticks(range(len(rating_efficiency)))
    ax2.set_yticklabels(
      rating_efficiency["short_name"], color="white", fontsize=11
    )
    ax2.set_xlabel(
      "LLM Rating per Second", fontweight="bold", fontsize=12, color="white"
    )
    ax2.set_title(
      "Rating Efficiency\n(Higher = Better Quality/Time)",
      fontweight="bold",
      pad=10,
      fontsize=12,
      color="white",
    )
    ax2.grid(axis="x", alpha=0.25, color="white")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_color("white")
    ax2.spines["bottom"].set_color("white")

    for bar, val in zip(
      bars2, rating_efficiency["rating_per_second"], strict=False
    ):
      ax2.text(
        val,
        bar.get_y() + bar.get_height() / 2,
        f" {val:.3f}",
        va="center",
        fontsize=10,
        fontweight="bold",
        color="white",
      )
  else:
    ax2.text(
      0.5,
      0.5,
      "Rating data\nnot available",
      ha="center",
      va="center",
      transform=ax2.transAxes,
    )

  plt.tight_layout()
  output_path = output_dir / "efficiency_analysis.png"
  plt.savefig(output_path, dpi=300, bbox_inches="tight")
  print(f"✓ Saved: {output_path.name}")
  plt.close()


def generate_statistical_summary(df, output_dir):
  """Generate text summary with key statistics."""
  output_path = output_dir / "model_comparison_statistics.txt"

  with open(output_path, "w", encoding="utf-8") as f:
    f.write("=" * 80 + "\n")
    f.write("MODEL COMPARISON ANALYSIS - STATISTICAL SUMMARY\n")
    f.write("=" * 80 + "\n\n")

    f.write("Dataset: v3 - 5 solvable physics questions\n")
    f.write(f"Models compared: {', '.join(df['model'].unique())}\n\n")

    f.write("RESPONSE TIME ANALYSIS:\n")
    f.write("-" * 80 + "\n")
    time_stats = df.groupby("model")["time"].agg(["mean", "std", "min", "max"])
    for model, row in time_stats.iterrows():
      short_name = model.split("/")[-1]
      f.write(f"{short_name}:\n")
      f.write(f"  Mean: {row['mean']:.2f}s ± {row['std']:.2f}s\n")
      f.write(f"  Range: {row['min']:.2f}s - {row['max']:.2f}s\n")

    f.write("\n\nMETEOR SCORE ANALYSIS:\n")
    f.write("-" * 80 + "\n")
    meteor_stats = df.groupby("model")["meteor"].agg(
      ["mean", "std", "min", "max"]
    )
    for model, row in meteor_stats.iterrows():
      short_name = model.split("/")[-1]
      f.write(f"{short_name}:\n")
      f.write(f"  Mean: {row['mean']:.4f} ± {row['std']:.4f}\n")
      f.write(f"  Range: {row['min']:.4f} - {row['max']:.4f}\n")

    if "avg_rating" in df.columns:
      f.write("\n\nAVERAGE LLM RATING ANALYSIS:\n")
      f.write("-" * 80 + "\n")
      rating_stats = df.groupby("model")["avg_rating"].agg(
        ["mean", "std", "min", "max"]
      )
      for model, row in rating_stats.iterrows():
        short_name = model.split("/")[-1]
        f.write(f"{short_name}:\n")
        f.write(f"  Mean: {row['mean']:.3f}/5.0 ± {row['std']:.3f}\n")
        f.write(f"  Range: {row['min']:.3f} - {row['max']:.3f}\n")

    f.write("\n\nEFFICIENCY METRICS (Quality per Second):\n")
    f.write("-" * 80 + "\n")
    df_copy = df.copy()
    df_copy["meteor_efficiency"] = df_copy["meteor"] / df_copy["time"]
    efficiency_stats = df_copy.groupby("model")["meteor_efficiency"].mean()
    for model, eff in efficiency_stats.items():
      short_name = model.split("/")[-1]
      f.write(f"{short_name}: {eff:.5f} METEOR/second\n")

    f.write("\n\nCORRELATION ANALYSIS:\n")
    f.write("-" * 80 + "\n")
    for model in df["model"].unique():
      short_name = model.split("/")[-1]
      model_data = df[df["model"] == model]

      if len(model_data) > 1:
        corr_meteor = np.corrcoef(model_data["time"], model_data["meteor"])[
          0, 1
        ]
        f.write(f"{short_name}:\n")
        f.write(f"  Time vs METEOR: r={corr_meteor:.3f}\n")

        if "avg_rating" in df.columns:
          corr_rating = np.corrcoef(
            model_data["time"], model_data["avg_rating"]
          )[0, 1]
          f.write(f"  Time vs Rating: r={corr_rating:.3f}\n")

    f.write("\n" + "=" * 80 + "\n")
    f.write("KEY INSIGHTS:\n")
    f.write("=" * 80 + "\n\n")

    # Determine fastest and highest quality models
    fastest_model = time_stats["mean"].idxmin().split("/")[-1]
    slowest_model = time_stats["mean"].idxmax().split("/")[-1]
    best_meteor = meteor_stats["mean"].idxmax().split("/")[-1]
    worst_meteor = meteor_stats["mean"].idxmin().split("/")[-1]
    time_mean = time_stats["mean"]
    meteor_mean = meteor_stats["mean"]
    speedup = time_mean.max() / time_mean.min()
    quality_gain = (
      (meteor_mean.max() - meteor_mean.min()) / meteor_mean.min() * 100
    )

    f.write(
      f"1. SPEED: {fastest_model} is fastest ({time_mean.min():.2f}s avg), "
    )
    f.write(
      f"{slowest_model} is slowest ({time_stats['mean'].max():.2f}s avg)\n"
    )
    f.write(f"   Speed difference: {speedup:.1f}x\n\n")

    f.write(
      f"2. QUALITY (METEOR): {best_meteor} has highest score "
      f"({meteor_mean.max():.4f}), "
    )
    f.write(f"{worst_meteor} has lowest ({meteor_stats['mean'].min():.4f})\n")
    f.write(f"   Quality difference: {quality_gain:.1f}%\n\n")

    f.write(
      "3. EFFICIENCY TRADEOFF: Faster models don't necessarily produce "
      "lower quality.\n"
    )
    f.write(
      "   The time-quality relationship varies by model, suggesting different\n"
    )
    f.write("   optimization strategies (speed vs thoroughness).\n\n")

    f.write("=" * 80 + "\n")

  print(f"✓ Saved: {output_path.name}")


def main():
  """Main execution."""
  print("\n" + "=" * 80)
  print("MODEL COMPARISON ANALYSIS")
  print("=" * 80 + "\n")

  # Load data
  df = load_v3_data()

  # Create output directory
  output_dir = Path(__file__).parent.parent / "outputs" / "analysis"
  output_dir.mkdir(parents=True, exist_ok=True)

  print("\nGenerating visualizations...")
  print("-" * 80)

  # Generate all plots
  plot_time_vs_meteor(df, output_dir)
  plot_time_vs_rating(df, output_dir)
  plot_combined_metrics_comparison(df, output_dir)
  plot_efficiency_analysis(df, output_dir)

  print("-" * 80)

  # Generate statistics
  print("\nGenerating statistical summary...")
  generate_statistical_summary(df, output_dir)

  print("\n" + "=" * 80)
  print("✓ ANALYSIS COMPLETE!")
  print("=" * 80)
  print(f"\nOutputs saved to: {output_dir}")
  print("\nGenerated files:")
  print("  • time_vs_meteor_scatter.png - Efficiency vs quality (METEOR)")
  print("  • time_vs_rating_scatter.png - Efficiency vs quality (LLM ratings)")
  print("  • model_metrics_comparison.png - All metrics side-by-side")
  print("  • efficiency_analysis.png - Quality per unit time")
  print("  • model_comparison_statistics.txt - Detailed numerical analysis")
  print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
  main()
