import numpy as np
from sklearn.decomposition import PCA
from sklearn.cross_decomposition import PLSRegression
from sklearn.model_selection import cross_val_predict, train_test_split
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error


def run_pca(X, n_components=10):
    pca = PCA(n_components=n_components)
    scores = pca.fit_transform(X)
    return pca, scores


def run_pls_cv(X, y, max_components=15, cv=10):
    rmse_list, r2_list = [], []
    for n in range(1, max_components + 1):
        pls = PLSRegression(n_components=n, scale=False)
        y_cv = cross_val_predict(pls, X, y, cv=cv)
        rmse_list.append(np.sqrt(mean_squared_error(y, y_cv)))
        r2_list.append(r2_score(y, y_cv))
    best_n = int(np.argmin(rmse_list)) + 1
    pls = PLSRegression(n_components=best_n, scale=False)
    y_cv = cross_val_predict(pls, X, y, cv=cv)
    pls.fit(X, y)
    y_pred = pls.predict(X).ravel()
    return pls, best_n, rmse_list, r2_list, y_pred, y_cv


def run_pls_train_test(X, y, test_size=0.3, random_state=42, max_components=20):
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    test_r2_list, test_rmse_list = [], []
    for n in range(1, max_components + 1):
        pls = PLSRegression(n_components=n)
        pls.fit(X_train, y_train)
        yp = pls.predict(X_test).ravel()
        test_r2_list.append(r2_score(y_test, yp))
        test_rmse_list.append(np.sqrt(mean_squared_error(y_test, yp)))
    best_n = int(np.argmax(test_r2_list)) + 1
    pls = PLSRegression(n_components=best_n)
    pls.fit(X_train, y_train)
    y_train_pred = pls.predict(X_train).ravel()
    y_test_pred = pls.predict(X_test).ravel()
    return (pls, best_n, test_r2_list, test_rmse_list,
            y_train, y_test, y_train_pred, y_test_pred)


def compute_metrics(y_true, y_pred):
    return {
        "R2": r2_score(y_true, y_pred),
        "RMSE": np.sqrt(mean_squared_error(y_true, y_pred)),
        "MAE": mean_absolute_error(y_true, y_pred),
        "RPD": np.std(y_true) / max(np.sqrt(mean_squared_error(y_true, y_pred)), 1e-10),
    }
