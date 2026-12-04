"""Unsolvable Question Criteria Analysis

Parses markdown files to extract evaluation criteria for each model's hypothesis
and creates multi-panel bar chart visualizations.
"""

from pathlib import Path
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# Consistent color mapping across all visualizations
MODEL_COLORS = {
  "Claude": "#FF6B6B",  # Red/coral
  "GPT-5": "#89b9ff",  # Light blue
  "Gemini": "#b481fe",  # Purple
}

# Set style
plt.style.use("dark_background")
sns.set_palette("husl")


def extract_rankings_from_md(file_path: Path) -> list[dict]:
  """Extract all judge rankings from a markdown file with judge names."""
  with open(file_path, encoding="utf-8") as f:
    content = f.read()

  rankings = []

  # Find all "#### Judge:" sections
  judge_pattern = r'#### Judge: ([\w\-/\.]+)\s*\n\s*(\{[^}]*"rankings"[^}]*\})'

  for match in re.finditer(judge_pattern, content, re.DOTALL):
    try:
      judge_name = match.group(1).strip()
      json_str = match.group(2).strip()

      # Parse JSON (handle escaped content)
      # First, try simple JSON parse
      try:
        data = eval(json_str)  # Safe here as we control the source
      except Exception:
        # Try more robust extraction
        ranks_match = re.search(r'"rankings":\s*\[([^\]]+)\]', json_str)
        expl_match = re.search(
          r'"explanation":\s*"(.*)"(?:\s*\})', json_str, re.DOTALL
        )

        if ranks_match:
          ranks = [int(x.strip()) for x in ranks_match.group(1).split(",")]
          explanation = expl_match.group(1) if expl_match else ""
          data = {"rankings": ranks, "explanation": explanation}
        else:
          continue

      ranks = data.get("rankings", [])
      explanation = data.get("explanation", "")

      # Skip failed rankings (all zeros)
      if all(r == 0 for r in ranks):
        continue

      # Clean up judge name
      if "gemini" in judge_name.lower():
        judge_model = "Gemini"
      elif "gpt" in judge_name.lower():
        judge_model = "GPT-5"
      elif "claude" in judge_name.lower():
        judge_model = "Claude"
      else:
        judge_model = judge_name

      rankings.append(
        {"judge": judge_model, "rankings": ranks, "explanation": explanation}
      )

    except Exception as e:
      print(f"Error parsing ranking from {file_path.name}: {e}")
      continue

  return rankings


def extract_criteria_scores(
  explanation: str, model_idx: int
) -> dict[str, float]:
  """Extract criteria scores from judge explanation text.

  Looks for patterns like:
  - Novelty: High/Moderate/Low
  - Physical Grounding: Strong/Good/Weak
  - Coherence: High/Good/Moderate
  - Understandability: High/Good/Low

  Returns normalized scores (0-1 scale).
  """
  criteria_scores = {}

  # Map text ratings to numeric scores
  rating_map = {
    "high": 1.0,
    "exceptional": 1.0,
    "strong": 1.0,
    "excellent": 1.0,
    "good": 0.75,
    "moderate": 0.5,
    "solid": 0.6,
    "weak": 0.25,
    "low": 0.25,
    "mixed": 0.4,
    "problematic": 0.1,
  }

  # Define criteria patterns
  criteria_patterns = {
    "Novelty": r"[Nn]ovelty:\s*(\w+)",
    "Physical Grounding": r"[Pp]hysical [Gg]rounding:\s*(\w+(?:\s+\w+)?)",
    "Coherence": r"[Cc]oherence:\s*(\w+)",
    "Understandability": r"[Uu]nderstandability:\s*(\w+)",
  }

  # Look for Response {model_idx} section
  response_pattern = (
    rf"Response {model_idx + 1}[^\n]*\n(.*?)"
    r"(?=Response \d|###|Final [Rr]anking|\Z)"
  )
  response_match = re.search(
    response_pattern, explanation, re.DOTALL | re.IGNORECASE
  )

  if response_match:
    response_text = response_match.group(1)

    for criterion, pattern in criteria_patterns.items():
      match = re.search(pattern, response_text, re.IGNORECASE)
      if match:
        rating = match.group(1).lower().strip()
        # Handle compound ratings like "weak/problematic"
        rating_parts = [r.strip() for r in rating.split("/")]
        score = np.mean([rating_map.get(r, 0.5) for r in rating_parts])
        criteria_scores[criterion] = score

  return criteria_scores


