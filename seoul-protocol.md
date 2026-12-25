# A second city for the delayed-report experiment

Local protocol recorded on 25 December 2026, before calculating Seoul demand statistics or model scores. The archive digest, headers, date endpoints, row count and flag categories have been inspected. The original UCI Bike Sharing experiment already informed this design. There is no external registration.

## Data and scope

Use S. Easwaramoorthy (2020), [Seoul Bike Sharing Demand](https://doi.org/10.24432/C5F62R), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Original archive](https://archive.ics.uci.edu/static/public/560/seoul+bike+sharing+demand.zip). Require SeoulBikeData.csv SHA-256 373339b71a8935d69e9af0abf26a70744632119862eeb3919efb389a7b749c60. A [prior GitHub analysis](https://github.com/misiungs/ds_bike_seoul) used lagged regression with weather. This study uses no realized weather and varies two reporting clocks separately.

Require 365 consecutive dates from 2017-12-01 to 2018-11-30, each containing hours 0 through 23 once, nonnegative integer counts, a consistent binary holiday flag and valid functioning flags. Stop and report invalid inputs before scoring. Sum rentals over all hours of each date. Retain days with non-functioning hours including any zero counts. The outcome is observed rentals, not unmet demand. Export only dates, total counts, holiday flags, functioning-hour counts and derived results. The operating flag is unavailable to the model and is used only for a secondary breakdown.

## Frozen primary comparison

Predict each day at its start. Cross label delays of 0 or 7 days with feature delays of 0 or 7 days, in that order. Delay d permits totals through t−1−d. Keep the 16 predictors and expanding ridge fit from the first city. Use the local weekday, holiday and elapsed days from the start of this dataset, a 365.25-day sine/cosine pair, latest report, seven- and 28-day trailing means and the last two available observations for the target weekday. Compute historical features under their own reporting policy. Training labels start at zero-based row 35. Scale on training rows, do not penalize the intercept, clip negative forecasts to zero and refit daily. Fix the ridge penalty at 10 for the primary comparison. No coefficients transfer from the earlier city.

Evaluate June 1 through November 30, 2018 inclusive (183 dates). Report MAE and RMSE in rentals per day, and MAE of the last available matching weekday for each feature policy. The primary contrast is MAE with both delays minus MAE with neither. The directional hypothesis is a positive difference. A secondary question is whether delaying features has the larger penalty on both paths from neither to both. This is equivalent to comparing feature-delay-only MAE with label-delay-only MAE. Report their difference and the interaction (both minus each single policy plus neither). Keep zero or negative results.

For each contrast compute a descriptive 95% interval with paired circular seven-day blocks, 5,000 draws and seed 419, using the original percentile routine. These are conditional intervals for the dates available. No pooling across cities or claim of causality.

## Sensitivity checks

Independently select a penalty for each policy from 0.1, 1, 10, 100 and 1000 on April 1 through May 24, 2018 inclusive. Minimize rolling MAE, tie toward the smaller value. Leave May 25 through 31 out of tuning so the last validation outcome is available even under seven days of delay. Report the same contrasts for these tuned forecasts. As a separate sensitivity check report fixed-penalty MAE and the primary difference on evaluation dates with 24 functioning hours. Do not drop earlier training days or refit for this subset. Report the number excluded. This subset conditions on realized availability and cannot define a deployable prediction rule.

Recompute the grid and daily forecasts with an independent solver. Require agreement of each validation MAE and forecast within 0.000001 rentals. Compare the original city against its archived scores after any code changes.
