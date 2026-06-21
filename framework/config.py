from dataclasses import dataclass, field
from typing import Callable, Optional


@dataclass
class PreprocessStep:
    name: str
    func: Callable
    params: dict = field(default_factory=dict)
    plot: bool = True
    fig_name: str = ""
    fig_title: str = ""
    fig_description: str = ""


@dataclass
class AnnotationLine:
    position: float
    label: str
    color: str = "red"


@dataclass
class ProjectConfig:
    name: str
    description: str
    technique: str

    data_path: str
    data_sheet: str
    target_col: str
    target_label: str
    xlabel: str
    unit: str

    preprocessing: list[PreprocessStep]

    raw_spectra_title: str = "Raw Spectra"
    raw_spectra_fig: str = "01_raw_spectra"
    preprocessing_fig_prefix: str = ""
    high_low_title: str = ""
    high_low_fig: str = ""

    annotation_lines: list[AnnotationLine] = field(default_factory=list)
    pca_color_label: str = ""
    pls_coef_annotations: list[AnnotationLine] = field(default_factory=list)

    fig_dir: str = ""
    output_dir: str = ""

    n_plot_samples: int = 10
    pca_n_components: int = 10
    pls_max_components: int = 20
    pls_cv_folds: int = 10
    test_size: float = 0.3
    random_state: int = 42

    has_group: bool = False
    group_col: str = ""
    group_labels: dict = field(default_factory=dict)
    group_colors: dict = field(default_factory=dict)

    load_meta_cols: list = field(default_factory=list)
    wavelength_prefix: str = "WL_"
    wavelength_parser: Optional[Callable] = None

    use_crossval_only: bool = False
    n_preprocessing_figures: int = 2
