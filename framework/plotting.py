import os
import warnings
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
warnings.filterwarnings("ignore", category=UserWarning, module="matplotlib")

rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
rcParams["axes.unicode_minus"] = False
rcParams["figure.dpi"] = 150
rcParams["savefig.dpi"] = 150
rcParams["font.size"] = 11
rcParams["axes.titlesize"] = 14
rcParams["axes.labelsize"] = 12

plt.rcParams.update(rcParams)

_viridis = plt.cm.viridis
_RdYlBu_r = plt.cm.RdYlBu_r


def _save(fig, fig_dir, name):
    path = os.path.join(fig_dir, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  已保存: {name}")


class FigureSet:
    def __init__(self, cfg, fig_dir):
        self.cfg = cfg
        self.fig_dir = fig_dir
        os.makedirs(fig_dir, exist_ok=True)

    def set_chinese_font(self):
        for font in ["Microsoft YaHei", "SimHei", "STHeiti"]:
            try:
                rcParams["font.sans-serif"] = [font]
                return font
            except Exception:
                continue
        return "DejaVu Sans"

    def plot_raw_spectra(self, wavelengths, X_raw, y, group=None, annotation_lines=None,
                         title="", filename=""):
        fig, axes = plt.subplots(1, 2, figsize=(16, 5))

        if group is not None and hasattr(self.cfg, "group_labels") and self.cfg.group_labels:
            colors_map = self.cfg.group_colors
            labels_map = self.cfg.group_labels
            for g in sorted(set(group)):
                mask = group == g
                idx = np.where(mask)[0][:10]
                for i in idx:
                    axes[0].plot(wavelengths, X_raw[i], color=colors_map.get(g, "gray"),
                                 alpha=0.4, linewidth=0.8)
                axes[0].plot([], [], color=colors_map.get(g, "gray"),
                             label=labels_map.get(g, str(g)), linewidth=2)
        else:
            step = max(1, X_raw.shape[0] // 20)
            for i in range(0, X_raw.shape[0], step):
                axes[0].plot(wavelengths, X_raw[i], alpha=0.4, linewidth=0.8)
        axes[0].set_xlabel(self.cfg.xlabel)
        axes[0].set_ylabel("强度 / 吸光度")
        axes[0].set_title(title or f"全部 {self.cfg.technique} 光谱")
        if group is not None:
            axes[0].legend(fontsize=10)

        sorted_idx = np.argsort(y)
        low_idx = sorted_idx[:5]
        high_idx = sorted_idx[-5:]
        for idx in low_idx:
            axes[1].plot(wavelengths, X_raw[idx], linewidth=0.7, alpha=0.7,
                         label=f"{y[idx]:.1f}")
        for idx in high_idx:
            axes[1].plot(wavelengths, X_raw[idx], linewidth=0.7, alpha=0.7,
                         label=f"{y[idx]:.1f}")
        axes[1].set_xlabel(self.cfg.xlabel)
        axes[1].set_ylabel("强度 / 吸光度")
        axes[1].set_title(f"高低{self.cfg.target_label}对比")
        axes[1].legend(fontsize=8)

        if annotation_lines:
            for al in annotation_lines:
                axes[1].axvline(x=al.position, color=al.color, linestyle="--", alpha=0.4)
                axes[1].text(al.position, axes[1].get_ylim()[1] * 0.95,
                             al.label, ha="center", fontsize=7, color=al.color)

        plt.tight_layout()
        _save(fig, self.fig_dir, filename or "01_原始光谱.png")
        return fig

    def plot_preprocessing(self, prep_name, wavelengths, X_before, X_after,
                           y=None, annotation_lines=None, title="", filename="",
                           description=""):
        fig, axes = plt.subplots(2, 1, figsize=(14, 8))

        for i in range(min(5, X_before.shape[0])):
            axes[0].plot(wavelengths, X_before[i], alpha=0.7, linewidth=0.6)
        axes[0].set_title(f"{description or prep_name} - 处理前")
        axes[0].set_ylabel("值")

        for i in range(min(5, X_after.shape[0])):
            axes[1].plot(wavelengths, X_after[i], alpha=0.7, linewidth=0.6)
        axes[1].set_title(f"{description or prep_name} - 处理后")
        axes[1].set_xlabel(self.cfg.xlabel)
        axes[1].set_ylabel("值")

        if annotation_lines:
            for al in annotation_lines:
                for ax in axes:
                    ax.axvline(x=al.position, color=al.color, linestyle="--", alpha=0.3)

        plt.tight_layout()
        _save(fig, self.fig_dir, filename or f"02_{prep_name}.png")
        return fig

    def plot_preprocessing_detail(self, prep_name, wavelengths, X_before, X_after,
                                  y=None, annotation_lines=None, title="", filename=""):
        step = max(1, X_before.shape[0] // 10)
        fig, axes = plt.subplots(1, 2, figsize=(16, 5))
        for i in range(0, X_before.shape[0], step):
            axes[0].plot(wavelengths, X_before[i], alpha=0.4, linewidth=0.8)
        axes[0].set_title(f"{prep_name} 前")
        axes[0].set_xlabel(self.cfg.xlabel)
        for i in range(0, X_after.shape[0], step):
            axes[1].plot(wavelengths, X_after[i], alpha=0.4, linewidth=0.8)
        axes[1].set_title(f"{prep_name} 后")
        axes[1].set_xlabel(self.cfg.xlabel)

        if annotation_lines:
            for al in annotation_lines:
                for ax in axes:
                    ax.axvline(x=al.position, color=al.color, linestyle="--", alpha=0.3)
        plt.tight_layout()
        _save(fig, self.fig_dir, filename or f"02_{prep_name}.png")
        return fig

    def plot_spectral_comparison(self, wavelengths, X, y, annotation_lines=None,
                                  title="", filename=""):
        sorted_idx = np.argsort(y)
        n_group = 50
        low_group = sorted_idx[:n_group]
        high_group = sorted_idx[-n_group:]
        mean_low = X[low_group].mean(axis=0)
        mean_high = X[high_group].mean(axis=0)
        std_low = X[low_group].std(axis=0)
        std_high = X[high_group].std(axis=0)

        fig, ax = plt.subplots(figsize=(14, 6))
        ax.plot(wavelengths, mean_high, color="red", linewidth=0.7,
                label=f"高{self.cfg.target_label}组 (n={n_group})")
        ax.fill_between(wavelengths, mean_high - std_high, mean_high + std_high, alpha=0.15, color="red")
        ax.plot(wavelengths, mean_low, color="blue", linewidth=0.7,
                label=f"低{self.cfg.target_label}组 (n={n_group})")
        ax.fill_between(wavelengths, mean_low - std_low, mean_low + std_low, alpha=0.15, color="blue")
        ax.set_xlabel(self.cfg.xlabel)
        ax.set_ylabel("值")
        ax.set_title(title or f"高低{self.cfg.target_label}平均光谱对比")
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        if annotation_lines:
            for al in annotation_lines:
                ax.axvline(x=al.position, color=al.color, linestyle="--", alpha=0.6)
                ax.annotate(al.label, xy=(al.position, ax.get_ylim()[1] * 0.9),
                            fontsize=8, color=al.color, ha="center", rotation=90, va="top")

        plt.tight_layout()
        _save(fig, self.fig_dir, filename or "04_光谱对比.png")
        return fig

    def plot_pca_analysis(self, wavelengths, X, y, n_components=10, pca_color_label="",
                           annotation_lines=None, title="", filename=""):
        from sklearn.preprocessing import StandardScaler
        X_scaled = StandardScaler().fit_transform(X)
        pca, scores = self._run_pca(X_scaled, n_components)
        evr = pca.explained_variance_ratio_

        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        x_range = range(1, min(n_components, len(evr)) + 1)
        axes[0].bar(x_range, evr[:len(x_range)] * 100, alpha=0.7, color="steelblue", edgecolor="navy")
        cumvar = np.cumsum(evr)
        axes[0].plot(x_range, cumvar[:len(x_range)] * 100, "ro-", markersize=5)
        axes[0].axhline(y=95, color="gray", linestyle="--", alpha=0.5, label="95%")
        axes[0].set_xlabel("主成分")
        axes[0].set_ylabel("方差解释比 (%)")
        axes[0].set_title("PCA 方差解释比")
        axes[0].legend(fontsize=9)

        sc = axes[1].scatter(scores[:, 0], scores[:, 1], c=y, cmap="RdYlBu_r",
                             s=20, alpha=0.7, edgecolors="gray", linewidth=0.3)
        plt.colorbar(sc, ax=axes[1], label=pca_color_label or self.cfg.target_label)
        axes[1].set_xlabel(f"PC1 ({evr[0]*100:.1f}%)")
        axes[1].set_ylabel(f"PC2 ({evr[1]*100:.1f}%)")
        axes[1].set_title("PCA 得分图 (PC1 vs PC2)")
        axes[1].grid(True, alpha=0.3)

        sc2 = axes[2].scatter(scores[:, 0], scores[:, 2], c=y, cmap="RdYlBu_r",
                              s=20, alpha=0.7, edgecolors="gray", linewidth=0.3)
        plt.colorbar(sc2, ax=axes[2], label=pca_color_label or self.cfg.target_label)
        axes[2].set_xlabel(f"PC1 ({evr[0]*100:.1f}%)")
        axes[2].set_ylabel(f"PC3 ({evr[2]*100:.1f}%)")
        axes[2].set_title("PCA 得分图 (PC1 vs PC3)")
        axes[2].grid(True, alpha=0.3)

        plt.tight_layout()
        _save(fig, self.fig_dir, filename or "05_PCA分析.png")
        return fig, pca, scores, X_scaled

    def plot_pca_loadings(self, wavelengths, pca, n_show=3, annotation_lines=None,
                           title="", filename=""):
        fig, axes = plt.subplots(n_show, 1, figsize=(14, 10 if n_show == 3 else 8),
                                 sharex=True)
        if n_show == 1:
            axes = [axes]
        for i in range(n_show):
            axes[i].plot(wavelengths, pca.components_[i], linewidth=0.6, color="navy")
            axes[i].axhline(y=0, color="gray", linestyle="-", alpha=0.3)
            axes[i].set_ylabel(f"PC{i+1} 载荷")
            axes[i].set_title(f"PC{i+1} ({pca.explained_variance_ratio_[i]*100:.1f}%)" if i > 0 else "")
        axes[0].set_title(title or f"前{n_show}个PC载荷分析")
        axes[-1].set_xlabel(self.cfg.xlabel)

        if annotation_lines:
            for al in annotation_lines:
                for ax in axes:
                    ax.axvline(x=al.position, color=al.color, linestyle=":", alpha=0.3)

        plt.tight_layout()
        _save(fig, self.fig_dir, filename or "06_PCA载荷.png")
        return fig

    def plot_pls_optimization(self, max_components, rmse_list, r2_list, best_n,
                               xlabel="成分数", title="", filename=""):
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        x = range(1, max_components + 1)
        axes[0].plot(x, rmse_list, "bo-", markersize=5)
        axes[0].axvline(x=best_n, color="red", linestyle="--", alpha=0.7,
                        label=f"最佳={best_n}")
        axes[0].set_xlabel(xlabel)
        axes[0].set_ylabel("RMSECV")
        axes[0].set_title("潜变量数 vs RMSECV")
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)

        axes[1].plot(x, r2_list, "gs-", markersize=5)
        axes[1].axvline(x=best_n, color="red", linestyle="--", alpha=0.7,
                        label=f"最佳={best_n}")
        axes[1].set_xlabel(xlabel)
        axes[1].set_ylabel("R²")
        axes[1].set_title("潜变量数 vs R²")
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()
        _save(fig, self.fig_dir, filename or "07_PLS优化.png")
        return fig

    def plot_pls_cv_prediction(self, y_true, y_cv_pred, best_n, metrics,
                                unit="", title="", filename=""):
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        axes[0].scatter(y_true, y_cv_pred, c="coral", s=15, alpha=0.6,
                        edgecolors="gray", linewidth=0.3)
        lims = [min(y_true.min(), y_cv_pred.min()),
                max(y_true.max(), y_cv_pred.max())]
        margin = (lims[1] - lims[0]) * 0.05 or 1
        lims = [lims[0] - margin, lims[1] + margin]
        axes[0].plot(lims, lims, "r--", linewidth=1.5)
        axes[0].set_xlim(lims)
        axes[0].set_ylim(lims)
        axes[0].set_xlabel(f"真实{self.cfg.target_label} ({self.cfg.unit})")
        axes[0].set_ylabel(f"预测{self.cfg.target_label} ({self.cfg.unit})")
        axes[0].set_title(f"交叉验证预测 ({best_n}个潜变量)")
        axes[0].set_aspect("equal")
        axes[0].grid(True, alpha=0.3)

        res = y_true - y_cv_pred
        axes[1].hist(res, bins=20, alpha=0.6, color="steelblue", edgecolor="black")
        axes[1].axvline(x=0, color="k", linestyle="--")
        axes[1].set_xlabel(f"残差 ({self.cfg.unit})")
        axes[1].set_ylabel("频次")
        axes[1].set_title(f"R²={metrics['R2']:.4f}, RMSE={metrics['RMSE']:.2f}")

        plt.tight_layout()
        _save(fig, self.fig_dir, filename or "08_PLS预测结果.png")
        return fig

    def plot_pls_train_test_prediction(self, y_train, y_test, y_train_pred, y_test_pred,
                                        best_n, train_metrics, test_metrics,
                                        unit="", filename=""):
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))

        axes[0].scatter(y_train, y_train_pred, c="steelblue", alpha=0.5, s=25,
                        label=f"训练集 R²={train_metrics['R2']:.4f}")
        axes[0].scatter(y_test, y_test_pred, c="coral", alpha=0.7, s=30, marker="^",
                        label=f"测试集 R²={test_metrics['R2']:.4f}")
        lims = [min(y_train.min(), y_test.min(), y_train_pred.min(), y_test_pred.min()),
                max(y_train.max(), y_test.max(), y_train_pred.max(), y_test_pred.max())]
        margin = (lims[1] - lims[0]) * 0.05 or 1
        lims = [lims[0] - margin, lims[1] + margin]
        axes[0].plot(lims, lims, "k--", linewidth=1.5)
        axes[0].set_xlim(lims)
        axes[0].set_ylim(lims)
        axes[0].set_xlabel(f"真实值 ({self.cfg.unit})")
        axes[0].set_ylabel(f"预测值 ({self.cfg.unit})")
        axes[0].set_title("预测 vs 真实")
        axes[0].legend(fontsize=9)
        axes[0].set_aspect("equal")

        res_train = y_train - y_train_pred
        res_test = y_test - y_test_pred
        axes[1].hist(res_train, bins=20, alpha=0.6, color="steelblue",
                     label="训练集", edgecolor="black")
        axes[1].hist(res_test, bins=15, alpha=0.6, color="coral",
                     label="测试集", edgecolor="black")
        axes[1].axvline(x=0, color="k", linestyle="--")
        axes[1].set_xlabel("残差")
        axes[1].set_ylabel("频次")
        axes[1].set_title("残差分布")
        axes[1].legend()

        axes[2].scatter(y_train_pred, res_train, c="steelblue", alpha=0.5, s=20,
                        label="训练集")
        axes[2].scatter(y_test_pred, res_test, c="coral", alpha=0.7, s=25, marker="^",
                        label="测试集")
        axes[2].axhline(y=0, color="k", linestyle="--")
        axes[2].set_xlabel("预测值")
        axes[2].set_ylabel("残差")
        axes[2].set_title("残差 vs 预测值")
        axes[2].legend()

        plt.tight_layout()
        _save(fig, self.fig_dir, filename or "08_PLS预测结果.png")
        return fig

    def plot_pls_coefficients(self, wavelengths, coef, annotation_lines=None,
                               title="", filename=""):
        fig, ax = plt.subplots(figsize=(14, 5))
        ax.plot(wavelengths, coef, "navy", linewidth=0.6)
        ax.axhline(y=0, color="gray", linestyle="-", alpha=0.3)
        ax.fill_between(wavelengths, coef, 0, where=(coef > 0),
                        alpha=0.3, color="red", label="正相关")
        ax.fill_between(wavelengths, coef, 0, where=(coef < 0),
                        alpha=0.3, color="blue", label="负相关")

        if annotation_lines:
            for al in annotation_lines:
                ax.axvline(x=al.position, color=al.color, linestyle="--", alpha=0.5)
                ax.text(al.position, ax.get_ylim()[1] * 0.9, al.label,
                        ha="center", fontsize=8, color=al.color)
        ax.set_xlabel(self.cfg.xlabel)
        ax.set_ylabel("回归系数")
        ax.set_title(title or "PLS回归系数")
        ax.legend(fontsize=10)

        plt.tight_layout()
        _save(fig, self.fig_dir, filename or "09_PLS回归系数.png")
        return fig

    def plot_pca_analysis_simple(self, wavelengths, X, y, n_components=10,
                                  pca_color_label="", annotation_lines=None,
                                  title="", filename=""):
        from sklearn.preprocessing import StandardScaler
        X_scaled = StandardScaler().fit_transform(X)
        pca, scores = self._run_pca(X_scaled, n_components)
        evr = pca.explained_variance_ratio_

        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        x_range = range(1, min(n_components, len(evr)) + 1)
        axes[0].bar(x_range, evr[:len(x_range)] * 100, alpha=0.7, color="steelblue")
        cumvar = np.cumsum(evr)
        axes[0].plot(x_range, cumvar[:len(x_range)] * 100, "ro-", markersize=5)
        axes[0].axhline(y=95, color="gray", linestyle="--", alpha=0.5, label="95%")
        axes[0].set_xlabel("主成分")
        axes[0].set_ylabel("解释方差 (%)")
        axes[0].set_title("PCA方差解释")
        axes[0].legend(fontsize=9)

        sc = axes[1].scatter(scores[:, 0], scores[:, 1], c=y, cmap="RdYlBu_r",
                             s=25, alpha=0.7, edgecolors="none")
        plt.colorbar(sc, ax=axes[1], label=pca_color_label or self.cfg.target_label)
        axes[1].set_xlabel(f"PC1 ({evr[0]*100:.1f}%)")
        axes[1].set_ylabel(f"PC2 ({evr[1]*100:.1f}%)")
        axes[1].set_title("PCA得分图")
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()
        _save(fig, self.fig_dir, filename or "05_PCA分析.png")
        return fig, pca, scores, X_scaled

    def plot_pls_optimization_simple(self, max_components, rmse_list, best_n,
                                      title="", filename=""):
        fig, ax = plt.subplots(figsize=(10, 5))
        x = range(1, max_components + 1)
        ax.plot(x, rmse_list, "bo-", markersize=5)
        ax.axvline(x=best_n, color="red", linestyle="--", label=f"最佳={best_n}")
        ax.set_xlabel("潜变量数")
        ax.set_ylabel("RMSECV")
        ax.set_title("潜变量数优化")
        ax.legend()
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        _save(fig, self.fig_dir, filename or "07_PLS优化.png")
        return fig

    def _run_pca(self, X, n_components):
        from sklearn.decomposition import PCA as _PCA
        pca = _PCA(n_components=n_components)
        scores = pca.fit_transform(X)
        return pca, scores
