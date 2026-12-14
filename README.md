# Visual Deepfake Generalization Evaluation

Controlled evaluation protocol and statistical analysis framework for measuring generalization degradation of visual deepfake detectors across unseen manipulation methods, manipulation categories, and H.264 video compression levels.

## Research Focus
- **Unseen-Method Degradation:** Quantifying performance drop (ΔAUC and ΔF1-Score) between seen-method and unseen-method evaluation across manipulation categories (*face-swap*, *face-reenactment*, *talking-face*).
- **Compression Robustness:** Measuring the effect of H.264 video compression levels on unseen-method detection performance.
- **Rank Stability:** Evaluating whether detector rankings shift between seen-method and unseen-method scenarios using Spearman rank correlation (ρ).
- **Leakage Control & Reproducibility:** Strict separation of preprocessing/threshold calibration from test sets, deterministic configuration (`seed = 42`), and transparent exclusion logging.

## Repository Structure

```text
visual-deepfake-generalization-eval/
├── README.md                  # Documentation and reproduction guide
├── LICENSE                    # MIT License
├── requirements.txt           # Core Python dependencies
├── .gitignore                 # Excludes raw videos, model weights, and caches
├── configs/                   # Experiment configuration (YAML) and model cards (JSON)
├── manifests/                 # Video ID manifests (SHA-256) and excluded sample logs
├── scripts/                   # Inference, metric computation, and statistical analysis scripts
└── results/
    ├── tables/                # Aggregated metric tables and statistical test outputs
    └── figures/               # Boxplots, CI error bars, and rank-shift visualizations
```

## Setup

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

## Data & Ethics Notice
- Raw videos and facial imagery from public benchmarks are **not redistributed** in this repository.
- Only official benchmark references, anonymized video ID manifests, checksums, and evaluation/statistical scripts are stored here in compliance with non-commercial academic dataset licenses.