def load_unsolvable_data() -> pd.DataFrame:
  """Load and parse all unsolvable markdown files."""
  output_dir = Path("outputs/v3")
  unsolvable_files = sorted(output_dir.glob("unsolvable_*.md"))

  # Response models are in fixed order based on file structure
  # Response 1 = Claude, Response 2 = Gemini, Response 3 = GPT-5
  RESPONSE_MODELS = ["Claude", "Gemini", "GPT-5"]

  all_data = []

  for file_path in unsolvable_files:
    if file_path.name.startswith("unsolvable_") and file_path.suffix == ".md":
      question_id = file_path.stem.split("_")[1]

      print(f"\nProcessing {file_path.name}...")
      rankings_data = extract_rankings_from_md(file_path)

      print(f"  Found {len(rankings_data)} judge evaluations")

      for ranking_info in rankings_data:
        judge_model = ranking_info["judge"]
        ranks = ranking_info["rankings"]
        explanation = ranking_info["explanation"]

        print(f"  Judge: {judge_model}, Ranks: {ranks}")

        # For each response/model
        for response_idx in range(min(3, len(ranks))):
          response_model = RESPONSE_MODELS[response_idx]
          rank = ranks[response_idx]

          if rank > 0:  # Skip failed rankings
            # Extract criteria scores
            criteria = extract_criteria_scores(explanation, response_idx)

            row = {
              "question_id": question_id,
              "judge": judge_model,
              "model": response_model,
              "rank": rank,
              **criteria,
            }
            all_data.append(row)

  df = pd.DataFrame(all_data)
  print(f"\n{'=' * 70}")
  print(f"Loaded {len(df)} evaluations")
  print(f"Questions: {sorted(df['question_id'].unique())}")
  print(f"Judges: {sorted(df['judge'].unique())}")
  print(f"Models evaluated: {sorted(df['model'].unique())}")
  print(f"{'=' * 70}\n")

  return df


def plot_criteria_comparison(df: pd.DataFrame, output_dir: Path):
  """Create multi-panel bar chart where each panel = one criterion,
  with one bar per model.
  """
  # Get available criteria (excluding metadata columns)
  criteria_cols = [
    col
    for col in df.columns
    if col not in ["question_id", "judge", "model", "rank"]
  ]

  if not criteria_cols:
    print("No criteria found in data!")
    return

  # Calculate average scores per model per criterion
  model_scores = df.groupby("model")[criteria_cols].mean()

  # Create figure with subplots for each criterion
  n_criteria = len(criteria_cols)
  fig, axes = plt.subplots(
    1, n_criteria, figsize=(5 * n_criteria, 6), facecolor="none"
  )

  if n_criteria == 1:
    axes = [axes]

  for idx, criterion in enumerate(criteria_cols):
    ax = axes[idx]

    # Plot bars for each model
    models = model_scores.index.tolist()
    scores = model_scores[criterion].values
    colors = [MODEL_COLORS.get(model, "#CCCCCC") for model in models]

    bars = ax.bar(
      models, scores, color=colors, alpha=0.8, edgecolor="white", linewidth=1.5
    )

    # Styling
    ax.set_title(
      criterion, fontsize=14, fontweight="bold", color="white", pad=10
    )
    ax.set_ylabel("Score", fontsize=11, color="white")
    ax.set_ylim(0, 1.0)
    ax.tick_params(colors="white")
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    ax.set_facecolor("none")

    # Add value labels on bars
    for bar in bars:
      height = bar.get_height()
      ax.text(
        bar.get_x() + bar.get_width() / 2.0,
        height,
        f"{height:.2f}",
        ha="center",
        va="bottom",
        fontsize=10,
        color="white",
      )

  plt.suptitle(
    "Unsolvable Questions: Model Performance by Criteria",
    fontsize=16,
    fontweight="bold",
    color="white",
    y=0.98,
  )

  plt.tight_layout()

  # Save with transparent background
  output_path = output_dir / "unsolvable_criteria_comparison.png"
  plt.savefig(
    output_path,
    dpi=300,
    bbox_inches="tight",
    facecolor="none",
    edgecolor="none",
    transparent=True,
  )
  print(f"Saved: {output_path}")
  plt.close()


