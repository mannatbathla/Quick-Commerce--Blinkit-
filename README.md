# Blinkit Delivery SLA Diagnostic
## Where the 10-Minute Promise Breaks, Why, and the Three Fixes to Make First

### Project overview

<p align="justify">This project analyses a four-week synthetic quick-commerce delivery dataset using Python. It investigates where the 10-minute delivery promise is not being met across Mumbai and Bengaluru, identifies delivery bottlenecks, evaluates factors associated with delivery time, and recommends three operational improvements.</p>

<p align="justify"><b>Important:</b> The dataset is synthetic. It does not contain Blinkit's real operational records and does not represent the actual performance of Blinkit, its dark stores, riders, or delivery operations.</p>

The fixed SLA definition used throughout this project is:

- An order is on time when `delivery_min <= 10`.
- An order taking exactly 10 minutes is counted as on time.

### Repository structure

```text
blinkit-delivery-sla-diagnostic/
│
├── README.md
├── requirements.txt
├── generate_data.py
├── helpers.py
│
├── code/
│   ├── part_a.py
│   ├── part_b.py
│   └── part_c.py
│
├── outputs/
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
└── agent/
    ├── agent_spec.md
    ├── grounding_pack.md
    ├── baseline_run.md
    ├── run_1.md
    └── verification_log.md
```

The generated `data/` folder is not committed because the dataset can be regenerated using `generate_data.py`.

### Provided Python scripts and helper functions

- **`generate_data.py`**: Generates the synthetic raw order dataset (`data/orders_raw.csv`) using the provided data-generation script. The script must be committed without modification.
- **`helpers.py`**: Contains reusable functions used for the analysis:

| Function | Purpose |
| :--- | :--- |
| load_csv() | Reads a CSV file into a pandas DataFrame.
| drop_exact_duplicates() | Removes exact duplicate rows while keeping the first occurrence.
| count_distinct() | Counts distinct non-blank values.
| fmt() | Formats numbers for the results files.
| welch_test() | Performs a one-tailed Welch's two-sample t-test assuming unequal variances.
| ols_report() | Performs ordinary least squares regression and returns coefficients, standard errors, t-statistics, p-values, R-squared and sample size.

**How the scripts find `helpers.py`**

`helpers.py` sits at the repository root and the scripts sit in `code/`, so begin every script in `code/` with these two lines, and always run the scripts **from the repository root** (`python3 code/part_a.py`, then `python3 code/part_b.py`, then `python3 code/part_c.py`):

```python
import sys
sys.path.insert(0, ".")
```

### Requirements

- Python 3.9 or later
- pandas
- numpy
- scipy

Install the required libraries from the repository root:

```bash
pip install -r requirements.txt
```

### How to run the project

Run all commands from the **repository root folder**, not from inside the `code/` folder.

Execute the scripts in the following order:

**Step 1: Generate the dataset**

```bash
python3 generate_data.py
```

This generates the raw dataset in the `data/` folder. The dataset fingerprint is calculated and recorded by the project code in `outputs/fingerprint.txt`.

**Step 2: Run Part A — Load, fingerprint and clean**

```bash
python3 code/part_a.py
```

This applies the specified cleaning rules, creates the cleaned dataset and generates `outputs/part_a_results.txt`.

**Step 3: Run Part B — Identify bottlenecks**

```bash
python3 code/part_b.py
```

<p align="justify">This analyses delivery performance by cluster, time band and product category, performs the required statistical tests, and generates <code>outputs/part_b_results.txt</code> and the four Part B CSV tables.</p>

**Step 4: Run Part C — Explain delivery time and recommend fixes**

```bash
python3 code/part_c.py
```

<p align="justify">This performs the regression analysis, estimates the minutes saved by the three proposed fixes, checks model residuals by cluster, and generates the Part C results and CSV files.</p>

<p align="justify"><b>Important:</b> Run Part A before Part B and Part C because the later analyses depend on the cleaned data and results from the earlier steps. Run the commands from the repository root so the scripts can locate <code>helpers.py</code> and the generated <code>data/</code> folder.</p>

