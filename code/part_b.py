import sys
sys.path.insert(0, ".")

import os
import pandas as pd
from helpers import load_csv, drop_exact_duplicates, count_distinct, fmt, welch_test

CLUSTER_MAP = {
    "andheri": "Andheri",
    "andheri w": "Andheri",
    "powai": "Powai",
    "thane": "Thane",
    "koramangala": "Koramangala",
    "kormangala": "Koramangala",
    "whitefield": "Whitefield",
    "white field": "Whitefield",
    "hsr": "HSR Layout",
    "hsr layout": "HSR Layout",
}


def standardize_cluster(val):
    if pd.isna(val):
        return val
    key = " ".join(str(val).strip().lower().split())
    return CLUSTER_MAP.get(key, str(val).strip())


def standardize_category(val):
    if pd.isna(val):
        return val
    text = " ".join(str(val).strip().lower().split())
    text = text.replace(" and ", " & ")
    return text.title()


def extract_hour(ts):
    return int(str(ts)[11:13])


def assign_band(hour):
    if 6 <= hour <= 10:
        return "Morning"
    if 11 <= hour <= 14:
        return "Lunch"
    if 15 <= hour <= 18:
        return "Afternoon"
    if 19 <= hour <= 22:
        return "Evening"
    return "Other"


def get_clean_orders():
    df = load_csv("data/orders_raw.csv")
    df = drop_exact_duplicates(df)

    valid_delivery = df.loc[df["delivery_min"].notna() & (df["delivery_min"] <= 90), "delivery_min"]
    valid_distance = df.loc[df["distance_km"].notna() & (df["distance_km"] <= 10), "distance_km"]
    valid_time_median = float(valid_delivery.median())
    valid_distance_median = float(valid_distance.median())

    df["cluster"] = df["cluster"].map(standardize_cluster)
    df["category"] = df["category"].map(standardize_category)

    df.loc[df["delivery_min"] > 90, "delivery_min"] = valid_time_median
    df.loc[df["distance_km"] > 10, "distance_km"] = valid_distance_median

    df_clean = df.dropna(subset=["delivery_min"]).copy()

    df_clean["order_date"] = pd.to_datetime(df_clean["order_ts"]).dt.normalize()
    df_clean["order_hour"] = df_clean["order_ts"].map(extract_hour)
    df_clean["band"] = df_clean["order_hour"].map(assign_band)
    df_clean["on_time"] = (df_clean["delivery_min"] <= 10).astype(int)
    df_clean["on_time_strict"] = (df_clean["delivery_min"] < 10).astype(int)
    df_clean["fruits_veg"] = (df_clean["category"] == "Fruits & Vegetables").astype(int)
    df_clean["evening_peak"] = (df_clean["band"] == "Evening").astype(int)
    df_clean["cell"] = df_clean["cluster"] + " | " + df_clean["band"]

    return df_clean


def summarize_by_key(df, key_col):
    orders = df.groupby(key_col)["order_id"].count()
    on_time_pct = df.groupby(key_col)["on_time"].mean() * 100.0
    mean_delivery_min = df.groupby(key_col)["delivery_min"].mean()

    table = pd.DataFrame(
        {
            "orders": orders,
            "on_time_pct": on_time_pct,
            "mean_delivery_min": mean_delivery_min,
        }
    )
    table["orders"] = table["orders"].astype(int)
    return table.sort_values(by="on_time_pct", ascending=True)


