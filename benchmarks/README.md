# Descriptive Reference Corpus & Custom Voice Calibration

This folder provides the anonymized summary statistics behind the default `stats-journal` review thresholds in [`skills/academic-writing/assets/profiles.json`](../skills/academic-writing/assets/profiles.json), plus a utility script for calibrating thresholds on your own past papers.

## Contents

- [`aggregate-results.json`](aggregate-results.json): Anonymized aggregate and subfield-level descriptive statistics (both pooled rates and paper-level mean, median, interquartile range, minimum, and maximum) computed across 13 full-text LaTeX manuscripts (100,188 prose words) in mathematical statistics, high-dimensional inference, and uncertainty quantification (*Annals of Statistics*, *JASA*, *Biometrika*, *JMLR*, *SIAM/ASA JUQ*, and statistical theory preprints).
- [`compute_corpus_metrics.py`](compute_corpus_metrics.py): Standalone calibration utility that scans any local directory of `.tex` manuscripts with `aw_lint` and prints summary quantiles so you can tailor `profiles.json` to your own writing voice or subfield.

## Calibrate on Your Own Papers

Point `compute_corpus_metrics.py` at a local folder of your own accepted LaTeX manuscripts:

```bash
python benchmarks/compute_corpus_metrics.py --corpus-dir /path/to/my_past_papers
```

## Statistical Definitions

For a collection of $N$ manuscripts where manuscript $i$ has $w_i$ prose words and count $c_i$ of a feature (such as headings, non-citation semicolons, or em-dashes):

- **Pooled rate per 1,000 words**: $1000 \times (\sum_{i=1}^N c_i) / (\sum_{i=1}^N w_i)$.
- **Paper-level mean, median, and IQR**: computed across the $N$ individual per-paper ratios $r_i = 1000\, c_i / w_i$ (or $w_i / h_i$ for prose words per heading).