### Dataset fingerprint

The following fingerprint lines are copied from `outputs/fingerprint.txt` and are used to confirm that the generated dataset matches the committed project.

```text
orders_raw.csv rows = 9060
sum of items = 37016
sum of store_id = 59229
```

The fingerprint should be checked after running `generate_data.py` to confirm that the dataset has been regenerated correctly.

### Part A — Data cleaning rules and rationale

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

After standardisation, the dataset must contain exactly six clusters and five product categories.

### Part B — Bottleneck Analysis and Statistical Testing

<p align="justify">1. <b>Cluster and time-band analysis:</b> Combines cluster and time-band information into a single cell column to identify bottleneck combinations. Only cells with at least 150 orders are retained.</p>

<p align="justify">2. <b>Performance aggregation:</b> Calculates the number of orders, on-time delivery percentage and mean delivery time for each cluster and time band combination, individual time band, product category and cluster.</p>

<p align="justify">3. <b>Bottleneck identification:</b> Identifies the three worst-performing cluster and time-band combinations based on their on-time delivery percentages and compares them with the fourth-lowest cell.</p>

<p align="justify">4. <b>Statistical testing:</b> Uses Welch's two-sample t-test to examine whether the observed delivery-time differences are statistically significant.</p>

- Test 1 compares delivery times outside the three bottleneck cells with delivery times inside those cells.
- Test 2 compares delivery times between Thane and Powai.

<p align="justify">5. <b>Interpretation of findings:</b> Evaluates the statistical results using a significance level of 0.05 and discusses Type I and Type II errors, the limitations of p-values and the distinction between correlation and causation.</p>

### Part C — Regression Analysis and Operational Recommendations

<p align="justify">1. <b>Correlation analysis:</b> Examines relationships between the five candidate predictors to identify potential multicollinearity.</p>

<p align="justify">2. <b>Full regression model:</b> Fits an ordinary least squares regression model using all five predictors: <code>items</code>, <code>distance_km</code>, <code>evening_peak</code>, <code>fruits_veg</code> and <code>riders_per_open_order</code>.</p>

<p align="justify">3. <b>Final regression model:</b> Removes <code>riders_per_open_order</code> and fits the final model using the remaining four predictors. Records the regression coefficients, standard errors, t-statistics, p-values and R-squared.</p>

<p align="justify">4. <b>Estimating operational improvements:</b> Calculates estimated minutes saved for three proposed fixes:</p>

| Fix key | Meaning | Estimated minutes saved |
| :--- | :--- | :--- |
| `evening_peak_capacity` | Estimated minutes saved by addressing evening-peak delays | `coef_evening_peak × evening_peak_orders` |
| `fruits_veg_picking` | Estimated minutes saved by addressing Fruits & Vegetables picking delays | `coef_fruits_veg × fruits_veg_orders` |
| `shorter_radius_0_5km` | Estimated minutes saved by reducing the average delivery radius by 0.5 km | `coef_distance_km × 0.5 × model_n` |

These are regression-based estimates of potential improvements, not confirmed operational savings.

<p align="justify">5. <b>Prioritising fixes:</b> Ranks the three proposed improvements according to their estimated minutes saved and considers the operational bottlenecks identified in Part B.</p>

<p align="justify">6. <b>Residual analysis:</b> Calculates predicted delivery times and residuals for individual orders, then examines average residuals by cluster to identify performance differences not explained by the regression model. Clusters with mean residuals above +0.5 minutes are flagged.</p>

### Part D — AI Agent Development and Verification

<p align="justify">Part D does not require running a Python script. It involves developing and evaluating an AI agent using the findings from Parts A, B, and C. The agent is documented through five files in the <code>agent</code>/ folder: <code>agent_spec.md</code>, <code>grounding_pack.md</code>, <code>baseline_run.md</code>, <code>run_1.md</code>, and <code>verification_log.md</code>.</p> 

