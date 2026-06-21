# Spectral Analysis Framework

A **unified Python framework** for spectral data analysis, supporting multiple spectroscopic techniques including **LIBS**, **NIR**, **Raman**, and **UV-Vis**. It automates the full workflow: data loading, preprocessing, exploratory analysis (PCA), regression modeling (PLS), and publication-ready visualization.

---

## Features

| Capability | Description |
|---|---|
| **Multi-technique** | LIBS, NIR, Raman, UV-Vis — all in one framework |
| **Preprocessing** | ALS baseline, MSC, SNV, Savitzky–Golay derivatives, cosmic ray removal, internal standard normalization, transmission-to-absorbance conversion |
| **Modeling** | PCA (dimensionality reduction) + PLS regression with cross-validation or train/test split |
| **Visualization** | 7–9 auto-generated figures per project: raw spectra, preprocessing effects, PCA analysis, PLS optimization, prediction scatter, regression coefficients |
| **Configuration-driven** | Each project is defined by a simple `ProjectConfig` dataclass — no copy-paste |
| **Batch / single run** | `python run.py` for all projects, `python run.py <name>` for one |

---

## Project Structure

```
spectral-analysis-framework/
├── run.py                          # Entry point
├── README.md
├── framework/
│   ├── __init__.py
│   ├── config.py                   # ProjectConfig & PreprocessStep dataclasses
│   ├── preprocessing.py            # All spectral preprocessing functions
│   ├── modeling.py                 # PCA, PLS, metrics computation
│   ├── plotting.py                 # Figure generation (8 plot types)
│   └── pipeline.py                 # Workflow orchestrator
└── projects/
    ├── __init__.py                  # 7 project configurations
    ├── [datasets/]                  # (referenced from original locations)
    └── [figures/]                   # (auto-generated output)
```

### Modules

| Module | Responsibility |
|---|---|
| `framework/config.py` | `ProjectConfig` and `PreprocessStep` dataclasses that specify every project parameter |
| `framework/preprocessing.py` | Standalone functions: `als_baseline`, `snv`, `msc`, `remove_cosmic_rays`, `savgol_filter_1d`, `internal_standard_normalize`, `window_min_baseline`, `transmission_to_absorbance` |
| `framework/modeling.py` | `run_pca`, `run_pls_cv` (cross-validation), `run_pls_train_test` (train/test split), `compute_metrics` |
| `framework/plotting.py` | `FigureSet` class with 8 plot types: raw spectra, preprocessing before/after, high/low comparison, PCA variance + score plots, PCA loadings, PLS optimization, PLS prediction scatter, PLS regression coefficients |
| `framework/pipeline.py` | `run_project(cfg)` — loads data, chains preprocessing steps, runs PCA & PLS, calls plotting methods in correct order |
| `projects/__init__.py` | 7 pre-defined `ProjectConfig` instances covering all original projects |

---

## Included Projects

| Project ID | Technique | Target | Preprocessing | Samples |
|---|---|---|---|---|
| `iron_ore` | LIBS | Fe grade (%) | ALS background → internal standard normalization | 350 |
| `soil_heavy_metal` | LIBS | Pb (mg/kg) | Window min baseline → Si internal standard normalization | 300 |
| `coal_ash` | NIR | Ash (%) | MSC → SG 2nd derivative | 400 |
| `wine_alcohol` | NIR | Alcohol (%) | SNV → SG filter | 350 |
| `wheat_protein` | NIR | Protein (%) | SG filter | 300 |
| `soil_organic` | Raman | Organic matter (%) | Cosmic ray removal → ALS → SG smooth + SNV | 300 |
| `water_cod` | UV-Vis | COD (mg/L) | Absorbance conversion → SNV → SG filter | 300 |

---

## Quick Start

### Prerequisites

- Python 3.10+
- Install dependencies:

```bash
pip install numpy pandas matplotlib scikit-learn scipy openpyxl
```

### Run All Projects

```bash
python run.py
```

### Run a Single Project

```bash
python run.py iron_ore
python run.py coal_ash wine_alcohol
```

Output figures are saved to each project's `figures/` directory.

---

## Configuration

A project is defined by a `ProjectConfig` dataclass. Example (from `projects/__init__.py`):

```python
iron_ore = ProjectConfig(
    name="LIBS铁矿石品位预测",
    description="LIBS铁矿石品位预测 - 数据分析全流程",
    technique="LIBS",
    data_path=".../铁矿石LIBS光谱数据集.xlsx",
    data_sheet=None,                     # None = first sheet
    target_col="Fe_Grade(%)",
    target_label="Fe品位",
    xlabel="波长 (nm)",
    unit="%",
    preprocessing=[
        PreprocessStep("ALS背景扣除", "ALS背景扣除",
                       params={"lam": 1e7, "p": 0.005, "n_iter": 15},
                       fig_name="02_背景扣除效果.png"),
        PreprocessStep("内标归一化", "内标归一化",
                       params={"ref_wl": 404.6, "window": 3},
                       fig_name="03_归一化效果.png"),
    ],
    annotation_lines=[...],
    use_crossval_only=True,
    ...
)
```

### Preprocessing Steps

| Step name (in config) | Function | Parameters |
|---|---|---|
| `ALS背景扣除` | `als_baseline_batch` | `lam`, `p`, `n_iter` |
| `窗口最小值背景扣除` | `window_min_baseline` | `window`, `smooth_window` |
| `MSC校正` | `msc` | — |
| `SNV校正` | `snv` | — |
| `SG滤波` / `SG平滑` | `savgol_filter_1d` | `window_length`, `polyorder`, `deriv` |
| `SG二阶导数` | `savgol_filter_1d` | `window_length`, `polyorder`, `deriv=2` |
| `宇宙射线去除` | `remove_cosmic_rays_batch` | `kernel_size`, `threshold` |
| `内标归一化` | `internal_standard_normalize` | `ref_wl`, `window` |
| `吸光度转换` | `transmission_to_absorbance` | — |

---

## Output Figures

Each project generates the following figures (number varies by config):

| # | Figure | Description |
|---|---|---|
| 01 | Raw spectra | Full spectra overview + high/low target comparison |
| 02–04 | Preprocessing | Before/after each preprocessing step |
| — | Spectral comparison | Mean spectra of high vs low target groups (if configured) |
| PCA | PCA variance + scores | Explained variance bar, PC1–PC2/PC3 score plots |
| PCA Loadings | Loading vectors | Top 3 PCs with wavelength annotations |
| PLS Opt | Latent variable selection | RMSECV / R² vs number of components |
| PLS Pred | Prediction scatter | True vs predicted (CV or train/test) |
| PLS Coef | Regression coefficients | Wavelength importance plot |

---

## Extending

To add a new spectroscopic project:

1. Create a `ProjectConfig` in `projects/__init__.py`
2. Define `preprocessing` steps, `annotation_lines`, and other parameters
3. Run with `python run.py your_project_id`

To add a new preprocessing method:
1. Add the function to `framework/preprocessing.py`
2. Add a new branch in the `_apply_prep` switch in `framework/pipeline.py`

---

## Comparison with Original Code

The original 7 `run_all.py` files (300–480 lines each, ~2800 lines total) shared ~80% duplicate code. This framework reduces that to:

- **~550 lines** of reusable framework code
- **~30 lines per project** (configuration only)
- **~760 lines total** — a **73% reduction** in code volume

All original functionality is preserved, with improved consistency, error handling, and extensibility.