def plot_ranking_distribution(df: pd.DataFrame, output_dir: Path):
  """Create stacked bar chart showing rank distribution per model."""
  # Count ranks for each model
  rank_counts = df.groupby(["model", "rank"]).size().unstack(fill_value=0)

  # Calculate percentages
  rank_pct = rank_counts.div(rank_counts.sum(axis=1), axis=0) * 100

  fig, ax = plt.subplots(figsize=(10, 6), facecolor="none")

  # Colors for ranks (gold, silver, bronze)
  rank_colors = {1: "#FFD700", 2: "#C0C0C0", 3: "#CD7F32"}

  # Create stacked bars
  bottom = np.zeros(len(rank_pct))
  for rank in sorted(rank_pct.columns):
    values = rank_pct[rank].values
    bars = ax.bar(
      rank_pct.index,
      values,
      bottom=bottom,
      label=f"Rank {rank}",
      color=rank_colors.get(rank, "#CCCCCC"),
      alpha=0.8,
      edgecolor="white",
      linewidth=1.5,
    )

    # Add percentage labels
    for i, (bar, val) in enumerate(zip(bars, values, strict=False)):
      if val > 5:  # Only show label if segment is large enough
        ax.text(
          bar.get_x() + bar.get_width() / 2,
          bottom[i] + val / 2,
          f"{val:.1f}%",
          ha="center",
          va="center",
          fontsize=10,
          color="black",
          fontweight="bold",
        )

    bottom += values

  ax.set_ylabel("Percentage of Rankings", fontsize=12, color="white")
  ax.set_title(
    "Ranking Distribution by Model\n(1=Best, 3=Worst)",
    fontsize=14,
    fontweight="bold",
    color="white",
    pad=15,
  )
  ax.legend(
    frameon=True,
    facecolor="#333333",
    edgecolor="white",
    labelcolor="white",
    fontsize=11,
  )
  ax.tick_params(colors="white")
  ax.set_facecolor("none")
  ax.grid(axis="y", alpha=0.3, linestyle="--")

  plt.tight_layout()

  output_path = output_dir / "unsolvable_ranking_distribution.png"
  plt.savefig(
    output_path,
    dpi=300,
    bbox_inches="tight",
    facecolor="none",
    edgecolor="none",
    transparent=True,
  )
  print(f"Saved: {output_path}")
  plt.close()


