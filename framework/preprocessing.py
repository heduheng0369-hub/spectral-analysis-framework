import warnings
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.signal import savgol_filter, medfilt
warnings.filterwarnings("ignore", category=FutureWarning, module="scipy.sparse")


def als_baseline(y, lam=1e6, p=0.01, n_iter=20):
    L = len(y)
    diags = np.array([1, -2, 1])
    D = sparse.diags(diags, [0, 1, 2], shape=(L - 2, L)).tocsc()
    DTD = lam * (D.T @ D)
    w = np.ones(L)
    E = sparse.eye(L, format="csc")
    for _ in range(n_iter):
        W = sparse.diags(w, 0, shape=(L, L), format="csc")
        Z = W + DTD
        baseline = spsolve(Z, w * y)
        w = p * (y > baseline) + (1 - p) * (y <= baseline)
    return baseline


def als_baseline_batch(X, lam=1e7, p=0.005, n_iter=15, verbose=True):
    X_out = np.zeros_like(X)
    baselines = np.zeros_like(X)
    n = X.shape[0]
    for i in range(n):
        baseline = als_baseline(X[i], lam=lam, p=p, n_iter=n_iter)
        baselines[i] = baseline
        X_out[i] = np.maximum(X[i] - baseline, 0)
        if verbose and (i + 1) % 50 == 0:
            print(f"    ALS processed {i+1}/{n}")
    return X_out, baselines


def snv(X):
    mean = X.mean(axis=1, keepdims=True)
    std = X.std(axis=1, keepdims=True)
    std[std == 0] = 1
    return (X - mean) / std


def msc(X, reference=None):
    if reference is None:
        reference = X.mean(axis=0)
    X_msc = np.zeros_like(X)
    for i in range(X.shape[0]):
        slope = np.dot(X[i] - X[i].mean(), reference - reference.mean()) / np.dot(reference - reference.mean(), reference - reference.mean())
        intercept = X[i].mean() - slope * reference.mean()
        X_msc[i] = (X[i] - intercept) / slope
    return X_msc, reference


def remove_cosmic_rays(spectrum, kernel_size=7, threshold=5):
    if kernel_size % 2 == 0:
        kernel_size += 1
    med = medfilt(spectrum, kernel_size=kernel_size)
    diff = spectrum - med
    std_diff = np.std(diff)
    mask = np.abs(diff) > threshold * std_diff
    cleaned = spectrum.copy()
    cleaned[mask] = med[mask]
    return cleaned, int(np.sum(mask))


def remove_cosmic_rays_batch(X, kernel_size=7, threshold=5):
    X_out = np.zeros_like(X)
    total = 0
    for i in range(X.shape[0]):
        X_out[i], n = remove_cosmic_rays(X[i], kernel_size, threshold)
        total += n
    return X_out, total


def savgol_filter_1d(X, window_length=11, polyorder=3, deriv=0, axis=1):
    return savgol_filter(X, window_length, polyorder, deriv=deriv, axis=axis)


def internal_standard_normalize(X, wavelengths, ref_wl, window=3):
    ref_idx = np.argmin(np.abs(wavelengths - ref_wl))
    start = max(0, ref_idx - window)
    end = min(X.shape[1], ref_idx + window + 1)
    ref_intensities = np.mean(X[:, start:end], axis=1)
    ref_intensities = np.maximum(ref_intensities, 1e-10)
    return X / ref_intensities[:, np.newaxis], ref_intensities


def window_min_baseline(X, wavelengths, window=50, smooth_window=101):
    X_corr = np.zeros_like(X)
    baselines = np.zeros_like(X)
    half_win = window // 2
    for i in range(X.shape[0]):
        spectrum = X[i]
        baseline = np.zeros_like(spectrum)
        for j in range(len(spectrum)):
            s = max(0, j - half_win)
            e = min(len(spectrum), j + half_win)
            baseline[j] = np.min(spectrum[s:e])
        baseline = savgol_filter(baseline, window_length=smooth_window, polyorder=3)
        baselines[i] = baseline
        X_corr[i] = np.maximum(spectrum - baseline, 0)
    return X_corr, baselines


def transmission_to_absorbance(T):
    T_safe = np.clip(T, 1e-6, None)
    return np.log10(1.0 / T_safe)
