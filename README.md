# LLM Quantum Physics Benchmark

A comprehensive benchmarking framework for evaluating Large Language Models on
quantum physics problems. This project tests both **solvable** and
**unsolvable** physics questions to assess model reasoning, creativity, and
problem-solving capabilities.

## What It Does

This benchmark evaluates state-of-the-art LLMs (GPT-5, Gemini Pro 2.5, Claude
Sonnet 4.5) on two distinct challenges:

- **Solvable Questions**: Standard physics problems with known solutions from a
  Kaggle dataset
- **Unsolvable Questions**: Open research questions requiring novel hypotheses

### Key Capabilities

- **Cross-Evaluation**: Every model evaluates every other model's responses for
  unbiased assessment
- **Multi-Metric Analysis**: Combines 4 deterministic metrics (Token F1, METEOR,
  ROUGE-L, Symbol F1) with LLM-based scoring (1-5 scale)
- **Parallel Processing**: Concurrent execution of questions and evaluations for
  faster results
- **Dual Output Formats**: Individual markdown reports for detailed analysis +
  aggregated CSV files for data analysis
- **Smart Question Management**: Automatically tracks completed questions and
  prevents reprocessing
- **Hypothesis Ranking**: Multiple judge models independently rank creative
  solutions to unsolvable problems

## Project Structure

```text
llm_benchmarking/
├── src/
│   ├── loader/          # Kaggle and JSON dataset loading
│   ├── llm/             # API clients and model definitions
│   ├── evaluation/      # Metrics (F1, METEOR, etc.) and LLM judges
│   ├── analysis/        # Question processing pipelines
│   ├── orchestration/   # Parallel execution management
│   ├── reporting/       # Markdown and CSV output generation
│   ├── config.py        # Configuration and CLI flags
│   └── prompts.py       # System prompts for different roles
├── data/
│   └── unsolvable.json  # Curated unsolvable questions
├── outputs/
│   └── v3/
│       ├── csv/         # Aggregated metrics
│       └── *.md         # Individual question reports
└── main.py              # Entry point
```

## Customization

**Add new models:**

Edit `src/llm/models.py` and `src/llm/factory.py`

**Add new metrics:**

Implement in `src/evaluation/deterministic.py` for algorithmic metrics, or
extend `LlmEvaluator` for LLM-based scoring

**Customize prompts:**

Edit `src/prompts.py` to change model behavior for solving, theorizing,
evaluating, or ranking

## Quick Start

### Prerequisites

- Python 3.10+
- OpenRouter API key (provides access to GPT-5, Gemini, Claude, etc.)
- Kaggle API credentials

### Installation

1. **Clone and setup:**

   ```bash
   git clone https://github.com/arvinduh/llm_quantum_physics.git
   cd llm_quantum_physics/llm_benchmarking
   python -m venv .venv
   ```

