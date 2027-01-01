# Part B Findings — Where the Promise Breaks

## (a) Top Bottleneck Cells (`outputs/part_b_cell_table.csv`)
Across the `24` cluster × time-band cells with at least 150 orders, the three worst-performing bottleneck cells by on-time rate (`delivery_min <= 10`) are:

1. **`Andheri | Evening`**: `8.2627%` on-time
2. **`Koramangala | Evening`**: `30.5785%` on-time
3. **`Whitefield | Lunch`**: `51.4986%` on-time

The fourth lowest cell is **`Powai | Evening`** at **`70.1717%`** on-time (Powai | Evening - Whitefield | Lunch = `18.6731` percentage points higher than `Whitefield | Lunch`). Together, the top three bottleneck cells account for **`1323`** orders out of the `8734` clean rows (1323 / 8734 = `15.1477%` of clean orders).


## (b) Lowest Band, Category, and Cluster
- **Lowest-performing time band** (`outputs/part_b_band_table.csv`): **`Evening`** (`19:00–22:00`) at **`54.2256%`** on-time (`2757` of `8734` clean orders, or `31.5663%`).

- **Lowest-performing category** (`outputs/part_b_category_table.csv`): **`Fruits & Vegetables`** at **`62.8239%`** on-time (`1891` of `8734` clean orders, or `21.6510%`).

- **Lowest-performing cluster** (`outputs/part_b_cluster_table.csv`): **`Andheri`** at **`64.9351%`** on-time.

- **Why a cluster-level average alone hides a pattern**: A cluster-level average combines every hour and product category into one number, so strong daytime orders cancel out severe peak-hour and category failures. For example,
  - **`Andheri`** reads **`64.9351%`** on-time overall—which hides **`Andheri | Evening`** collapsing to **`8.2627%`** on-time (a 64.9351 - 8.2627 = **`56.6724` percentage-point** drop). 
  - **Evening concentration** (`54.2256%` on-time; `2757` orders / `31.5663%`): three of the four worst cells fall in `Evening`—**`Andheri | Evening`** (`8.2627%`), **`Koramangala | Evening`** (`30.5785%`), and **`Powai | Evening`** (`70.1717%`).
  - **Different peak windows**: **`Whitefield | Lunch`** (`51.4986%`) breaks during lunch rather than evening, which a cluster average blurs together with normal hours.
  - **Category drag**: **`Fruits & Vegetables`** averages **`62.8239%`** on-time (`1891` orders / `21.6510%`), masked when blended with faster categories.
  **Takeaway**: Acting on cluster averages alone would spread resources across the entire day instead of targeting the top 3 cluster × time-band cells that account for **`1323`** of `8734` clean orders (**`15.1477%`**).


## (c) Boundary Note — `on_time_pct` vs. `on_time_pct_strict` (`outputs/part_a_results.txt`)
**`on_time_pct`** (`delivery_min <= 10`) is **`77.9025%`**, whereas **`on_time_pct_strict`** (`delivery_min < 10`) is **`65.0905%`**—a gap of 77.9025 - 65.0905 = **`12.8120` percentage points** of orders delivered in exactly 10 minutes. Therefore, "within 10 minutes" must always be written explicitly as `<= 10` or `< 10` so operations and reporting teams do not talk past each other or shift the SLA rate by over 12 percentage points through definition alone.


## (d) Welch's Test 1 — Top 3 Bottleneck Cells vs. All Other Cells
- **Null hypothesis ($H_0$)**: Mean delivery time in the top 3 bottleneck cells is not greater than mean delivery time in all other cells.
- **Alternative hypothesis ($H_1$)**: Mean delivery time in the top 3 bottleneck cells is higher than in all other cells.
- **Significance level**: $\alpha = 0.05$ (one-tailed Welch's two-sample t-test).
- **Results (`outputs/part_b_results.txt`)**:
  - Other cells mean (`test1_mean_a`): `8.1374` minutes
  - Top 3 bottleneck cells mean (`test1_mean_b`): `12.0907` minutes
  - Welch's $t$-statistic (`test1_t`): `-52.8482`
  - Degrees of freedom (`test1_df`): `1676.2445`
  - One-tailed $p$-value (`test1_p_one_tail`): `0.0000`
  - Reject $H_0$ at $\alpha = 0.05$ (`test1_reject_h0`): **`yes`**
- **Decision**: Reject $H_0$ in favour of $H_1$ at $\alpha = 0.05$.
- **Type I error**: A Type I error here would mean concluding that the top 3 bottleneck cells are genuinely slower when in reality the difference was just random four-week noise, causing operations to waste rider capacity and money fixing cells that do not have a structural problem.
- **Why the p-value overstates the evidence**: The three bottleneck cells were selected *after* looking at the data because they had the lowest `on_time_pct`, so testing them back against the rest of the same sample is not a fair coin-toss test and makes the p-value look more extreme than it would on a fresh, pre-specified holdout sample.


## (e) Welch's Test 2 — Thane vs. Powai
- **Null hypothesis ($H_0$)**: Mean delivery time does not differ in the tested direction between Thane and Powai.
- **Alternative hypothesis ($H_1$)**: Thane orders are faster on average than Powai orders
- **Significance level**: $\alpha = 0.05$ (one-tailed Welch's two-sample t-test).
- **Results (`outputs/part_b_results.txt`)**:
  - Thane mean (`test2_mean_a`): `8.2602` minutes
  - Powai mean (`test2_mean_b`): `8.3104` minutes
  - Welch's $t$-statistic (`test2_t`): `-0.6139`
  - Degrees of freedom (`test2_df`): `2882.7790`
  - One-tailed $p$-value (`test2_p_one_tail`): `0.2697`
  - Reject $H_0$ at $\alpha = 0.05$ (`test2_reject_h0`): **`no`**
- **Decision**: Fail to reject $H_0$ at $\alpha = 0.05$.
- **Why failing to reject $H_0$ is not proof they are equal**: Failing to reject $H_0$ only means this four-week sample does not provide enough evidence to conclude Thane is faster than Powai; it does not prove their true underlying means are identical.
- **Type II error**: A Type II error here would mean concluding there is no real speed advantage for Thane when Thane truly is faster than Powai, causing operations to miss an underlying difference between the two clusters.

## (f) Correlation, Not Causation
A cell-level pattern only reveals **where** and when the 10-minute promise breaks **(correlation)**, not **why (causation)**. One possible **lurking variable** is a **store-level staffing shortage or local traffic/weather disruption** (for example, dark-store picker absenteeism, elevator/gate delays, or heavy road congestion in Andheri) that slows orders down independently of the time band alone.