# Chart Specification

## Chart 1: On-Time Delivery Rate in the Three Worst Cluster–Time Cells

**Question answered:** Which combinations of delivery cluster and time of day have the lowest on-time delivery rates?

**Chart type and justification:** Vertical bar chart — comparison. A bar chart is appropriate because it compares the on-time delivery percentages across different cluster–time combinations.

**Axes:**
- X-axis: Cluster and time-of-day cell.
- Y-axis: On-time delivery rate (%).

**Baseline:** The Y-axis starts at zero. This is important because a non-zero baseline could exaggerate the differences between the on-time delivery rates.

**Colour:** Use a colour-blind-friendly palette. Use hue to distinguish the three cells and saturation to represent the ordered magnitude of the on-time delivery rate. Do not use a rainbow palette.

**Table of values:**

| Cluster–time cell | Orders | On-time delivery rate (%) | Mean delivery time (minutes) |
|---|---:|---:|---:|
| Andheri \| Evening | 472 | 8.2627 | 13.6377 |
| Koramangala \| Evening | 484 | 30.5785 | 11.8079 |
| Whitefield \| Lunch | 367 | 51.4986 | 10.4741 |

Source: `outputs/part_b_cell_table.csv`.

## Chart 2: Lowest On-Time Delivery Rate Across Time, Category and Cluster

**Question answered:** Which time band, product category and delivery cluster have the lowest on-time delivery rates?

**Chart type and justification:** Vertical bar chart — comparison. A vertical bar chart is appropriate because it compares the lowest on-time delivery rate across three different operational dimensions: time band, product category and cluster.

**Axes:**
- X-axis: Dimension and its lowest-performing value.
- Y-axis: On-time delivery rate (%).

**Baseline:** The Y-axis starts at zero. This avoids exaggerating the differences between the percentages.

**Colour:** Use a colour-blind-friendly palette. Use hue to distinguish the three dimensions and saturation to represent the ordered magnitude of the percentages. Do not use a rainbow palette.

**Table of values:**

| Dimension | Lowest-performing value | On-time delivery rate (%) |
|---|---|---:|
| Time band | Evening | 54.2256 |
| Category | Fruits & Vegetables | 62.8239 |
| Cluster | Andheri | 64.9351 |

Source: `outputs/part_b_results.txt`.

## Chart 3: Estimated Minutes Saved by the Three Proposed Fixes

**Question answered:** Which of the three proposed operational fixes is estimated to save the greatest number of delivery minutes across the four-week period?

**Chart type and justification:** Vertical bar chart — comparison. A vertical bar chart is appropriate because it compares the estimated minutes saved by the three proposed fixes and makes their relative impact easy to understand.

**Axes:**
- X-axis: Proposed operational fixes, ranked from highest to lowest estimated minutes saved.
- Y-axis: Estimated delivery minutes saved across four weeks (minutes).

**Baseline:** The Y-axis starts at zero because the chart compares the magnitude of estimated minutes saved. A non-zero baseline could exaggerate the differences between the proposed fixes.

**Colour:** Use a colour-blind-friendly palette. Use hue to distinguish the three fixes and saturation to represent the ordered magnitude of estimated minutes saved. Do not use a rainbow palette.

**Table of values:**

| Rank | Proposed fix | Estimated minutes saved |
|---|---|---:|
| 1 | Shorter delivery radius by 0.5 km | 9,028.5037 |
| 2 | Evening-peak capacity | 7,017.7456 |
| 3 | Fruits and vegetables picking process | 2,960.5123 |

Source: `outputs/part_c_results.txt`.

## Dashboard Layout

<p align="justify">The three charts will be arranged in a tiled dashboard layout. Chart 1 will be placed at the top to highlight the three worst-performing cluster–time combinations. Chart 2 will be placed alongside or below it to provide a broader comparison across time bands, product categories and clusters. Chart 3 will be placed below the diagnostic charts to show the estimated impact and priority of the proposed operational fixes.</p>

<p align="justify">Chart 1 will act as a filter for the other charts, allowing the reader to select a cluster–time cell and examine the corresponding operational performance. The reader will also have a time-band filter to compare performance across different periods of the day. This layout will allow the operations director to move from identifying where the delivery promise is breaking to understanding the proposed fixes and their estimated impact.</p>