2. **Activate virtual environment:**

   Windows: `.\.venv\Scripts\Activate.ps1`

   Mac/Linux: `source .venv/bin/activate`

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API keys:**

   Create `.env` file:

   ```env
   OPENROUTER_API_KEY=your_key_here
   KAGGLE_USERNAME=your_username
   KAGGLE_KEY=your_kaggle_key
   ```

   Get your keys from [openrouter.ai](https://openrouter.ai/) and
   [kaggle.com/settings/account](https://www.kaggle.com/settings/account)

## Usage

**Run the benchmark:**

```bash
# 5 solvable questions
python main.py --solvable_iterations=5

# 3 unsolvable questions
python main.py --solvable_iterations=0 --unsolvable_iterations=3

# Both types
python main.py --solvable_iterations=10 --unsolvable_iterations=3
```

**Customize models** (edit `src/llm/factory.py`):

```python
DEFAULT_MODELS = [
  Model.GEMINI_PRO_2_5,
  Model.GPT_5,
  Model.CLAUDE_SONNET_4_5,
]
```

Available models: `GPT_5`, `GEMINI_PRO_2_5`, `CLAUDE_SONNET_4_5`, `GROK_4`,
`DEEP_SEEK_3`

## Output

All results go to `outputs/v3/` (configurable in `src/config.py`):

**Markdown Reports** - One file per question with complete analysis:

- `solvable_{id}.md`: Question, all model responses, metrics table, evaluator
  reasoning, timing
- `unsolvable_{id}.md`: Question, all hypotheses, judge rankings with
  explanations, timing

**CSV Files** (in `csv/` subdirectory) - Aggregated metrics for analysis:

- `solvable.csv`: Metrics for each model's response (Token F1, METEOR, ROUGE-L,
  Symbol F1, ratings)
- `unsolvable.csv`: Rankings for each hypothesis
- `evaluations.csv`: All evaluation metadata (times, scores)

CSV files contain only IDs and numbers. Full text is in the markdown reports.

## How It Works

**For Solvable Questions:**

Models solve standard physics problems, then all models evaluate all solutions.
You get both algorithmic metrics (Token F1, METEOR, ROUGE-L, Symbol F1) and
human-like judgments (1-5 scores with reasoning) from every evaluator.

**For Unsolvable Questions:**

Models propose creative hypotheses for open physics problems, then judge models
rank all hypotheses. This tests creativity and physical reasoning for problems
without known solutions.

**Cool Technical Features:**

- **Batch Evaluation**: One API call evaluates all model responses
  simultaneously using structured JSON schemas
- **Parallel Everything**: Questions, responses, and evaluations all run
  concurrently
- **Smart Retry Logic**: Exponential backoff handles API errors gracefully
- **Progress Tracking**: Automatically detects completed questions and skips
  them on reruns

## Architecture

The codebase follows clean separation of concerns with modular design:

### Core Modules

**Data Loading (`src/loader/`):**

- Abstract `BaseLoader` class with standardized interface
- `KaggleLoader`: Integrates with Kaggle API, downloads and caches datasets,
  tracks random selection history
- `JsonLoader`: Parses JSON files, provides sequential iteration with completion
  tracking

**LLM Infrastructure (`src/llm/`):**

- `Model` enum: Centralized model definitions with OpenRouter identifiers
- `LlmClient`:
  - Exponential backoff retry logic with configurable attempts
  - Detailed error parsing and logging
  - Structured output support (JSON Schema enforcement)
  - Per-call timing measurement
- Factory functions: Role-specific client initialization (solver, theorist,
  evaluator, ranker)

**Evaluation Systems (`src/evaluation/`):**

- `deterministic.py`: Pure algorithmic metrics (Token F1, METEOR, ROUGE-L,
  Symbol F1)
- `LlmEvaluator`:
  - Batch evaluation mode: Single API call evaluates all model responses
  - Hypothesis ranking with structured JSON schema
  - Error handling and malformed response recovery

**Analysis Workflows (`src/analysis/`):**

- `solvable.py`: Complete pipeline for standard physics problems
- `unsolvable.py`: Complete pipeline for open research questions
- Data models: Strongly-typed dataclasses for reports, responses, evaluations,
  rankings

**Orchestration (`src/orchestration/`):**

- `BenchmarkRunner`: Manages parallel execution of multiple iterations
- ThreadPoolExecutor integration with progress tracking
- Graceful error handling and keyboard interrupt support

**Reporting (`src/reporting/`):**

- `markdown_writer.py`: Incremental report generation (thread-safe)
- `csv_writer.py`: Aggregated CSV exports in `/csv` subdirectory (metrics only)

### Design Patterns

- **Dependency Injection**: Clients and datasets injected into analysis
  functions
- **Factory Pattern**: Centralized model initialization with role-specific
  prompts
- **Strategy Pattern**: Abstract loaders with concrete implementations
- **Data Classes**: Immutable, type-safe data models throughout
- **Separation of Concerns**: Clear boundaries between loading, generation,
  evaluation, and reporting

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License

## Acknowledgments

- Physics dataset from
  [Kaggle - mohammadbinaftab/physicsqa](https://www.kaggle.com/datasets/mohammadbinaftab/physicsqa)
- LLM APIs provided by [OpenRouter](https://openrouter.ai/)
