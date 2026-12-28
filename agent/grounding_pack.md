# Grounding Pack

## 1. Grounding Data (Verified Facts — Treat as True)

| # | Fact | Exact Value | Source File |
| :--- | :--- | :--- | :--- |
| 1 | Clean orders analyzed (after dropping 60 duplicates and 266 blank `delivery_min` rows from 9,060 raw rows) | `rows_clean = 8734` (`4349` Mumbai, `4385` Bengaluru, `28` distinct dates) | `outputs/part_a_results.txt` |
| 2 | Baseline SLA on-time rate (`delivery_min <= 10`) vs. strict rate (`delivery_min < 10`) | `on_time_pct = 77.9025%` vs. `on_time_pct_strict = 65.0905%` | `outputs/part_a_results.txt` |
| 3 | Overall mean and median delivery time | `mean_delivery_min = 8.7362`, `median_delivery_min = 9.0000` | `outputs/part_a_results.txt` |
| 4 | Order volume in evening peak and `Fruits & Vegetables` | `evening_peak_orders = 2757`, `fruits_veg_orders = 1891` | `outputs/part_a_results.txt` |
| 5 | Top 3 worst cluster × time-band bottleneck cells (of 24 cells with ≥150 orders; 1,323 orders total) | `Andheri \| Evening` (`8.2627%`), `Koramangala \| Evening` (`30.5785%`), `Whitefield \| Lunch` (`51.4986%`); 4th lowest is `Powai \| Evening` (`70.1717%`) | `outputs/part_b_results.txt` |
| 6 | Lowest-performing band, category, and cluster overall | Band: `Evening` (`54.2256%`); Category: `Fruits & Vegetables` (`62.8239%`); Cluster: `Andheri` (`64.9351%`) | `outputs/part_b_results.txt` |
| 7 | Welch's Test 1 (other orders vs. top 3 bottleneck cells, one-tailed $\alpha = 0.05$) | `test1_mean_a = 8.1374` vs. `test1_mean_b = 12.0907`, `test1_t = -52.8482`, `test1_df = 1676.2445`, `test1_p_one_tail = 0.0000`, `test1_reject_h0 = yes` | `outputs/part_b_results.txt` |
| 8 | Welch's Test 2 (control comparison: `Thane` vs. `Powai`, one-tailed $\alpha = 0.05$) | `test2_mean_a = 8.2602` vs. `test2_mean_b = 8.3104`, `test2_t = -0.6139`, `test2_df = 2882.7790`, `test2_p_one_tail = 0.2697`, `test2_reject_h0 = no` | `outputs/part_b_results.txt` |
| 9 | Multicollinearity check (`riders_per_open_order` vs. `evening_peak`) | `corr_riders_evening_peak = -0.9607` (`corr_items_distance = -0.0158`) | `outputs/part_c_results.txt` |
| 10 | Final OLS regression model (`n = 8734`, `riders_per_open_order` dropped) | `model_r2 = 0.6790`; `intercept = 2.4396`, `items = 0.3472`, `distance_km = 2.0674`, `evening_peak = 2.5454`, `fruits_veg = 1.5656` (all `p = 0.0000`) | `outputs/part_c_results.txt` |
| 11 | Estimated minutes saved across 4 weeks by the 3 candidate fixes | 1. `shorter_radius_0_5km` (`9028.5037` min), 2. `evening_peak_capacity` (`7017.7456` min), 3. `fruits_veg_picking` (`2960.5123` min) | `outputs/part_c_results.txt` |
| 12 | Unexplained cluster residual (> +0.5 min threshold) | Flagged cluster: `Andheri` (`top_residual_cluster_mean = +0.9345` min/order) | `outputs/part_c_results.txt` |

## 2. Decision Guidelines

1. **Never rely on a single city- or cluster-level average alone:** Always inspect cluster × time-band cells alongside category breakdowns. For example, `Andheri` averages `64.9351%` on-time overall, which hides `Andheri | Evening` collapsing to `8.2627%`.
2. **Treat statistical significance carefully:**
   - Rejecting $H_0$ in **Test 1** (`p = 0.0000`) still overstates the evidence because the 3 bottleneck cells were picked *after* looking at the data (post-hoc selection bias).
   - Failing to reject $H_0$ in **Test 2** (`Thane` vs. `Powai`, `p = 0.2697`) is **not proof** that the two clusters are equal—only that the 4-week sample lacks evidence that `Thane` is faster.
3. **Never interpret collinear predictors literally:** Because `riders_per_open_order` and `evening_peak` have `r = -0.9607`, the full OLS model assigns a counter-intuitive positive coefficient to `riders_per_open_order` (`+0.2662`). Always use the final model (`model_r2 = 0.6790`) for sizing fixes.
4. **Always account for what the model misses:** The final OLS model explains `67.90%` of variance, leaving **`Andheri`** with an unexplained mean residual of **`+0.9345` min/order**. Recommend investigating `Andheri` on the ground (cause unknown) and validating the top operational fix with a randomised A/B test before full rollout.
5. **Define the SLA boundary explicitly:** Always state whether "within 10 minutes" means `delivery_min <= 10` (`77.9025%`) or `delivery_min < 10` (`65.0905%`).

## 3. Guardrails

1. Do not invent figures, findings or business information.
2. Do not claim that correlation proves causation.
3. Do not treat estimated minutes saved as guaranteed operational improvements.
4. Do not disclose or paste personally identifiable information into a cloud assistant.
5. If a fact is missing from the grounding pack, clearly state that it is unavailable.
6. All AI-generated claims must be checked against the original project outputs before being accepted.