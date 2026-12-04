# Performance Over Time Analysis - Summary for Presentation

## Overview

This analysis compares **three state-of-the-art LLMs** (Claude Sonnet 4.5,
GPT-5, Gemini Pro 2.5) on quantum physics benchmarking tasks using v3 data with
complete timing and quality metrics.

## Key Visualizations Generated

### 1. **Time vs METEOR Scatter Plot** (`time_vs_meteor_scatter.png`)

- Shows efficiency-quality tradeoff
- Best-fit regression lines for each model with R² values
- **Key Finding**: Claude is fastest (19.7s avg) but Gemini has highest METEOR
  score (0.336)

### 2. **Time vs LLM Rating Scatter Plot** (`time_vs_rating_scatter.png`)

- Compares response time to averaged human-like ratings (1-5 scale)
- All models achieve high ratings (4.87-4.93/5.0)
- **Key Finding**: Claude and GPT-5 both average 4.93/5.0, showing speed doesn't
  compromise quality

### 3. **Comprehensive Metrics Comparison** (`model_metrics_comparison.png`)

- 6-panel bar chart comparing all metrics with error bars
- Metrics: Response Time, METEOR, ROUGE-L, Token F1, Symbol F1, Avg Rating
- **Key Finding**: Each model has distinct strengths

### 4. **Efficiency Analysis** (`efficiency_analysis.png`)

- Quality per unit time (METEOR/second, Rating/second)
- **Key Finding**: Claude is 2.8x more efficient than GPT-5 (0.0189 vs 0.0067
  METEOR/sec)

## Quantitative Results

### Speed Rankings (Response Time)

1. **Claude Sonnet 4.5**: 19.66s ± 8.71s → **FASTEST** 🏆
2. Gemini Pro 2.5: 37.58s ± 13.43s
3. GPT-5: 50.60s ± 26.43s → slowest

**Speed Difference**: Claude is 2.6x faster than GPT-5

### Quality Rankings (METEOR Score)

1. **Gemini Pro 2.5**: 0.3360 ± 0.0396 → **HIGHEST QUALITY** 🏆
2. Claude Sonnet 4.5: 0.3215 ± 0.0652
3. GPT-5: 0.2731 ± 0.0527 → lowest

**Quality Difference**: Gemini scores 23.0% higher than GPT-5

### LLM Rating Rankings (1-5 scale)

1. **Claude Sonnet 4.5**: 4.933/5.0 ± 0.149 → **TIE** 🏆
1. **GPT-5**: 4.933/5.0 ± 0.149 → **TIE** 🏆
1. Gemini Pro 2.5: 4.867/5.0 ± 0.298

All models perform exceptionally well with ratings ≥4.8/5.0

### Efficiency Rankings (Quality per Second)

1. **Claude Sonnet 4.5**: 0.01895 METEOR/sec → **MOST EFFICIENT** 🏆
2. Gemini Pro 2.5: 0.01015 METEOR/sec
3. GPT-5: 0.00675 METEOR/sec → least efficient

**Efficiency Difference**: Claude is 2.8x more efficient than GPT-5

## Statistical Insights

### Correlation Analysis (Time vs Quality)

- **Claude**: r = -0.120 (time vs METEOR) | r = -0.812 (time vs rating)
  - _Weak negative correlation with METEOR, strong negative with ratings_
  - Longer responses don't improve METEOR but hurt ratings
- **GPT-5**: r = 0.269 (time vs METEOR) | r = -0.798 (time vs rating)
  - _Slight positive correlation with METEOR, strong negative with ratings_
  - More time slightly improves METEOR but ratings decrease
- **Gemini**: r = -0.577 (time vs METEOR) | r = -0.785 (time vs rating)
  - _Moderate negative correlation with both metrics_
  - Faster responses tend to be higher quality

**Interpretation**: All models show strong negative correlation between time and
LLM ratings (r ≈ -0.8), suggesting that overly lengthy responses are penalized
by evaluators despite potentially higher semantic similarity scores.

## Key Findings for Presentation

### 1. The Speed-Quality Tradeoff Exists

- Fastest model (Claude) is not the highest quality (Gemini)
- But the difference is small: only 4.5% METEOR gap between Claude and Gemini

### 2. Speed Doesn't Compromise Ratings

- Claude achieves the highest LLM rating (4.93/5.0) despite being fastest
- This suggests Claude is optimized for conciseness without sacrificing
  correctness

### 3. Each Model Has a Distinct Profile

- **Claude**: Speed champion, excellent ratings, good METEOR
- **Gemini**: Quality champion, moderate speed, solid ratings
- **GPT-5**: Thorough but slow, high ratings, lower semantic similarity

### 4. Efficiency Matters

- When time is a constraint, Claude delivers 2.8x more quality per second than
  GPT-5
- For critical accuracy tasks, Gemini's 23% METEOR advantage may justify 91%
  slower speed

### 5. Time-Quality Relationship Varies by Model

- Different optimization strategies evident from correlation patterns
- No universal "more time = better quality" relationship
- Suggests models have different internal architectures and generation
  strategies

## Methodology Note

This analysis uses v3 benchmark data with:

- **5 solvable physics questions** from Kaggle dataset
- **3 LLM models** as both solvers and evaluators
- **4 algorithmic metrics**: Token F1, METEOR, ROUGE-L, Symbol F1
- **Cross-evaluation**: Each model evaluates all others (1-5 scale)
- **Timing data**: Precise response time measurements

## For PowerPoint Slides

### Slide: "Model Performance Comparison"

- Include `time_vs_meteor_scatter.png` or `time_vs_rating_scatter.png`
- Bullet: "Claude is 2.6x faster than GPT-5 with minimal quality difference"
- Bullet: "Gemini achieves 23% higher METEOR score at 1.9x slower speed"

### Slide: "Comprehensive Metrics"

- Include `model_metrics_comparison.png`
- Bullet: "All models achieve ≥4.8/5.0 ratings across evaluators"
- Bullet: "Each model shows distinct strengths across different metrics"

### Slide: "Efficiency Analysis"

- Include `efficiency_analysis.png`
- Bullet: "Claude delivers 0.019 METEOR/second - nearly 3x more efficient than
  GPT-5"
- Bullet: "Efficiency matters for real-time applications and cost optimization"

### Talking Points

1. **Quantitative Results**: "We evaluated three leading models on 5 complex
   physics questions with precise timing"
2. **Clear Trends**: "Claude is fastest, Gemini is most accurate, GPT-5 is most
   thorough"
3. **Statistical Rigor**: "Strong negative correlations (r ≈ -0.8) between time
   and ratings suggest conciseness is valued"
4. **Practical Implications**: "For deployment, choose Claude for speed, Gemini
   for accuracy, depending on use case"

## Files Location

All outputs are in: `outputs/analysis/`

- PNG files for slides
- `model_comparison_statistics.txt` for detailed numbers
