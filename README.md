# Blinkit Delivery SLA Diagnostic

**Where the 10-minute promise breaks, why, and the three fixes to make first**

A Python analysis of four weeks of quick-commerce orders across Mumbai and Bengaluru.

> **Synthetic data:** This project does not use Blinkit's real operational records and does not represent the actual performance of Blinkit, its dark stores, riders or delivery operations.

**SLA definition:** an order is on time when `delivery_min <= 10`. Exactly 10 minutes counts as on time.

## Key findings

**77.9% of orders were delivered within 10 minutes.**

### Worst-performing cells

| Cluster and time band | On-time rate |
| :--- | ---: |
| Andheri, Evening | 8.3% |
| Koramangala, Evening | 30.6% |
| Whitefield, Lunch | 51.5% |

### What is associated with delivery time

The final regression model uses number of items, delivery distance, evening peak and Fruits & Vegetables orders (R² = 0.679).

### Fixes, in priority order

| Priority | Fix | Estimated minutes saved |
| :---: | :--- | ---: |
| 1 | Shorten the average delivery radius by 0.5 km | 9,029 |
| 2 | Add evening-peak capacity | 7,018 |
| 3 | Improve Fruits & Vegetables picking | 2,961 |

Figures are total minutes across the orders each fix applies to in the four-week dataset. They are regression-based estimates, not confirmed operational savings. The evening-peak and Fruits & Vegetables estimates assume the whole modelled delay is removed.

## Repository structure

```text
Quick Commerce (Blinkit)/
│
├── README.md
├── requirements.txt
├── generate_data.py      # Creates data/orders_raw.csv
├── helpers.py            # Shared loading, cleaning and statistics functions
│
├── code/                 # Analysis scripts for Parts A, B and C
│   ├── part_a.py
│   ├── part_b.py
│   └── part_c.py
│
├── outputs/              # Fingerprint, result files and CSV tables
│   ├── fingerprint.txt
│   ├── part_a_results.txt
│   ├── part_b_results.txt
│   ├── part_c_results.txt
│   ├── part_b_cell_table.csv
│   ├── part_b_band_table.csv
│   ├── part_b_category_table.csv
│   ├── part_b_cluster_table.csv
│   ├── part_c_regression.csv
│   └── part_c_residual_by_cluster.csv
│
├── docs/
│   ├── kpi_tree.md
│   ├── data_dictionary.md
│   ├── part_b_findings.md
│   ├── part_c_findings.md
│   ├── chart_spec.md
│   └── executive_memo.md
│
└── agent/                # Assistant specification, test runs and verification log
    ├── agent_spec.md
    ├── grounding_pack.md
    ├── baseline_run.md
    ├── run_1.md
    └── verification_log.md
```

The generated `data/` folder is not committed because the dataset can be regenerated using `generate_data.py`.

**How the scripts find `helpers.py`**

`helpers.py` sits at the repository root and the scripts sit in `code/`, so begin every script in `code/` with these two lines, and always run the scripts **from the repository root** (`python3 code/part_a.py`, then `python3 code/part_b.py`, then `python3 code/part_c.py`):

```python
import sys
sys.path.insert(0, ".")
```

## Quick start

- Python 3.9 or later
- pandas
- numpy
- scipy

Install the required libraries from the repository root:

```bash
pip install -r requirements.txt
```

Run all commands from the **repository root folder**, not from inside the `code/` folder.

```bash
python3 generate_data.py
python3 code/part_a.py
python3 code/part_b.py
python3 code/part_c.py
```
Run the scripts in this order, as later steps depend on earlier ones.

To confirm the dataset was regenerated correctly, compare it with outputs/fingerprint.txt:

```text
orders_raw.csv rows = 9060
sum of items = 37016
sum of store_id = 59229
```

## Part A — Data cleaning rules and rationale

The cleaning rules below are applied in the specified order.

<p align="justify">1. <b>Duplicates:</b> Dropping exact duplicate rows (keeping the first occurrence and preserving row order) is reasonable because repeated identical rows would double-count the same orders in volume, sums, and averages.</p>

<p align="justify">2. <b>Defect counts:</b> Counting blank <code>delivery_min</code>, impossible values (<code>delivery_min > 90</code> and <code>distance_km > 10</code>), and distinct raw spellings of <code>cluster</code> and <code>category</code> after deduplication and before replacement is reasonable because it records the exact data-quality issues present in the unique orders before modifying them.</p>

<p align="justify">3. <b>Text standardisation:</b> Standardising <code>cluster</code> to the 6 pinned names and <code>category</code> to the 5 pinned names is reasonable because casing, whitespace, and spelling variants would otherwise split the same group into separate rows during <code>groupby</code>.</p>

<p align="justify">4. <b>Impossible values:</b> Replacing <code>delivery_min > 90</code> and <code>distance_km > 10</code> with the valid-column medians is reasonable because extreme typing errors (such as extra zeros or wrong units) would distort means and regressions far more than a central value.</p>

<p align="justify"><b>Median computation order note:</b> The median values used to replace impossible values (<code>delivery_min > 90</code> and <code>distance_km > 10</code>) were computed from the valid non-blank values on the de-duplicated table <b>before</b> they were used to replace any impossible values.</p>