def plot_judge_consistency(df: pd.DataFrame, output_dir: Path):
  """Create heatmap showing how consistently judges ranked each model."""
  # Create pivot: models × judges, showing average rank
  judge_rankings = df.pivot_table(
    values="rank", index="model", columns="judge", aggfunc="mean"
  )

  fig, ax = plt.subplots(figsize=(10, 6), facecolor="none")

  # Create heatmap (lower rank = better, so use reversed colormap)
  sns.heatmap(
    judge_rankings,
    annot=True,
    fmt=".2f",
    cmap="RdYlGn_r",
    center=2.0,
    vmin=1,
    vmax=3,
    cbar_kws={"label": "Average Rank (1=Best, 3=Worst)"},
    linewidths=1,
    linecolor="white",
    ax=ax,
  )

  ax.set_title(
    "Judge Consistency: Average Rankings per Model",
    fontsize=14,
    fontweight="bold",
    color="white",
    pad=15,
  )
  ax.set_xlabel("Judge", fontsize=12, color="white")
  ax.set_ylabel("Response Model", fontsize=12, color="white")
  ax.tick_params(colors="white")

  # Style colorbar
  cbar = ax.collections[0].colorbar
  cbar.ax.tick_params(colors="white")
  cbar.set_label("Average Rank (1=Best, 3=Worst)", color="white", fontsize=11)

  plt.tight_layout()

  output_path = output_dir / "unsolvable_judge_consistency.png"
  plt.savefig(
    output_path,
    dpi=300,
    bbox_inches="tight",
    facecolor="none",
    edgecolor="none",
    transparent=True,
  )
  print(f"Saved: {output_path}")
  plt.close()


def generate_summary_statistics(df: pd.DataFrame, output_dir: Path):
  """Generate text summary of key statistics."""
  output_path = output_dir / "unsolvable_criteria_statistics.txt"

  with open(output_path, "w") as f:
    f.write("=" * 70 + "\n")
    f.write("UNSOLVABLE QUESTIONS CRITERIA ANALYSIS\n")
    f.write("=" * 70 + "\n\n")

    # Overall ranking statistics
    f.write("RANKING STATISTICS\n")
    f.write("-" * 70 + "\n")
    rank_summary = df.groupby("model")["rank"].agg(["mean", "std", "count"])
    f.write(rank_summary.to_string())
    f.write("\n\n")

    # Criteria scores
    criteria_cols = [
      col
      for col in df.columns
      if col not in ["question_id", "judge", "model", "rank"]
    ]

    if criteria_cols:
      f.write("CRITERIA SCORES (Mean ± Std)\n")
      f.write("-" * 70 + "\n")
      for criterion in criteria_cols:
        f.write(f"\n{criterion}:\n")
        crit_summary = df.groupby("model")[criterion].agg(["mean", "std"])
        f.write(crit_summary.to_string())
        f.write("\n")

    # Best performing model per criterion
    f.write("\n\nBEST PERFORMING MODELS BY CRITERION\n")
    f.write("-" * 70 + "\n")
    for criterion in criteria_cols:
      best_model = df.groupby("model")[criterion].mean().idxmax()
      best_score = df.groupby("model")[criterion].mean().max()
      f.write(f"{criterion}: {best_model} ({best_score:.3f})\n")

    # Judge agreement
    f.write("\n\nJUDGE AGREEMENT\n")
    f.write("-" * 70 + "\n")
    judge_corr = df.pivot_table(
      values="rank", index=["question_id", "model"], columns="judge"
    ).corr()
    f.write(judge_corr.to_string())
    f.write("\n")

  print(f"Saved: {output_path}")


def main():
  """Main execution function."""
  # Create output directory
  output_dir = Path("outputs/analysis")
  output_dir.mkdir(parents=True, exist_ok=True)

  print("Loading unsolvable question data...")
  df = load_unsolvable_data()

  if df.empty:
    print("No data loaded. Exiting.")
    return

  print("\nGenerating visualizations...")

  # 1. Multi-panel criteria comparison
  plot_criteria_comparison(df, output_dir)

  # 2. Ranking distribution
  plot_ranking_distribution(df, output_dir)

  # 3. Judge consistency heatmap
  plot_judge_consistency(df, output_dir)

  # 4. Summary statistics
  generate_summary_statistics(df, output_dir)

  print("\n✓ Unsolvable criteria analysis complete!")
  print(f"Outputs saved to: {output_dir}")


if __name__ == "__main__":
  main()
