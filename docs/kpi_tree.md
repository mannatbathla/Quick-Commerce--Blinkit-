# Blinkit Delivery SLA KPI Tree

## 1. North Star Metric
- **On-Time Delivery Rate (`on_time_pct`)**: **77.9025%** (orders delivered in 10 minutes or less, `delivery_min <= 10`, over `rows_clean = 8734` clean rows; source: `outputs/part_a_results.txt`)
  - **Owning Team**: Regional Operations Director

## 2. Influencing Metrics (Actionable Drivers)
| Level | Metric | Exact Formula / Source Key | Current Value | How It Moves the North Star | Owning Team |
| :--- | :--- | :--- | :--- | :--- | :--- |
| L1 | Mean Delivery Time | `mean_delivery_min` (`outputs/part_a_results.txt`) | `8.7362` minutes | Lowering average delivery minutes pushes a larger share of orders under the 10-minute SLA threshold. | Last-Mile Dispatch Lead |
| L1 | Evening Peak Order Share | `evening_peak_orders / rows_clean` (`2757 / 8734`) | `0.3157` (`31.57%`) | A higher share of orders in the congested `Evening` band (19:00–22:00) drags `on_time_pct` down. | Demand & Rider Capacity Planner |
| L1 | Fruits & Vegetables Order Share | `fruits_veg_orders / rows_clean` (`1891 / 8734`) | `0.2165` (`21.65%`) | Orders in `Fruits & Vegetables` carry extra picking time, so a higher share lowers the on-time rate. | Dark-Store Picking Operations Lead |
| L2 | Daily Order Volume | `rows_clean / distinct_order_dates` (`8734 / 28`) | `311.9286` orders/day | Higher daily volume increases queue and rider contention across clusters, depressing on-time performance. | Cluster Store Operations Manager |

## 3. Guardrail Metrics
| Guardrail Metric | Exact Formula / Source Key | Current Value | How Pushing the North Star Could Damage It | Owning Team |
| :--- | :--- | :--- | :--- | :--- |
| Strict On-Time Rate | `on_time_pct_strict` (`mean(on_time_strict) * 100`, `delivery_min < 10`) | `65.0905%` | Teams could game `on_time_pct` by clustering deliveries right at `10` minutes instead of genuinely cutting transit time. | SLA & Quality Assurance Lead |
| Median Delivery Time | `median_delivery_min` (`outputs/part_a_results.txt`) | `9.0000` minutes | Optimizing fast/easy orders or dropping outliers can leave the typical order's turnaround unimproved or worse. | Fleet & Route Analytics Lead |
| Blank Delivery Share | `blank_delivery_min / rows_after_dedupe` (`266 / 9000`) | `0.0296` (`2.96%`) | Rushing logging or excluding unrecorded trips to inflate reported SLA rates hides missing deliveries and data gaps. | Data Engineering & Telemetry Lead |

## 4. Analytical Scope & What Part C Adds
This KPI tree is **descriptive**—it maps what happened in the four-week cleaned extract and assigns metric ownership—while **Part C** adds **explanatory and prescriptive** modeling via multiple regression to quantify which levers drive `delivery_min`, size three candidate fixes in minutes saved, and flag unexplained cluster residuals.