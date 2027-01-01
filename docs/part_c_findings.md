# Part C — Recommendation

## (a) Recommended fixes in priority order

Based on the findings from Parts B and C, the following three fixes are recommended:

**1. shorter_radius_0_5km — 9028.5037 minutes**
<p align="justify">This fix has the highest estimated time savings according to the final regression model. The distance coefficient is 2.0674, meaning that each additional kilometre is associated with an estimated increase of 2.0674 minutes in delivery time, holding the other predictors constant. Reducing the average delivery distance by 0.5 km across 8,734 orders gives an estimated saving of 9,028.5037 minutes.</p>

**2. evening_peak_capacity — 7017.7456 minutes**
<p align="justify">Evening is the lowest-performing delivery band, with an on-time percentage of 54.2256%. The three bottleneck cells also include two evening cells: Andheri | Evening, with 8.2627%, and Koramangala | Evening, with 30.5785%. The final model estimates an evening-peak coefficient of 2.5454. Adding rider capacity to reduce the evening-peak delay is estimated to save 7,017.7456 minutes.</p>

**3. fruits_veg_picking — 2960.5123 minutes**
<p align="justify">Fruits & Vegetables is the lowest-performing category, with an on-time percentage of 62.8239%. The final model estimates a coefficient of 1.5656 for this category. Improving the picking process for fruits and vegetables is estimated to save 2,960.5123 minutes.</p>

<p align="justify">The recommended priority order follows the minutes-saved ranking from Part C: shorter delivery radius first, evening-peak capacity second, and fruits and vegetables picking third. The Part B findings support the evening-capacity and picking improvements because evening is the lowest-performing band and Fruits & Vegetables is the lowest-performing category. However, the shorter-radius fix is ranked first because it has the largest estimated minutes saved in the final model.</p>

## (b) Full model versus final model

<p align="justify">The full regression model includes five predictors: items, distance, evening peak, fruits and vegetables, and riders per open order.
The correlation between riders per open order and evening peak is -0.9607. This exceeds the 0.70 threshold in absolute value, indicating <b>strong multicollinearity</b>. These two predictors carry nearly the same information, which can inflate standard errors and make coefficient estimates misleading.
In the full model, the evening-peak coefficient is 2.7852, while the riders-per-open-order coefficient is 0.2662. The strong negative correlation between these predictors makes their individual coefficients difficult to interpret reliably.</p>

<p align="justify">The <b>final model removes riders per open order</b> because this ratio follows demand rather than being a lever directly controlled by the business, and it duplicates information captured by evening peak.
The final model includes items, distance, evening peak, and fruits and vegetables. Its R-squared is 0.6790, meaning that it explains approximately 67.90% of the variation in delivery time in this dataset. The full model R-squared is 0.6792, which is only slightly higher. Removing riders per open order therefore makes the model simpler while retaining almost the same explanatory power.</p>

<p align="justify">The final model coefficients are:</p>

- Intercept: 2.4396
- Items: 0.3472
- Distance: 2.0674
- Evening peak: 2.5454
- Fruits and vegetables: 1.5656

All five corresponding p-values in the final model are 0.0000 as reported in the output. These results show **statistical associations in the dataset, not proof of causation**.

## (c) Cluster residual finding

<p align="justify">Andheri is the only cluster flagged for having a mean residual above +0.5 minutes. Its mean residual is 0.9345 minutes.</p>

<p align="justify">A positive residual means that actual delivery time was higher than the model's predicted delivery time. Therefore, the model does not fully explain the additional delivery time in Andheri.</p>

<p align="justify">This suggests that there may be cluster-specific factors affecting delivery time that are not included in the model. These could be lurking variables that require further investigation.</p>

## (d) Randomised A/B experiment

<p align="justify">The first recommended fix is to reduce the average delivery radius by 0.5 km. To test whether this change reduces delivery time, I would conduct a randomised A/B experiment.</p>

**What is randomised:** Comparable store-shifts will be randomly assigned to either the control group or the test group. Store-shifts, rather than individual delivery orders, will be the unit of randomisation.

**Control group (A):** Continue operating with the existing delivery radius.

**Test group (B):** Operate with a delivery radius reduced by 0.5 km.

Both groups will be observed over the same period. The main metric will be the average delivery time in minutes for orders handled during the assigned store-shifts.

The hypotheses would be:

**H0 (Null Hypothesis):** The average delivery time in the test group is greater than or equal to that in the control group.

**H1 (Alternative Hypothesis):** The average delivery time in the test group is lower than that in the control group.

<p align="justify">A <b>significance level (alpha)</b> of 0.05 will be used. After collecting the results, compare the average delivery times of both groups and conduct a one-tailed statistical test. If the p-value is below 0.05, reject the null hypothesis and conclude that the reduced delivery radius has significantly lowered average delivery time.</p>

<p align="justify">One important caveat is that the regression model identifies <b>correlations, not causation</b>. Although shorter delivery distances are associated with lower delivery times in the dataset, this does not prove that reducing the delivery radius alone will automatically reduce delivery time. Other factors, such as traffic, order volume, or rider availability, may affect delivery time and may also be related to distance. The randomised A/B experiment is needed to test whether the reduction actually causes an improvement.</p>