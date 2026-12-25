# What does a week of missing reports cost a forecast?

AI-assisted personal project · retrospective simulation · December 2026

The same ridge model specification produced **244.5 more rentals of absolute error per day** on average under a seven-day reporting delay than under immediate next-morning reporting. The paired seven-day block resampling interval was 113.1 to 415.4 rentals. These are prediction errors. They cannot tell us how many customers went without bikes.

## What the forecaster knew

Imagine planning for Sunday, July 1, 2012. With immediate reporting, the latest total is Saturday, June 30. With seven days of delay, only reports through June 23 have arrived. Even the previous Sunday is unavailable, so the matching-weekday baseline has to reach back to June 17. This also removes a week of training labels.

I use the term delay for a simulated restriction on historical data. UCI supplies no report arrival times. Only calendar variables and earlier rental totals enter the forecast. Realized weather could make a historical forecast look more accurate while requiring information unavailable at prediction time.

The [protocol](protocol.md) was saved locally before scoring. A rolling validation period of 175 days selected the ridge penalty for each delay. After a seven-day gap, the evaluation covered all 184 days from July through December 2012. Each forecast used a fresh fit with training-only scaling. Previously evaluated days entered later fits once their reports became available.

## Daily errors in rental counts

| Delay in days | Penalty | Ridge MAE | Ridge RMSE | Matching weekday MAE |
|---:|---:|---:|---:|---:|
| 0 | 10 | 778.9 | 1120.6 | 1129.8 |
| 1 | 10 | 899.9 | 1291.2 | 1129.8 |
| 3 | 1 | 967.6 | 1387.6 | 1129.8 |
| 7 | 10 | 1023.4 | 1443.8 | 1158.5 |

Mean absolute error (MAE) gives each unit of error equal weight. Root mean squared error (RMSE) puts more weight on large misses. The baseline stays identical through day three because last week's matching weekday is still available.

## The aggregate hides reversals

Each entry gives ridge MAE followed by matching-weekday MAE. Each day receives equal weight in the overall result.

| Month | Immediate | One day | Three days | Seven days |
|---|---:|---:|---:|---:|
| July | 651.5 / 955.7 | 698.5 / 955.7 | 732.1 / 955.7 | 707.1 / 866.9 |
| August | 577.9 / 533.5 | 638.2 / 533.5 | 593.0 / 533.5 | 619.8 / 645.9 |
| September | 794.3 / 920.5 | 887.1 / 920.5 | 978.6 / 920.5 | 1049.3 / 867.3 |
| October | 1119.9 / 1400.3 | 1255.3 / 1400.3 | 1307.0 / 1400.3 | 1283.6 / 1337.3 |
| November | 664.4 / 1571.5 | 768.9 / 1571.5 | 821.4 / 1571.5 | 974.4 / 1558.6 |
| December | 862.2 / 1404.6 | 1146.7 / 1404.6 | 1369.2 / 1404.6 | 1505.2 / 1678.4 |

In August the immediate-report baseline beat ridge by 44.4 rentals per day. In December the gap between the two extreme ridge policies reached 643.0. Switching models using those months after seeing their errors would require a fresh evaluation.

The interval uses 5,000 circular resamples of paired daily error differences. It conditions on this particular series and fitted forecasts. Long seasonal effects, tuning uncertainty and changes across cities remain unresolved. The delay changes both inputs and labels together. Separating their contributions would require another experiment.

## Exploratory follow-up after viewing the scores

What if current counts are available for prediction but the fitting pipeline trails by seven days? Holding the penalty at 10, the same value selected for both endpoints, this intermediate policy produced an MAE of 798.0. Delaying the training labels alone added 19.1 rentals of absolute error per day. Delaying the feature history as well added 225.4. The latter step increased absolute error on 131 of the 184 days.

This comparison assumes separate reporting paths. It measures changes in a specific order and cannot uniquely attribute interactions. All three policies refit each day. Operationally, the middle policy could use a live count feed for inputs while waiting for completed records to enter training. This scenario was designed after seeing the scores and reuses the same evaluation dates.

A later [four-policy comparison](factorial-study.md) changes the order of the delays and checks the interaction.

## Reproduce

Extract the forecast bundle and run these commands inside its directory. Both commands with -S use only the Python standard library. The remaining commands use NumPy (tested with Python 3.9 and NumPy 2.0.2). Forecasting rewrites predictions.csv and scores.json. The JSON includes the full penalty grid and monthly RMSE.

```text
python -S check.py
python -S replay.py
python -m unittest discover -s . -q
python forecast.py
python followup.py
python factorial.py
python -S check.py
```

The replay script independently refits all 736 daily models using the selected penalties. It maintains sums of products in the original feature units, weights each penalty by its training variance, and solves the resulting system by Cholesky factorization. It compares each forecast to the saved prediction within 0.000001 rentals. It also repeats penalty selection on 175 validation dates, using only data through June 23. The bootstrap interval still relies on the primary implementation.

The independent arithmetic check covers the calendar cutoffs, matching weekday, observed totals and error metrics. Tests also replace all hidden outcomes with extreme values and compare a separate least-squares formulation. The resampling interval is regenerated by forecast.py.

Data credit for daily.csv and derived results: Hadi Fanaee-T (2013), [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The extract retains dteday, holiday and cnt from day.csv. Predictions and error summaries are new calculations. See the protocol for the original archive, digest and related GitHub work.
