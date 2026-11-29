"""Train and compare models on the eBay laptop data, then save the best one.

Run from the project root:
    python src/train_ebay.py
Reads  data/raw/ebay_cleaned.csv
Writes models/ebay_model.joblib and reports/ebay_model_comparison.csv
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_predict, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ebay_data import CONDITIONS, clean_ebay, load_raw

MODEL_PATH = Path("models/ebay_model.joblib")
REPORT_PATH = Path("reports/ebay_model_comparison.csv")
RANDOM_STATE = 42

NUMBER_COLS = ["cpu_tier", "cpu_gen", "ram_gb", "storage_gb", "screen_size", "resolution_pixels"]
CATEGORY_COLS = ["brand", "processor", "cpu_brand", "gpu_type", "condition"]


def build_preprocessor(scale_numbers: bool) -> ColumnTransformer:
    """Fill blanks, and turn text columns into 0/1 columns."""
    number_steps = [("fill_gaps", SimpleImputer(strategy="median"))]
    if scale_numbers:                      # only the linear model needs this
        number_steps.append(("scale", StandardScaler()))
    return ColumnTransformer([
        ("numbers", Pipeline(number_steps), NUMBER_COLS),
        ("categories", OneHotEncoder(handle_unknown="ignore"), CATEGORY_COLS),
    ])


def make_models() -> dict:
    return {
        "Baseline (average price)": Pipeline([
            ("prep", build_preprocessor(False)),
            ("model", DummyRegressor(strategy="mean"))]),
        "Linear Regression": Pipeline([
            ("prep", build_preprocessor(True)),
            ("model", LinearRegression())]),
        "Random Forest": Pipeline([
            ("prep", build_preprocessor(False)),
            ("model", RandomForestRegressor(
                n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1))]),
        "LightGBM": Pipeline([
            ("prep", build_preprocessor(False)),
            ("model", LGBMRegressor(
                n_estimators=300, learning_rate=0.05,
                random_state=RANDOM_STATE, verbose=-1))]),
    }


def split_data(df: pd.DataFrame):
    X = df[NUMBER_COLS + CATEGORY_COLS]
    y = np.log1p(df["price"])              # models learn the log of the price
    return train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE)


def compare_models(models, X_train, X_test, y_train, y_test):
    """Practice exams (cross-validation) on training data, then one final exam."""
    rows, fitted = [], {}
    actual = np.expm1(y_test)
    for name, model in models.items():
        cv_error = -cross_val_score(model, X_train, y_train, cv=5,
                                    scoring="neg_mean_absolute_error").mean()
        model.fit(X_train, y_train)
        predicted = np.expm1(model.predict(X_test))
        rows.append({
            "Model": name,
            "MAE ($)": mean_absolute_error(actual, predicted),
            "RMSE ($)": np.sqrt(mean_squared_error(actual, predicted)),
            "R2": r2_score(actual, predicted),
            "CV error (log scale)": cv_error,
        })
        fitted[name] = model
    return pd.DataFrame(rows).set_index("Model").round(3), fitted


def build_bundle(df: pd.DataFrame, best_pipeline, results: pd.DataFrame, best_name: str) -> dict:
    """Everything the app needs, in one object: model, dropdown options, price range."""
    X = df[NUMBER_COLS + CATEGORY_COLS]
    y = np.log1p(df["price"])

    # Likely range: how far real prices were from the model's guess on unseen rows
    out_of_fold = np.expm1(cross_val_predict(
        best_pipeline, X, y, cv=KFold(5, shuffle=True, random_state=RANDOM_STATE)))
    ratio = df["price"].to_numpy() / out_of_fold
    low_ratio, high_ratio = np.quantile(ratio, [0.10, 0.90])

    best_pipeline.fit(X, y)                # final model learns from all rows

    proc = (df.drop_duplicates("processor")
              .sort_values(["cpu_brand", "cpu_tier", "cpu_gen"]))
    resolutions = (df.dropna(subset=["resolution"]).groupby("resolution")
                     .agg(n=("price", "size"), pixels=("resolution_pixels", "first")))
    resolutions = resolutions[resolutions["n"] >= 15].sort_values("pixels")
    screens = df["screen_size"].value_counts()
    brands = sorted(b for b in df["brand"].unique() if b != "Other") + ["Other"]

    return {
        "pipeline": best_pipeline,
        "model_name": best_name,
        "n_rows": len(df),
        "test_mae": float(results.loc[best_name, "MAE ($)"]),
        "test_r2": float(results.loc[best_name, "R2"]),
        "low_ratio": float(low_ratio),
        "high_ratio": float(high_ratio),
        "processor_info": {
            r.processor: (r.cpu_brand, r.cpu_tier, r.cpu_gen) for r in proc.itertuples()},
        "options": {
            "brands": brands,
            "processors": list(proc["processor"]),
            "ram_gb": sorted(int(v) for v in df["ram_gb"].unique()),
            "storage_gb": sorted(int(v) for v in df["storage_gb"].dropna().unique()),
            "screen_size": sorted(float(s) for s in screens[screens >= 10].index),
            "gpu_types": ["Integrated", "Dedicated", "Not sure"],
            "resolutions": {label: float(p) for label, p in resolutions["pixels"].items()},
            "conditions": CONDITIONS,
        },
        "price_range": (float(df["price"].min()), float(df["price"].max())),
    }


def main() -> None:
    df = clean_ebay(load_raw())
    print(f"\nRows used: {len(df)}\n")

    X_train, X_test, y_train, y_test = split_data(df)
    results, fitted = compare_models(make_models(), X_train, X_test, y_train, y_test)
    print(results.to_string())

    best_name = results.drop(index="Baseline (average price)")["CV error (log scale)"].idxmin()
    print(f"\nBest model: {best_name}")

    bundle = build_bundle(df, make_models()[best_name], results, best_name)
    print(f"Likely range = estimate x {bundle['low_ratio']:.2f} to x {bundle['high_ratio']:.2f}")

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, MODEL_PATH)
    results.to_csv(REPORT_PATH)
    print(f"Saved {MODEL_PATH} and {REPORT_PATH}")


if __name__ == "__main__":
    main()