- **D.1:** Defines the AI assistant, its role, instructions, knowledge, tools, autonomy level and operational guardrails.
- **D.2:** Records the baseline and guided AI assistant conversations and verifies at least five claims from the guided response, identifying at least two defects or documenting the tests establishing that none were found.
- **D.3:** Specifies three charts, their axes, chart types, colour usage, baseline treatment and supporting data tables, along with the proposed dashboard layout.
- **D.4:** Prepares an executive memo of no more than 300 words covering the problem, analytical challenge and recommended resolution.

### Project Outputs and Documentation

The repository contains the following results and written deliverables.

**Part A — Data Foundation**

- `outputs/fingerprint.txt` — Dataset fingerprint.
- `outputs/part_a_results.txt` — Data-cleaning counts, dataset summary and delivery KPIs.
- `docs/kpi_tree.md` — KPI tree showing the North Star metric, influencing metrics, guardrails and their owners.
- `docs/data_dictionary.md` — Definitions, units, ownership and data-quality risks for the raw dataset columns.

**Part B — Bottleneck Analysis**

- `outputs/part_b_results.txt` — Bottleneck findings and statistical test results.
- `outputs/part_b_cell_table.csv` — Delivery performance by cluster and time-band combination.
- `outputs/part_b_band_table.csv` — Delivery performance by time band.
- `outputs/part_b_category_table.csv` — Delivery performance by product category.
- `outputs/part_b_cluster_table.csv` — Delivery performance by cluster.
- `docs/part_b_findings.md` — Written interpretation of bottlenecks, statistical tests and their limitations.

**Part C — Regression and Recommendations**

- `outputs/part_c_results.txt` — Correlations, regression results, estimated savings and residual findings.
- `outputs/part_c_regression.csv` — Final regression model coefficients and statistical results.
- `outputs/part_c_residual_by_cluster.csv` — Mean model residuals by cluster.
- `docs/part_c_findings.md` — Written recommendations, prioritisation of fixes, interpretation of the regression models and proposed A/B experiment.

**Part D — AI Assistant, Governance and Decision Presentation**

- `agent/agent_spec.md` — Assistant role, instructions, knowledge, tools and autonomy level.
- `agent/grounding_pack.md` — Grounding facts, decision guidelines and guardrails.
- `agent/baseline_run.md` — Exact baseline question and assistant response.
- `agent/run_1.md` — Guided assistant conversation using the specification and grounding pack.
- `agent/verification_log.md` — Verification of assistant claims and comparison of baseline and guided responses.
- `docs/chart_spec.md` — Specifications and supporting data tables for three proposed charts, including their proposed dashboard layout.
- `docs/executive_memo.md` — Executive memo summarising the problem, analytical challenge and recommendations.

The charts are documented through written specifications and supporting tables; chart images or dashboards are not submitted as deliverables.

### AI Assistance Disclosure

<p align="justify">OpenAI ChatGPT was used only as an occasional support tool during the development of this project, when needed, for guidance on Python coding, troubleshooting errors, and clarifying technical concepts. It was also used for limited assistance with reviewing documentation and README wording.</p>

<p align="justify">The project work, including the execution and validation of the code, data analysis, interpretation of results, preparation of findings, and completion of the project deliverables, was carried out independently by the project author. ChatGPT served only as a supplementary resource, while the project author remained responsible for the work, decisions, analysis, and final submissions.</p>

### Reproducibility

<p align="justify">The project is designed to be reproducible using Python 3.9 or later and the packages listed in <code>requirements.txt</code>.</p>

<p align="justify">The synthetic dataset can be regenerated using <code>generate_data.py</code>. The analysis scripts are executed sequentially from the repository root to reproduce the results and CSV files committed in the <code>outputs/</code> directory.</p>

<p align="justify">The dataset fingerprint is used to verify that the generated raw dataset matches the expected reference data. All reported numerical findings are derived from the Python scripts and their generated outputs.</p>