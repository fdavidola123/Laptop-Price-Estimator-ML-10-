"""The 'backend': load the saved model and estimate a price in US dollars.

The Streamlit app imports this file. You can also run it on its own:
    python src/ebay_predict.py
"""
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", message="X does not have valid feature names")

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "ebay_model.joblib"


def load_bundle(path: Path = MODEL_PATH) -> dict:
    return joblib.load(path)


def predict_price(bundle: dict, details: dict) -> dict:
    """details needs: brand, processor, ram_gb, storage_gb, screen_size,
    gpu_type, resolution, condition. Returns the estimate and a likely range."""
    cpu_brand, cpu_tier, cpu_gen = bundle["processor_info"][details["processor"]]
    brand = details["brand"] if details["brand"] in bundle["options"]["brands"] else "Other"
    gpu = details["gpu_type"] if details["gpu_type"] != "Not sure" else "Unknown"
    pixels = bundle["options"]["resolutions"].get(details["resolution"], np.nan)

    row = pd.DataFrame([{
        "cpu_tier": cpu_tier, "cpu_gen": cpu_gen, "ram_gb": details["ram_gb"],
        "storage_gb": details["storage_gb"], "screen_size": details["screen_size"],
        "resolution_pixels": pixels, "brand": brand, "processor": details["processor"],
        "cpu_brand": cpu_brand, "gpu_type": gpu, "condition": details["condition"],
    }])
    estimate = float(np.expm1(bundle["pipeline"].predict(row)[0]))
    return {
        "estimate": estimate,
        "low": estimate * bundle["low_ratio"],
        "high": estimate * bundle["high_ratio"],
    }


if __name__ == "__main__":
    bundle = load_bundle()
    laptop = {
        "brand": "Dell", "processor": "Intel Core i5 11th Gen.", "ram_gb": 16,
        "storage_gb": 512, "screen_size": 14.0, "gpu_type": "Integrated",
        "resolution": "1920 x 1080", "condition": "Very Good - Refurbished",
    }
    result = predict_price(bundle, laptop)
    print(f"Estimated price: ${result['estimate']:,.0f}  "
          f"(likely ${result['low']:,.0f} to ${result['high']:,.0f})")
