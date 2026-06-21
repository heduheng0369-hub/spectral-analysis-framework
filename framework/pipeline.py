import os
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from .config import ProjectConfig
from .preprocessing import (
    als_baseline_batch, snv, msc, remove_cosmic_rays_batch, savgol_filter_1d,
    internal_standard_normalize, window_min_baseline, transmission_to_absorbance,
)
from .modeling import run_pls_cv, run_pls_train_test, compute_metrics
from .plotting import FigureSet


def load_spectral_data(cfg):
    if cfg.data_sheet is None:
        df = pd.read_excel(cfg.data_path)
    elif isinstance(cfg.data_sheet, str):
        df = pd.read_excel(cfg.data_path, sheet_name=cfg.data_sheet)
    else:
        df = pd.read_excel(cfg.data_path, sheet_name=cfg.data_sheet[0])

    if cfg.wavelength_parser:
        exclude = set(cfg.load_meta_cols or [])
        if cfg.target_col:
            exclude.add(cfg.target_col)
        wl_cols = [c for c in df.columns if c not in exclude]
        wavelengths = np.array([cfg.wavelength_parser(c) for c in wl_cols])
    else:
        wl_cols = [c for c in df.columns if c.startswith(cfg.wavelength_prefix)]
        wavelengths = np.array([float(c.replace(cfg.wavelength_prefix, "")) for c in wl_cols])
    X = df[wl_cols].values.astype(float)

    if cfg.target_col and isinstance(cfg.data_sheet, (list, tuple)):
        df_y = pd.read_excel(cfg.data_path, sheet_name=cfg.data_sheet[1])
        y = df_y[cfg.target_col].values
    elif cfg.target_col:
        y = df[cfg.target_col].values
    else:
        y = df[cfg.load_meta_cols].iloc[:, -1].values

    group = None
    if cfg.has_group and cfg.group_col in df.columns:
        raw_group = df[cfg.group_col].values
        if cfg.group_labels:
            rev = {v: k for k, v in cfg.group_labels.items()}
            group = np.array([rev.get(v, v) for v in raw_group])
        else:
            group = raw_group

    print(f"  样品: {X.shape[0]}, 波长点: {X.shape[1]}")
    if y is not None:
        print(f"  {cfg.target_label}: {y.min():.2f} - {y.max():.2f} {cfg.unit}")
    return X, y, wavelengths, group


def _apply_prep(X, wavelengths, step):
    n = step.name
    p = step.params
    if n == "ALS背景扣除":
        return als_baseline_batch(X, **p)[0]
    elif n == "窗口最小值背景扣除":
        return window_min_baseline(X, wavelengths, **p)[0]
    elif n == "MSC校正":
        return msc(X)[0]
    elif n == "SNV校正":
        return snv(X)
    elif n in ("SG滤波", "SG平滑", "SG二阶导数", "SG一阶导数"):
        return savgol_filter_1d(X, **p)
    elif n == "宇宙射线去除":
        r = remove_cosmic_rays_batch(X, **p)
        print(f"  去除 {r[1]} 个宇宙射线尖峰")
        return r[0]
    elif n == "内标归一化":
        return internal_standard_normalize(X, wavelengths, p.pop("ref_wl"), **p)[0]
    elif n == "吸光度转换":
        return transmission_to_absorbance(X)
    raise ValueError(f"未知预处理步骤: {n}")


