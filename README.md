# Laptop-Price-Estimator-ML-10-
Checks prices of used laptops 💻

Link to app: https://9hzt2v3bqmagqb3og25nka.streamlit.app/


# LapyPrice: Used Laptop Price Estimator 💻

LapyPrice turns a laptop's specifications and condition into a fair price estimate in US dollars. It is a supervised machine learning regression project trained on eBay laptop listings, with a Streamlit web app on top.

> **Your laptop has value. Let's find it.**

---

## Table of Contents
1. [The Problem](#the-problem)
2. [Objectives](#objectives)
3. [The Data](#the-data)
4. [How the Code Works](#how-the-code-works)
5. [Exploratory Data Analysis](#exploratory-data-analysis)
6. [Modeling and Results](#modeling-and-results)
7. [Saving the Model and Predicting](#saving-the-model-and-predicting)
8. [The Web App](#the-web-app)
9. [Project Structure](#project-structure)
10. [Run It Locally](#run-it-locally)
11. [Limitations and Next Steps](#limitations-and-next-steps)

---

## The Problem
Used laptop prices are inconsistent. Sellers often guess, and buyers cannot tell whether a price is fair. Laptops with similar specs can be listed at very different prices, which leads to overpricing, underpricing, long haggling and a higher risk of scams.

LapyPrice gives a quick, data-based estimate of what a used laptop is worth.

**Why it matters**
- Buyers get a price to compare against.
- Sellers can price quickly and fairly.
- Marketplaces get consistent valuations.
- The second-hand market becomes more trustworthy.

## Objectives
- Clean and explore the data.
- Find what drives price.
- Train and compare several models.
- Score them with MAE, RMSE and R².
- Build a simple tool that returns a price estimate.

## The Data
| Item | Detail |
|---|---|
| Source | eBay laptop listings (`data/raw/ebay_cleaned.csv`) |
| Raw listings | 2,952 |
| After cleaning | **2,824** listings |
| Price range | $100 to $999.99 (median about $499, mean about $525) |
| Target | Listing price in US dollars |
| Inputs | Brand, processor, RAM, storage, screen size, graphics type, resolution, condition |

**Listings by condition (after cleaning):** New 793, Open box 786, Very Good - Refurbished 457, Good - Refurbished 432, Excellent - Refurbished 356.

**Brands:** Dell (1,044), Lenovo (611), HP (564), Microsoft (184), Asus (124), Acer (98), MSI (62), Samsung (60), LG (35). Rare brands are grouped as "Other".

### Cleaning steps (`clean_ebay()` in `src/ebay_data.py`)
| Step | Rows left |
|---|---|
| Start | 2,952 |
| Remove prices under $100 (empty boxes, broken units) | 2,908 |
| Remove junk wording ("for parts", "empty box", "not working", "as is", ...) | 2,906 |
| Remove rows missing RAM, processor, screen size or condition | 2,903 |
| Remove repeat listings (same laptop, same price) | 2,824 |

Other cleaning:
- **RAM** is read from the RAM column, or from the listing title when the column is unusable.
- **Storage** is read from the listing title, because the dataset has no storage column. Values snap to standard sizes (64, 128, 256, 512, 1024, 2048 GB).
- **Processor** is split into brand (Intel or AMD), tier (i3, i5, i7...) and generation.
- **Resolution** is turned into a pixel count.
- **Graphics** is grouped as Integrated, Dedicated or Unknown.

## How the Code Works
```
1 Clean  →  2 Split  →  3 Train  →  4 Pick  →  5 Save  →  6 App
Fix messy   80% learn,  Four models  Lowest     One .joblib  User gets
listings    20% test    compete      error wins file         a price
```
Everything is explained step by step in `notebooks/ebay_price_estimator.ipynb`. The same code lives in `src/`, so the model trained in the notebook works in the web app.

**Features the model uses**
- **6 numeric:** processor tier, processor generation, RAM, storage, screen size, resolution pixels.
- **5 categorical:** brand, processor, CPU brand, graphics type, condition (turned into 0/1 columns with one-hot encoding).
- Missing numbers are filled with the median.
- The model learns the **log of the price**, because prices are skewed. Predictions are converted back to dollars.
- The data is split **80% for training and 20% held back** as a final exam.

## Exploratory Data Analysis
Charts are saved in the `charts/` folder.

**Price distribution.** Most listings sit between roughly $250 and $500, and the number of listings gradually falls toward $1,000.

![Distribution of laptop prices](charts/cleaned/08_price_distribution.png)

**Correlation heatmap.** Processor generation has the strongest link with price (0.50). Storage (0.24), RAM (0.16) and screen size (0.16) matter less on their own. RAM and storage are correlated with each other (0.58).

![Correlation heatmap](charts/10_correlation_heatmap.png)

Median price also rises with condition: Good - Refurbished is about $308, Very Good - Refurbished about $350, Excellent - Refurbished about $550, Open box about $572 and New about $589.

## Modeling and Results
This is a supervised regression problem: the model is shown past listings with their real prices and learns how specs and condition relate to price. Four models compete:

- **Baseline:** always guesses the average price. This is the score to beat.
- **Linear Regression:** a simple straight-line relationship.
- **Random Forest:** many decision trees voting together.
- **LightGBM:** trees built one after another, each fixing the last one's mistakes.

Each model takes 5 "practice exams" (5-fold cross-validation) on the training data, then one final exam on the held-back test data. The best model is the one with the lowest cross-validation error.

| Model | MAE ($) | RMSE ($) | R² | CV error (log scale) |
|---|---|---|---|---|
| Baseline (average price) | 198.99 | 240.36 | -0.046 | 0.400 |
| Linear Regression | 129.68 | 174.92 | 0.446 | 0.246 |
| Random Forest | 119.72 | 168.90 | 0.483 | 0.231 |
| **LightGBM (winner)** | **119.25** | **166.90** | **0.495** | **0.223** |

- **MAE** is the average miss in dollars.
- **RMSE** is similar but punishes big misses more.
- **R²** is the share of price variation explained (1.0 is perfect).

LightGBM wins on every score and cuts the average error by about 40% compared with the baseline. The full table is in `reports/ebay_model_comparison.csv`.

## Saving the Model and Predicting
- **The bundle:** one file, `models/ebay_model.joblib`, holds the trained LightGBM model, the dropdown options and the price range.
- **`predict_price()`** (in `src/ebay_predict.py`) takes a laptop's details, looks up its processor info and returns an estimate.
- **Likely range:** the estimate × 0.72 to × 1.44. These ratios come from how far real prices were from the model's guesses on unseen data (10th to 90th percentile), so the range covers about 80% of similar listings. For example, a $500 estimate shows a likely range of about $360 to $720.

```python
from ebay_predict import load_bundle, predict_price

bundle = load_bundle()
result = predict_price(bundle, {
    "brand": "Dell", "processor": "Intel Core i5 11th Gen.", "ram_gb": 16,
    "storage_gb": 512, "screen_size": 14.0, "gpu_type": "Integrated",
    "resolution": "1920 x 1080", "condition": "Very Good - Refurbished",
})
print(result)  # {'estimate': ..., 'low': ..., 'high': ...}
```

## The Web App
The app is built with **Streamlit**.

1. **Enter details:** dropdowns for brand, processor, RAM, storage, screen size, graphics, resolution and condition.
2. **Analyse:** `app.py` calls `predict_price()` with the saved model.
3. **Get price:** the app shows the estimate and a likely range in US dollars.

Design notes:
- The model loads once and is cached, so the app stays fast.
- Dropdown choices come from the bundle, so users can only pick values the model knows.
- A note under the result states the data source and the typical error (about $119).
- The page has a responsive navbar (desktop and mobile), a hero section, a "Three Simple Steps" section, the estimate form and a footer.
- If the model file is missing, the app shows a message telling you to run `python src/train_ebay.py`.

## Project Structure
```
├── app/
│   └── app.py                    # Streamlit web app
├── assets/                       # Hero image for the app
├── charts/                       # EDA charts
├── data/raw/ebay_cleaned.csv     # eBay listings
├── models/ebay_model.joblib      # Trained model bundle
├── notebooks/
│   └── ebay_price_estimator.ipynb  # Step-by-step walkthrough (Colab)
├── reports/ebay_model_comparison.csv
├── src/
│   ├── ebay_data.py              # Load and clean the data
│   ├── train_ebay.py             # Train, compare and save the best model
│   └── ebay_predict.py           # Load the model and estimate a price
├── requirements.txt
└── README.md
```

## Run It Locally
```bash
git clone https://github.com/fdavidola123/Laptop-Price-Estimator-ML-10-.git
cd Laptop-Price-Estimator-ML-10-

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/train_ebay.py           # optional: retrain and recreate the model
streamlit run app/app.py           # start the app at http://localhost:8501
```

**Tech stack:** Python, pandas, NumPy, scikit-learn, LightGBM, joblib, Matplotlib, Seaborn, Streamlit.

## Limitations and Next Steps
- **Moderate accuracy.** R² is about 0.5. Specs alone cannot capture seller reputation, photos or the exact model.
- **Limited price band.** The model is trained on $100 to $999.99 listings, so very cheap or premium laptops are less reliable.
- **Asking prices.** eBay prices are what sellers ask, not always what buyers pay.
- **Next steps:** add more features (age, battery health), collect more data, and try local naira data.

---

*LapyPrice is a machine learning project. Estimates are guides, not guaranteed values.*

<img width="1430" height="677" alt="Screenshot 2026-11-30 at 9 58 59 PM" src="https://github.com/user-attachments/assets/5ac7a57d-a3ea-4ba8-8b68-8c85de279024" />
<img width="1434" height="627" alt="Screenshot 2026-11-30 at 9 59 43 PM" src="https://github.com/user-attachments/assets/339bc5e5-f838-48bd-bef2-84c451111c7a" />
<img width="1440" height="751" alt="Screenshot 2026-11-30 at 10 00 16 PM" src="https://github.com/user-attachments/assets/6de17197-d31e-4a4c-a396-d3111d4d4035" />
<img width="1440" height="900" alt="Screenshot 2026-11-30 at 10 00 59 PM" src="https://github.com/user-attachments/assets/b32e0911-a3ad-47a1-ac8c-3067764f1f27" />
<img width="1433" height="734" alt="Screenshot 2026-11-30 at 10 01 20 PM" src="https://github.com/user-attachments/assets/05dab866-a75d-41be-9c50-9528b838e18f" />
<img width="1436" height="754" alt="Screenshot 2026-11-30 at 10 02 05 PM" src="https://github.com/user-attachments/assets/af4c8455-ece1-4972-b47e-29341e914d6d" />