def run_part_b():
    os.makedirs("outputs", exist_ok=True)
    df_clean = get_clean_orders()

    # --------------------------------------------------
    # B.1 Where the promise breaks
    # --------------------------------------------------

    # 1. Cell table (keep cells with >= 150 orders, sorted by on_time_pct ascending)
    cell_all = summarize_by_key(df_clean, "cell")
    cell_table = cell_all[cell_all["orders"] >= 150].copy()
    cell_table.to_csv("outputs/part_b_cell_table.csv", index_label="cell", float_format="%.4f")

    # 2. Band, category, and cluster tables
    band_table = summarize_by_key(df_clean, "band")
    band_table.to_csv("outputs/part_b_band_table.csv", index_label="band", float_format="%.4f")

    category_table = summarize_by_key(df_clean, "category")
    category_table.to_csv("outputs/part_b_category_table.csv", index_label="category", float_format="%.4f")

    cluster_table = summarize_by_key(df_clean, "cluster")
    cluster_table.to_csv("outputs/part_b_cluster_table.csv", index_label="cluster", float_format="%.4f")

    # Top 3 bottleneck cells + 4th lowest
    top3_cells = list(cell_table.index[:3])
    fourth_cell = cell_table.index[3]
    bottleneck_orders = int(df_clean["cell"].isin(top3_cells).sum())
    
    # --------------------------------------------------
    # B.2 Are the patterns real?
    # --------------------------------------------------
    
    # Welch tests
    other_delivery = df_clean.loc[~df_clean["cell"].isin(top3_cells), "delivery_min"]
    bottleneck_delivery = df_clean.loc[df_clean["cell"].isin(top3_cells), "delivery_min"]
    t1_mean_a, t1_mean_b, t1_t, t1_df, t1_p = welch_test(other_delivery, bottleneck_delivery)
    t1_reject = t1_p < 0.05

    thane_delivery = df_clean.loc[df_clean["cluster"] == "Thane", "delivery_min"]
    powai_delivery = df_clean.loc[df_clean["cluster"] == "Powai", "delivery_min"]
    t2_mean_a, t2_mean_b, t2_t, t2_df, t2_p = welch_test(thane_delivery, powai_delivery)
    t2_reject = t2_p < 0.05

    results = [
        ("cells_with_150_or_more", int(len(cell_table))),
        ("bottleneck_1", top3_cells[0]),
        ("bottleneck_1_on_time_pct", float(cell_table.loc[top3_cells[0], "on_time_pct"])),
        ("bottleneck_2", top3_cells[1]),
        ("bottleneck_2_on_time_pct", float(cell_table.loc[top3_cells[1], "on_time_pct"])),
        ("bottleneck_3", top3_cells[2]),
        ("bottleneck_3_on_time_pct", float(cell_table.loc[top3_cells[2], "on_time_pct"])),
        ("fourth_lowest_cell", fourth_cell),
        ("fourth_lowest_on_time_pct", float(cell_table.loc[fourth_cell, "on_time_pct"])),
        ("lowest_band", band_table.index[0]),
        ("lowest_band_on_time_pct", float(band_table.iloc[0]["on_time_pct"])),
        ("lowest_category", category_table.index[0]),
        ("lowest_category_on_time_pct", float(category_table.iloc[0]["on_time_pct"])),
        ("lowest_cluster", cluster_table.index[0]),
        ("lowest_cluster_on_time_pct", float(cluster_table.iloc[0]["on_time_pct"])),
        ("bottleneck_orders", bottleneck_orders),
        ("test1_mean_a", float(t1_mean_a)),
        ("test1_mean_b", float(t1_mean_b)),
        ("test1_t", float(t1_t)),
        ("test1_df", float(t1_df)),
        ("test1_p_one_tail", float(t1_p)),
        ("test1_reject_h0", t1_reject),
        ("test2_mean_a", float(t2_mean_a)),
        ("test2_mean_b", float(t2_mean_b)),
        ("test2_t", float(t2_t)),
        ("test2_df", float(t2_df)),
        ("test2_p_one_tail", float(t2_p)),
        ("test2_reject_h0", t2_reject),
    ]

    with open("outputs/part_b_results.txt", "w", encoding="utf-8") as f:
        for key, val in results:
            f.write(f"{key} = {fmt(val)}\n")


if __name__ == "__main__":
    run_part_b()