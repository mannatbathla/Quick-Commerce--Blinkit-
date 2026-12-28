# Verification Log

## 1. Verification of Guided Run Claims

The guided assistant's response was checked against the project figures and findings recorded in the grounding pack and the corresponding project output files.

| # | Claim made by the guided assistant | Source file | value checked | Verdict |
|---|---|---|---|---|
| 1 | The analysis covers 8,734 clean orders, including 4,349 Mumbai orders and 4,385 Bengaluru orders, over 28 dates. | `outputs/part_a_results.txt`| `rows_clean = 8734`, `orders_mumbai = 4349`, `orders_bengaluru = 4385`, `distinct_order_dates = 28`. | **Supported** |
| 2 | The on-time rate is 77.9% when delivery time is 10 minutes or less, and 65.1% when delivery time is strictly less than 10 minutes. | `outputs/part_a_results.txt`| `on_time_pct = 77.9025` and `on_time_pct_strict = 65.0905`. | **Supported** |
| 3 | The three worst bottleneck cells are Andheri Evening (8.3%), Koramangala Evening (30.6%) and Whitefield Lunch (51.5%). | `outputs/part_b_results.txt`| 8.2627%, 30.5785% and 51.4986%, respectively. | **Supported** |
| 4 | The three bottleneck cells contain 1,323 orders, approximately 15% of all clean orders. | `outputs/part_b_results.txt`; `outputs/part_a_results.txt`| `bottleneck_orders = 1323`; `rows_clean = 8734`. | **Supported** |
| 5 | The first statistical test shows mean delivery times of 12.09 minutes for bottleneck orders and 8.14 minutes for other orders, with a p-value below 0.0001. | `outputs/part_b_results.txt`| `test1_mean_a = 8.1374`, `test1_mean_b = 12.0907`, `test1_t = -52.8482`, `test1_p_one_tail = 0.0000`, `test1_reject_h0 = yes`. | **Supported** |
| 6 | The Thane versus Powai test does not provide enough evidence that Thane is faster than Powai. | `outputs/part_b_results.txt`| `test2_mean_a = 8.2602`, `test2_mean_b = 8.3104`, `test2_p_one_tail = 0.2697`, `test2_reject_h0 = no`. | **Supported** |
| 7 | The final regression model explains 67.9% of the variation in delivery time. | `outputs/part_c_results.txt`| `model_r2 = 0.6790`. | **Supported** |
| 8 | The estimated minutes saved by the three fixes are 9,029, 7,018 and 2,961, respectively. | `outputs/part_c_results.txt`| `shorter_radius_0_5km = 9028.5037`, `evening_peak_capacity = 7017.7456`, `fruits_veg_picking = 2960.5123`. | **Supported** |

## 2. Defects and Issues Identified

**Defect 1: Unsupported recommendations about where to test the fixes**

<p align="justify">In the recommended fixes table, the assistant suggested testing the shorter delivery radius in Andheri Evening, adding evening-peak capacity in Andheri and Koramangala Evening, and improving Fruits & Vegetables picking in evening orders in those two clusters.</p>

<p align="justify">These specific testing locations and combinations are not established by the figures in the grounding pack. The grounding pack provides estimated savings for the three fixes and identifies the bottleneck cells, but it does not establish that these particular locations are the best places to test each fix. The assistant should have clearly identified these locations as unverified suggestions rather than evidence-based recommendations.</p>

**Defect 2: Regression results need more careful wording**

<p align="justify">The assistant wrote that each additional kilometre "adds about 2.07 minutes" and that evening peak and Fruits & Vegetables add delivery time.</p>

<p align="justify">The regression output provides associations between these variables and delivery time, holding the other model variables constant. It does not establish that these variables directly cause delivery times to increase. The wording should be changed to say that each additional kilometre is associated with approximately 2.07 additional delivery minutes in the final regression model. The same caution should apply to the other regression coefficients.</p>

## 3. Additional Verification Notes

- The assistant correctly stated that city-level on-time percentages were not available in the grounding pack. The provided results contain the order counts for Mumbai and Bengaluru, but only an overall on-time percentage.
- The assistant correctly explained that the three bottleneck cells were selected after examining the data, which creates post-hoc selection bias and means the first test's p-value may overstate the evidence.
- The assistant correctly stated that failing to reject the null hypothesis in the Thane versus Powai test does not prove that the two clusters have equal delivery performance.
- The assistant correctly identified Andheri's unexplained residual as approximately +0.93 minutes per order and stated that its cause is unknown.
- The assistant correctly described the estimated minutes saved as optimistic scenarios rather than guaranteed operational improvements.

## 4. Baseline versus Guided Run Comparison

<p align="justify">The baseline assistant stated that reliable public data was unavailable and provided three general operational suggestions without identifying the actual delivery bottlenecks or using the project's calculated results. In contrast, the guided assistant used the grounding pack to identify the three worst bottleneck cells, report the statistical test and regression findings, and rank the three fixes using estimated minutes saved. The guided run was more specific and evidence-based because it followed the provided project information, although it still made unsupported suggestions about where to test certain fixes and needed more careful wording when interpreting regression associations.</p>