import sys
sys.path.insert(0, ".")


import os
import numpy as np
import pandas as pd
from helpers import *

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

    # Valid medians before any replacement
    valid_delivery = df.loc[df["delivery_min"].notna() & (df["delivery_min"] <= 90), "delivery_min"]
    valid_distance = df.loc[df["distance_km"].notna() & (df["distance_km"] <= 10), "distance_km"]
    valid_time_median = float(valid_delivery.median())
    valid_distance_median = float(valid_distance.median())

    # Standardise text
    df["cluster"] = df["cluster"].map(standardize_cluster)
    df["category"] = df["category"].map(standardize_category)

    # Replace impossible values
    df.loc[df["delivery_min"] > 90, "delivery_min"] = valid_time_median
    df.loc[df["distance_km"] > 10, "distance_km"] = valid_distance_median

    # Drop blank delivery_min rows
    df_clean = df.dropna(subset=["delivery_min"]).copy()

    # Create order_date
    df["order_date"] = pd.to_datetime(
        df["order_ts"]
    ).dt.normalize()

    # Derived columns
    df_clean["order_hour"] = df_clean["order_ts"].map(extract_hour)
    df_clean["band"] = df_clean["order_hour"].map(assign_band)
    df["on_time"] = (df["delivery_min"] <= 10).astype(int)
    df["on_time_strict"] = (df["delivery_min"] < 10).astype(int)
    df_clean["fruits_veg"] = (df_clean["category"] == "Fruits & Vegetables").astype(int)
    df_clean["evening_peak"] = (df_clean["band"] == "Evening").astype(int)
    return df_clean

def main():

    os.makedirs("outputs", exist_ok=True)

    df = get_clean_orders()

