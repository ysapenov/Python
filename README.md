# Python: LLM evaluation research and data tooling

[![Analysis](https://github.com/ysapenov/Python/actions/workflows/analysis.yml/badge.svg)](https://github.com/ysapenov/Python/actions/workflows/analysis.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
[![arXiv](https://img.shields.io/badge/arXiv-2606.07069-B31B1B?logo=arxiv&logoColor=white)](https://arxiv.org/abs/2606.07069)

This repo holds the research code behind **[mmPISA-bench](https://github.com/ysapenov/mmPisa-bench)** ([paper](https://arxiv.org/abs/2606.07069)), a benchmark that tests whether LLMs reason equally well across 43 languages. It covers the full pipeline: scraping official OECD PISA translations, aligning them across languages, running **107,500 model evaluations**, and analyzing the results.

## Key results

| Model | Reasoning effort | Accuracy, human translation | Accuracy, machine translation |
|---|---|---:|---:|
| GPT-5.1 | none | 81.4% | 82.6% |
| GPT-5.1 | low | 93.1% | 94.4% |
| GPT-5.1 | medium | 94.2% | 94.8% |
| GPT-5.1 | high | 95.0% | 96.1% |
| Claude Opus 4.5 | low | 94.0% | 95.3% |
| Claude Opus 4.5 | medium | 95.6% | 96.5% |
| Claude Opus 4.5 | high | **96.0%** | **97.4%** |
| Claude Haiku 4.5 | default | 86.7% | 87.2% |

- Turning reasoning on gives the biggest jump. For GPT-5.1, going from none to low adds 12 points, and higher effort adds less each step.
- Machine-translated questions score **as well as or slightly better than** official human translations, in every configuration.
- Difficulty matters most. PISA level 6 questions drop to 65% accuracy, while levels 1 and 2 are near 99%.
- Token cost varies by language. Greek, Icelandic and Korean answers use 50%+ more output tokens than English for the same question.

![Accuracy by reasoning effort](analysis/figures/accuracy_by_effort.png)

<details>
<summary>Accuracy and token cost by language (43 languages)</summary>

![Accuracy by language](analysis/figures/accuracy_by_language.png)
![Output tokens by language](analysis/figures/tokens_by_language.png)

</details>

Full tables: [`analysis/summary.md`](analysis/summary.md). To reproduce them:

```bash
pip install pandas matplotlib tabulate
python analysis/analyze_results.py
```

## Pipeline

```mermaid
flowchart LR
    A[OECD PISA site<br/>43 languages] -->|research/scraping.py<br/>Playwright| B[Raw text per unit and language]
    B -->|line_align.py<br/>line_align_exact.py| C[Aligned questions<br/>and answer options]
    C -->|translation_fill.py<br/>translation_template.py| D[Human + machine<br/>translation sets]
    D -->|PISAqaOpenAI.ipynb<br/>PISAqaClaude.ipynb| E[107,500 graded<br/>model answers]
    E -->|analysis/analyze_results.py| F[Tables and figures]
```

| Path | What it does |
|---|---|
| `research/scraping.py`, `scrapingForce.py` | Scrape PISA units in every available language with Playwright |
| `research/line_align*.py`, `alignment_lines.json` | Align scraped text blocks to the curated English questions |
| `research/translation_*.py`, `words_change.py` | Build the machine-translated counterpart set and fix terms |
| `research/PISAqa*.ipynb` | Run evaluations through the OpenAI and Anthropic APIs at each reasoning effort and record answers, correctness and tokens |
| `research/Claude results/`, `research/GPT results/` | Raw graded results, one CSV per model, effort and translation type |
| `analysis/analyze_results.py` | Aggregates results and draws the figures above |
| `pandas/` | Small pandas utilities: distinct and null counts per column, and a dedup notebook |

## Citation

```bibtex
@article{sapenov2026mmpisa,
  title={mmPISA-bench: Do LLMs Reason Equally Well Across 43 Languages?},
  author={Sapenov, Yerzhan and Savelka, Jaromir},
  journal={arXiv preprint arXiv:2606.07069},
  year={2026}
}
```
