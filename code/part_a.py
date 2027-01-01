import sys
sys.path.insert(0, ".")

# Import custom helper functions from helpers.py and load the raw dataset
from helpers import *
df = load_csv("data/orders_raw.csv")


from pathlib import Path
def make_fingerprint():
    """Count the rows and add up the columns named in the brief."""
    df = load_csv("data/orders_raw.csv")
    return [
        f"orders_raw.csv rows = {len(df)}",
        f"sum of items = {df['items'].sum()}",
        f"sum of store_id = {df['store_id'].sum()}",
    ]
if __name__ == "__main__":
    lines = make_fingerprint()
    with open("outputs/fingerprint.txt", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


# Ensures that the outputs directory exists
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# 1. Remove exact duplicate rows and log the row counts
raw_rows = len(df)
deduped = drop_exact_duplicates(df).copy()
duplicate_rows = raw_rows - len(deduped)
rows_after_dedupe = len(deduped)
print(f"orders_raw.csv rows: {raw_rows}, duplicate rows: {duplicate_rows}, rows after deduplication: {rows_after_dedupe}")


# 2. Check for missing values, impossible outliers, and spelling variations before cleaning
blank_delivery_min = deduped["delivery_min"].isna().sum()
impossible_delivery = (deduped["delivery_min"] > 90).sum()
impossible_distance = (deduped["distance_km"] > 10).sum()
distinct_cluster_spellings_before = count_distinct(deduped["cluster"])
distinct_category_spellings_before = count_distinct(deduped["category"])
print(f"Blank delivery_min: {blank_delivery_min}\nimpossible delivery_min (>90): {impossible_delivery}\nimpossible distance_km (>10): {impossible_distance}\ndistinct cluster spellings before standardisation: {distinct_cluster_spellings_before}\ndistinct category spellings before standardisation: {distinct_category_spellings_before}")


# 3. Standardise inconsistent cluster and category names
def standardise_cluster(name):
    """Standardise cluster names to a canonical spelling."""
    cluster_mapping = {
    'andheri': 'Andheri',
    'andheri w': 'Andheri',
    'powai': 'Powai',
    'thane': 'Thane',
    'koramangala': 'Koramangala',
    'kormangala': 'Koramangala',
    'white field': 'Whitefield',
    'whitefield': 'Whitefield',
    'hsr': 'HSR Layout',
    'hsr layout': 'HSR Layout',
    }
    if pd.isna(name):
        return name
    cleaned_name = str(name).strip().lower()
    return cluster_mapping.get(cleaned_name, cleaned_name)
deduped['cluster'] = deduped['cluster'].map(standardise_cluster)
distinct_cluster_after = count_distinct(deduped["cluster"])

def standardise_category(cat):
    if pd.isna(cat):
        return cat
    cleaned_category = str(cat).strip().lower().replace(" and ", " & ")
    return cleaned_category.title()
deduped['category'] = deduped['category'].map(standardise_category)
distinct_category_after = count_distinct(deduped["category"])


# 4. Replace impossible outliers with the median of valid values
valid_time_median = deduped.loc[deduped["delivery_min"] <= 90, "delivery_min"].median()
valid_distance_median = deduped.loc[deduped["distance_km"] <= 10, "distance_km"].median()
deduped.loc[deduped["delivery_min"] > 90, "delivery_min"] = valid_time_median
deduped.loc[deduped["distance_km"] > 10, "distance_km"] = valid_distance_median


# 5. Drop rows with blank delivery times
deduped = deduped.dropna()
rows_clean = len(deduped)


# 6. Derived columns

# Convert order timestamp into date
deduped["order_date"] = pd.to_datetime(deduped["order_ts"]).dt.normalize()

# Extract order hour
def extract_hour(ts):
    return int(ts[11:13])
deduped["order_hour"] = deduped["order_ts"].map(extract_hour)

# Time bands
def assign_band(hour):
    if 6 <= hour <= 10:
        return "Morning"
    elif 11 <= hour <= 14:
        return "Lunch"
    elif 15 <= hour <= 18:
        return "Afternoon"
    elif 19 <= hour <= 22:
        return "Evening"
deduped["band"] = deduped["order_hour"].map(assign_band)

# On-time indicators
deduped["on_time"] = (deduped["delivery_min"] <= 10).astype(int)
deduped["on_time_strict"] = (deduped["delivery_min"] < 10).astype(int)

# Category indicator
deduped["fruits_veg"] = (
    deduped["category"] == "Fruits & Vegetables"
).astype(int)

# Evening peak indicator
deduped["evening_peak"] = (
    deduped["band"] == "Evening"
).astype(int)


results = {
    "raw_rows": raw_rows,
    "duplicate_rows": duplicate_rows,
    "rows_after_dedupe": rows_after_dedupe,
    "blank_delivery_min": blank_delivery_min,
    "impossible_delivery": impossible_delivery,
    "impossible_distance": impossible_distance,
    "distinct_cluster_spellings_before": distinct_cluster_spellings_before,
    "distinct_category_spellings_before": distinct_category_spellings_before,
    "distinct_cluster_after": distinct_cluster_after,
    "distinct_category_after": distinct_category_after,
    "median_valid_delivery": valid_time_median,
    "median_valid_distance": valid_distance_median,
    "rows_clean": rows_clean,
    "distinct_order_dates": int(count_distinct(deduped["order_date"])),
    "orders_mumbai": int((deduped["city"] == "Mumbai").sum()),
    "orders_bengaluru": int((deduped["city"] == "Bengaluru").sum()),
    "on_time_pct": ((deduped["on_time"].mean() * 100)),
    "on_time_pct_strict": ((deduped["on_time_strict"].mean() * 100)),
    "mean_delivery_min": (deduped["delivery_min"].mean()),
    "median_delivery_min": (deduped["delivery_min"].median()),
    "fruits_veg_orders": int(deduped["fruits_veg"].sum()),
    "evening_peak_orders": int(deduped["evening_peak"].sum())
}

output_file = OUTPUT_DIR / "part_a_results.txt"

with open("outputs/part_a_results.txt", "w") as f:
    for key, value in results.items():
        f.write(f"{key} = {fmt(value)}\n")

print(f"Results saved to: {output_file}")

EXPECTED = [
    "orders_raw.csv rows = 9060",
    "sum of items = 37016",
    "sum of store_id = 59229",
]

with open("outputs/fingerprint.txt") as f:
    mine = f.read().splitlines()

if mine == EXPECTED:
    print("MATCH: your data is correct. You can start Part A.")
else:
    print("NO MATCH: run Steps 3 and 4 again without changing the code.")