- **median_valid_delivery = 9.0000**
- **median_valid_distance = 1.8000**

<p align="justify">5. <b>Blank delivery times:</b> Dropping rows with blank <code>delivery_min</code> rather than filling them is reasonable because orders with no recorded delivery time cannot be validly judged against the <code><= 10</code> minute SLA or analysed as observed outcomes.</p>

<p align="justify">6. <b>Derived columns:</b> Adding <code>order_date</code>, <code>order_hour</code>, <code>band</code>, <code>on_time</code>, <code>on_time_strict</code>, <code>fruits_veg</code>, and <code>evening_peak</code> is reasonable because they turn raw timestamps, thresholds, and categories into the exact fields needed for SLA, cohort, and regression analysis.</p>

## Part B — Bottleneck Analysis and Statistical Testing

<p align="justify">1. <b>Cluster and time-band analysis:</b> Combines cluster and time-band information into a single cell column to identify bottleneck combinations. Only cells with at least 150 orders are retained.</p>

<p align="justify">2. <b>Performance aggregation:</b> Calculates the number of orders, on-time delivery percentage and mean delivery time for each cluster and time band combination, individual time band, product category and cluster.</p>

<p align="justify">3. <b>Bottleneck identification:</b> Identifies the three worst-performing cluster and time-band combinations based on their on-time delivery percentages and compares them with the fourth-lowest cell.</p>

<p align="justify">4. <b>Statistical testing:</b> Uses Welch's two-sample t-test to examine whether the observed delivery-time differences are statistically significant.</p>

- Test 1 compares delivery times outside the three bottleneck cells with delivery times inside those cells.
- Test 2 compares delivery times between Thane and Powai.

<p align="justify">5. <b>Interpretation of findings:</b> Evaluates the statistical results using a significance level of 0.05 and discusses Type I and Type II errors, the limitations of p-values and the distinction between correlation and causation.</p>

## Part C — Regression Analysis and Operational Recommendations

<p align="justify">1. <b>Correlation analysis:</b> Examines relationships between the five candidate predictors to identify potential multicollinearity.</p>

<p align="justify">2. <b>Full regression model:</b> Fits an ordinary least squares regression model using all five predictors: <code>items</code>, <code>distance_km</code>, <code>evening_peak</code>, <code>fruits_veg</code> and <code>riders_per_open_order</code>.</p>

<p align="justify">3. <b>Final regression model:</b> Removes <code>riders_per_open_order</code> (a ratio that follows demand rather than a lever set directly, and that duplicates <code>evening_peak</code>) and fits the final model using the remaining four predictors. Records the regression coefficients, standard errors, t-statistics, p-values and R-squared.</p>

<p align="justify">4. <b>Estimating operational improvements:</b> Calculates estimated minutes saved for three proposed fixes:</p>

| Fix key | Meaning | Estimated minutes saved |
| :--- | :--- | :--- |
| `evening_peak_capacity` | Estimated minutes saved by addressing evening-peak delays | `coef_evening_peak × evening_peak_orders` |
| `fruits_veg_picking` | Estimated minutes saved by addressing Fruits & Vegetables picking delays | `coef_fruits_veg × fruits_veg_orders` |
| `shorter_radius_0_5km` | Estimated minutes saved by reducing the average delivery radius by 0.5 km | `coef_distance_km × 0.5 × model_n` |

These are regression-based estimates of potential improvements, not confirmed operational savings.

<p align="justify">5. <b>Prioritising fixes:</b> Ranks the three proposed improvements according to their estimated minutes saved and considers the operational bottlenecks identified in Part B.</p>

<p align="justify">6. <b>Residual analysis:</b> Calculates predicted delivery times and residuals for individual orders, then examines average residuals by cluster to identify performance differences not explained by the regression model. Clusters with mean residuals above +0.5 minutes are flagged.</p>

## Part D — AI Agent Development and Verification

<p align="justify">Part D does not require running a Python script. It involves developing and evaluating an AI agent using the findings from Parts A, B, and C. The agent is documented through five files in the <code>agent</code>/ folder: <code>agent_spec.md</code>, <code>grounding_pack.md</code>, <code>baseline_run.md</code>, <code>run_1.md</code>, and <code>verification_log.md</code>.</p> 

- **D.1:** Defines the AI assistant, its role, instructions, knowledge, tools, autonomy level and operational guardrails.
- **D.2:** Records the baseline and guided AI assistant conversations and verifies the claims from the guided response, identifying defects or documenting the tests establishing that none were found.
- **D.3:** Specifies three charts, their axes, chart types, colour usage, baseline treatment and supporting data tables, along with the proposed dashboard layout.
- **D.4:** Prepares an executive memo covering the problem, analytical challenge and recommended resolution.

## Limitations

- The data is synthetic, so the findings should not be applied to real operations.
- Regression and group comparisons show association, not causation.
- Proposed fixes should be tested before rollout. See `docs/part_c_findings.md` for the proposed A/B experiment.

## AI Assistance Disclosure

<p align="justify">OpenAI ChatGPT was used occasionally for Python guidance, troubleshooting, concept clarification and limited review of documentation and README wording. The project author carried out the execution, validation, analysis, interpretation and deliverables, and remains responsible for the submission.</p>