# --------------------------------------------------
# C.1 CHECK CORRELATION BETWEEN PREDICTORS
# --------------------------------------------------

    predictors = [
            "items",
            "distance_km",
            "evening_peak",
            "fruits_veg",
            "riders_per_open_order"
        ]
    correlation_table = df[predictors].corr()

    corr_riders_evening_peak = correlation_table.loc[
            "riders_per_open_order",
            "evening_peak"
        ]

    corr_items_distance = correlation_table.loc[
            "items",
            "distance_km"
        ]

    # --------------------------------------------------
    # C.1 FIT THE FULL REGRESSION MODEL
    # --------------------------------------------------

    full_model_table, full_model_r2, full_model_n = ols_report(
    df[predictors],
    df["delivery_min"]
)

    full_model_coef_evening_peak = full_model_table.loc[
        "evening_peak",
        "coef"
        ]

    full_model_coef_riders = full_model_table.loc[
        "riders_per_open_order",
        "coef"
        ]

    # --------------------------------------------------
    # C.1 FIT THE FINAL REGRESSION MODEL
    # --------------------------------------------------

    final_predictors = [
        "items",
        "distance_km",
        "evening_peak",
        "fruits_veg"
        ]

    regression_table, model_r2, model_n = ols_report(
        df[final_predictors],
        df["delivery_min"]
        )

    # Save regression table
    regression_table.to_csv(
        "outputs/part_c_regression.csv",
        index_label="term",
        float_format="%.4f"
        )

    # --------------------------------------------------
    # C.2 CALCULATE THE THREE FIXES
    # --------------------------------------------------

    coef_evening_peak = regression_table.loc[
        "evening_peak",
        "coef"
    ]

    coef_fruits_veg = regression_table.loc[
        "fruits_veg",
        "coef"
    ]

    coef_distance_km = regression_table.loc[
        "distance_km",
        "coef"
    ]

    evening_peak_orders = df["evening_peak"].sum()

    fruits_veg_orders = df["fruits_veg"].sum()

    # Fix 1: Evening peak capacity
    evening_peak_capacity = (
        coef_evening_peak * evening_peak_orders
    )

    # Fix 2: Fruits and vegetables picking
    fruits_veg_picking = (
        coef_fruits_veg * fruits_veg_orders
    )

    # Fix 3: Shorter delivery radius
    shorter_radius_0_5km = (
        coef_distance_km * 0.5 * model_n
    )

    # Store all three fixes
    fixes = {
        "evening_peak_capacity": evening_peak_capacity,
        "fruits_veg_picking": fruits_veg_picking,
        "shorter_radius_0_5km": shorter_radius_0_5km
    }

    # Rank fixes from largest minutes saved to smallest
    ranked_fixes = sorted(
        fixes.items(),
        key=lambda item: item[1],
        reverse=True
    )

    # --------------------------------------------------
    # C.2 CALCULATE PREDICTIONS AND RESIDUALS
    # --------------------------------------------------

    intercept = regression_table.loc[
        "intercept",
        "coef"
    ]

    coef_items = regression_table.loc[
        "items",
        "coef"
    ]

    coef_distance = regression_table.loc[
        "distance_km",
        "coef"
    ]

    coef_evening = regression_table.loc[
        "evening_peak",
        "coef"
    ]

    coef_fruits = regression_table.loc[
        "fruits_veg",
        "coef"
    ]

    # Calculate predicted delivery time for each order
    def calculate_prediction(row):

        prediction = (
            intercept
            + coef_items * row["items"]
            + coef_distance * row["distance_km"]
            + coef_evening * row["evening_peak"]
            + coef_fruits * row["fruits_veg"]
        )

        return prediction

    df["prediction"] = df.apply(
        calculate_prediction,
        axis=1
    )

    # Calculate residual
    df["residual"] = (
        df["delivery_min"] - df["prediction"]
    )

    # Calculate mean residual for each cluster
    residual_by_cluster = df.groupby(
        "cluster"
    )["residual"].mean()

    # Sort residuals in descending order
    residual_by_cluster = residual_by_cluster.sort_values(
        ascending=False
    )

    # Save residual table
    residual_by_cluster.to_csv(
        "outputs/part_c_residual_by_cluster.csv",
        index_label="cluster",
        float_format="%.4f"
    )

    # Clusters with mean residual above +0.5
    flagged_clusters = sorted(
        residual_by_cluster[
            residual_by_cluster > 0.5
        ].index.tolist()
    )

    if len(flagged_clusters) == 0:
        clusters_flagged_residual_gt_0_5 = "none"
    else:
        clusters_flagged_residual_gt_0_5 = "; ".join(flagged_clusters)

    # Cluster with the highest mean residual
    top_residual_cluster = residual_by_cluster.index[0]
    top_residual_cluster_mean = residual_by_cluster.iloc[0]

    # --------------------------------------------------
    # STEP 3: RESULTS
    # --------------------------------------------------

    results = {
        "corr_riders_evening_peak": corr_riders_evening_peak,
        "corr_items_distance": corr_items_distance,
        "full_model_r2": full_model_r2,
        "full_model_coef_evening_peak": full_model_coef_evening_peak,
        "full_model_coef_riders": full_model_coef_riders,
        "model_n": int(model_n),
        "model_r2": model_r2,
        "coef_intercept": regression_table.loc["intercept", "coef"],
        "p_intercept": regression_table.loc["intercept", "p_value"],
        "coef_items": regression_table.loc["items", "coef"],
        "p_items": regression_table.loc["items", "p_value"],
        "coef_distance_km": regression_table.loc["distance_km", "coef"],
        "p_distance_km": regression_table.loc["distance_km", "p_value"],
        "coef_evening_peak": regression_table.loc["evening_peak", "coef"],
        "p_evening_peak": regression_table.loc["evening_peak", "p_value"],
        "coef_fruits_veg": regression_table.loc["fruits_veg", "coef"],
        "p_fruits_veg": regression_table.loc["fruits_veg", "p_value"],
        "fix_rank_1": ranked_fixes[0][0],
        "fix_rank_1_minutes_saved": ranked_fixes[0][1],
        "fix_rank_2": ranked_fixes[1][0],
        "fix_rank_2_minutes_saved": ranked_fixes[1][1],
        "fix_rank_3": ranked_fixes[2][0],
        "fix_rank_3_minutes_saved": ranked_fixes[2][1],
        "clusters_flagged_residual_gt_0_5": clusters_flagged_residual_gt_0_5,
        "top_residual_cluster": top_residual_cluster,
        "top_residual_cluster_mean": top_residual_cluster_mean
    }

    with open("outputs/part_c_results.txt", "w") as f:
        for key, value in results.items():
            f.write(
                f"{key} = {fmt(value)}\n"
            )

    print("Part C completed successfully.")
    print("Results saved in outputs/part_c_results.txt")
    print("Regression table saved.")
    print("Residual table saved.")


if __name__ == "__main__":
    main()