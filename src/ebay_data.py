"""Load and clean the eBay laptop listings (prices are in US dollars).

Used by train_ebay.py. You can also run it on its own:
    python src/ebay_data.py
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

RAW_PATH = Path("data/raw/ebay_cleaned.csv")

VALID_RAM = {4, 8, 12, 16, 20, 24, 32, 40, 48, 64}
STORAGE_SIZES = [64, 128, 256, 512, 1024, 2048]
CONDITIONS = [
    "New", "Open box", "Excellent - Refurbished",
    "Very Good - Refurbished", "Good - Refurbished",
]
# Listings that are not a normal working laptop
JUNK_WORDS = (
    r"empty box|for parts|parts only|not working|read description|broken|"
    r"cracked|untested|\bas[- ]is\b|\bno (?:ssd|hdd|ram|storage|hard drive)\b"
)


def load_raw(path: Path = RAW_PATH) -> pd.DataFrame:
    """Read the CSV. Never edit the raw file itself."""
    return pd.read_csv(path)


def parse_ram(ram_value, description: str) -> float:
    """RAM in GB. Uses the RAM column, or the description if that is unusable."""
    match = re.search(r"\d+", str(ram_value))
    if match and int(match.group()) in VALID_RAM:
        return float(match.group())
    text = str(description).lower()
    found = re.search(r"(\d+)\s*gb\s*(?:ram|ddr\d|memory)|ram\s*[:\-]?\s*(\d+)\s*gb", text)
    if found:
        value = int(found.group(1) or found.group(2))
        if value in VALID_RAM:
            return float(value)
    return np.nan


def parse_storage(description: str) -> float:
    """Storage in GB, read from the listing title (there is no storage column)."""
    text = str(description).lower()

    def to_gb(number, unit):
        return float(number) * (1024 if unit == "tb" else 1)

    value = np.nan
    # 1) a size written next to a storage word: "512GB SSD", "SSD 256GB"
    after = re.search(
        r"(\d+(?:\.\d+)?)\s*(tb|gb)\s*(?:m\.?2\s*)?(?:nvme\s*)?(?:pcie\s*)?"
        r"(?:ssd|hdd|emmc|storage|solid)", text)
    before = re.search(r"(?:ssd|hdd|nvme|storage)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(tb|gb)", text)
    for match in (after, before):
        if match:
            candidate = to_gb(match.group(1), match.group(2))
            if candidate >= 32:
                value = candidate
                break
    # 2) otherwise the biggest size of 120GB or more (RAM is always smaller)
    if np.isnan(value):
        sizes = [to_gb(n, u) for n, u in re.findall(r"(\d+(?:\.\d+)?)\s*(tb|gb)\b", text)]
        sizes = [s for s in sizes if s >= 120]
        if sizes:
            value = max(sizes)
    if np.isnan(value):
        return np.nan
    # snap to the nearest standard size (480 -> 512, 1000 -> 1024, ...)
    return float(min(STORAGE_SIZES, key=lambda s: abs(np.log(s) - np.log(value))))


def processor_info(name: str):
    """Split 'Intel Core i5 11th Gen.' into (brand, tier, generation)."""
    intel = re.match(r"Intel Core i(\d)\s+(\d+)(?:st|nd|rd|th) Gen", name)
    if intel:
        return "Intel", int(intel.group(1)), int(intel.group(2))
    amd = re.match(r"AMD Ryzen (\d)\s+(\d+) Series", name)
    if amd:
        return "AMD", int(amd.group(1)), int(amd.group(2)) // 1000
    return str(name).split()[0], np.nan, np.nan


def parse_resolution(text):
    """'1920x1080' or '1920 x 1080p' -> ('1920 x 1080', pixel count)."""
    match = re.search(r"(\d{3,4})\s*x\s*(\d{3,4})", str(text), re.I)
    if not match:
        return np.nan, np.nan
    w, h = int(match.group(1)), int(match.group(2))
    return f"{w} x {h}", float(w * h)


def graphics_type(text) -> str:
    text = str(text).lower()
    if "dedicated" in text:
        return "Dedicated"
    if any(word in text for word in ["integrated", "intergrated", "uhd", "iris", "on-board"]):
        return "Integrated"
    return "Unknown"


def clean_ebay(raw: pd.DataFrame, min_price: float = 100, verbose: bool = True) -> pd.DataFrame:
    """Return a tidy table with one row per laptop and a 'price' column in dollars."""
    df = raw.copy()
    report = [("start", len(df))]

    # Remove bad prices (zero, or too low to be a real working laptop)
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
    df = df[df["Price"] >= min_price]
    report.append((f"price under ${min_price:,.0f}", len(df)))

    # Remove junk listings (empty boxes, for parts, ...)
    df = df[~df["Product_Description"].str.contains(JUNK_WORDS, case=False, regex=True, na=False)]
    report.append(("junk wording", len(df)))

    # Fix RAM and read storage from the title
    df["ram_gb"] = [parse_ram(r, d) for r, d in zip(df["RAM"], df["Product_Description"])]
    df["storage_gb"] = df["Product_Description"].map(parse_storage)
    df = df.dropna(subset=["ram_gb", "Processor", "Screen_Size", "Condition"])
    report.append(("missing RAM/processor/screen/condition", len(df)))

    # Processor, screen, graphics, resolution
    info = df["Processor"].map(processor_info)
    df["cpu_brand"] = [i[0] for i in info]
    df["cpu_tier"] = [i[1] for i in info]
    df["cpu_gen"] = [i[2] for i in info]
    res = df["Resolution"].map(parse_resolution)
    df["resolution"] = [r[0] for r in res]
    df["resolution_pixels"] = [r[1] for r in res]
    df["gpu_type"] = df["GPU_Type"].map(graphics_type)

    # Brand: tidy spelling, group the rare brands as "Other"
    brand = df["Brand"].astype(str).str.strip().replace({"Dell Inc.": "Dell", "ASUS": "Asus"})
    common = brand.value_counts()
    df["brand"] = brand.where(brand.map(common) >= 20, "Other")

    df = df.rename(columns={
        "Processor": "processor", "Screen_Size": "screen_size",
        "Condition": "condition", "Price": "price",
    })
    df = df[df["condition"].isin(CONDITIONS)]

    cols = ["brand", "processor", "cpu_brand", "cpu_tier", "cpu_gen", "ram_gb",
            "storage_gb", "screen_size", "gpu_type", "resolution",
            "resolution_pixels", "condition", "price"]
    df = df[cols]

    # Remove repeat listings (same laptop, same price) so the test set stays honest
    df = df.drop_duplicates()
    report.append(("repeat listings", len(df)))

    if verbose:
        print("Rows left after each cleaning step:")
        for step, n in report:
            print(f"  {step:<42} {n}")
    return df.reset_index(drop=True)


if __name__ == "__main__":
    data = clean_ebay(load_raw())
    print(data.shape)
    print(data.isna().sum()[data.isna().sum() > 0])
    print(data.head())