def run_project(cfg: ProjectConfig):
    project_root = os.path.dirname(os.path.dirname(cfg.data_path)) if os.path.basename(os.path.dirname(cfg.data_path)) == "数据集" else os.path.dirname(cfg.data_path)
    fig_dir = cfg.fig_dir or os.path.join(project_root, "figures")
    os.makedirs(fig_dir, exist_ok=True)
    plots = FigureSet(cfg, fig_dir)
    X, y, wavelengths, group = load_spectral_data(cfg)
    X_current = X.copy()

    prep_plot_count = sum(1 for sp in cfg.preprocessing if sp.plot)
    total = 1 + prep_plot_count + (1 if cfg.high_low_fig else 0) + 2 + 2 + 1
    step = 1

    print("\n" + "=" * 60)
    print(f"  {cfg.description}")
    print("=" * 60)

    prep_count = 0
    for sp in cfg.preprocessing:
        X_new = _apply_prep(X_current, wavelengths, sp)
        if sp.plot:
            print(f"\n[{step}/{total}] {sp.name}")
            if prep_count == 0:
                plots.plot_preprocessing(sp.name, wavelengths, X_current, X_new,
                    annotation_lines=cfg.annotation_lines,
                    title=sp.fig_title, filename=sp.fig_name,
                    description=sp.fig_description)
            else:
                plots.plot_preprocessing_detail(sp.name, wavelengths, X_current, X_new,
                    annotation_lines=cfg.annotation_lines,
                    title=sp.fig_title, filename=sp.fig_name)
            prep_count += 1; step += 1
        X_current = X_new

    ann = cfg.annotation_lines
    print(f"\n[{step}/{total}] 原始光谱")
    plots.plot_raw_spectra(wavelengths, X, y, group=group,
        annotation_lines=ann, title=cfg.raw_spectra_title,
        filename=cfg.raw_spectra_fig + ".png")
    step += 1

    if cfg.high_low_fig:
        print(f"\n[{step}/{total}] 光谱对比")
        plots.plot_spectral_comparison(wavelengths, X_current, y,
            annotation_lines=ann, title=cfg.high_low_title,
            filename=cfg.high_low_fig + ".png")
        step += 1

    print(f"\n[{step}/{total}] PCA分析")
    n_pc = min(cfg.pca_n_components, 10)
    if n_pc <= 3:
        fig, pca, scores, Xs = plots.plot_pca_analysis(wavelengths, X_current, y,
            n_components=n_pc, pca_color_label=cfg.pca_color_label,
            annotation_lines=ann,
            filename=f"{step:02d}_PCA分析.png")
    else:
        fig, pca, scores, Xs = plots.plot_pca_analysis_simple(wavelengths, X_current, y,
            n_components=n_pc, pca_color_label=cfg.pca_color_label,
            annotation_lines=ann,
            filename=f"{step:02d}_PCA分析.png")
    step += 1

    print(f"\n[{step}/{total}] PCA载荷")
    plots.plot_pca_loadings(wavelengths, pca, n_show=min(3, n_pc),
        annotation_lines=ann,
        filename=f"{step:02d}_PCA载荷.png")
    step += 1

    print(f"\n[{step}/{total}] PLS建模")
    Xs = StandardScaler().fit_transform(X_current)

    if cfg.use_crossval_only:
        pls, bn, rml, r2l, yp, yc = run_pls_cv(Xs, y,
            max_components=cfg.pls_max_components, cv=cfg.pls_cv_folds)
        plots.plot_pls_optimization(cfg.pls_max_components, rml, r2l, bn,
            filename=f"{step:02d}_PLS潜变量选择.png"); step += 1
        m = compute_metrics(y, yc)
        print(f"  最佳潜变量: {bn}, R²={m['R2']:.4f}, RMSE={m['RMSE']:.2f} {cfg.unit}")
        print(f"\n[{step}/{total}] PLS预测")
        plots.plot_pls_cv_prediction(y, yc, bn, m, unit=cfg.unit,
            filename=f"{step:02d}_PLS预测结果.png"); step += 1
        coef = pls.coef_.ravel()
    else:
        (pls, bn, tr2, trm, ytr, yte, ytrp, ytep) = run_pls_train_test(Xs, y,
            test_size=cfg.test_size, random_state=cfg.random_state,
            max_components=cfg.pls_max_components)
        plots.plot_pls_optimization(cfg.pls_max_components, trm, tr2, bn,
            filename=f"{step:02d}_PLS潜变量选择.png"); step += 1
        tm = compute_metrics(ytr, ytrp); te = compute_metrics(yte, ytep)
        print(f"  最佳潜变量: {bn}")
        print(f"  训练集: R²={tm['R2']:.4f}, RMSE={tm['RMSE']:.3f} {cfg.unit}")
        print(f"  测试集: R²={te['R2']:.4f}, RMSE={te['RMSE']:.3f} {cfg.unit}")
        coef = pls.coef_.ravel()
        print(f"\n[{step}/{total}] PLS预测")
        plots.plot_pls_train_test_prediction(ytr, yte, ytrp, ytep, bn, tm, te,
            unit=cfg.unit, filename=f"{step:02d}_PLS预测结果.png"); step += 1

    print(f"\n[{step}/{total}] PLS回归系数")
    plots.plot_pls_coefficients(wavelengths, coef,
        annotation_lines=cfg.pls_coef_annotations or cfg.annotation_lines,
        filename=f"{step:02d}_PLS回归系数.png")

    print("\n" + "=" * 60)
    print(f"  完成! 图表 -> {fig_dir}")
    print("=" * 60)
