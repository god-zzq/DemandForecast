# Does a week of missing reports still matter in Seoul?

External dataset replication · AI-assisted · unpublished

With the ridge penalty fixed at 10, a simulated seven-day delay in both reporting streams raised mean absolute error by **1,027.6 rentals per day** in Seoul. The preselected direction matched the earlier [Bike Sharing study](demand-study.md). Its magnitude is city-specific. The evidence for which reporting stream matters more was less clear.

## What transferred

The [local protocol](seoul-protocol.md) was committed as 9fa1555 before computing Seoul scores. The previous city's results informed the questions, features and fixed penalty. Each model was fitted from scratch on Seoul history. There was no external registration.

The source contains 8,760 hourly records. We verified one observation for each hour, a consistent holiday flag within each date and 365 consecutive dates, then summed observed rentals by date. We withheld realized weather and operating status from the predictors. The outcome measures recorded rentals, including during service disruptions. It cannot estimate unsatisfied demand.

At the start of each day from June 1 through November 30, 2018, the model could use reports through yesterday or through eight days ago. These cutoffs applied separately to completed training labels and to predictors derived from earlier rental counts. For June 1 the delayed cutoff was May 24. The most recent available Friday for a delayed matching-weekday forecast was May 18.

Each fit used seven weekday indicators, the holiday flag, elapsed time, one annual sine and cosine pair, the latest count, trailing means over seven and 28 days, and two previous available counts for the target weekday. Forecasts were clipped at zero. The first training target was day 36. We standardized on the expanding training window and left the intercept unpenalized.

## Daily errors over 183 evaluation dates

All columns except the policy name are errors in rentals per day. The matching-weekday comparator uses the same feature cutoff as the ridge model.

| Delayed by seven days | Fixed MAE | Fixed RMSE | Weekday MAE | Tuned MAE | Tuned RMSE |
|---|---:|---:|---:|---:|---:|
| Neither | 5763.0 | 8174.0 | 7752.1 | 5915.5 | 8300.9 |
| Training labels only | 6010.7 | 8428.1 | 7752.1 | 6400.2 | 8738.2 |
| Input counts only | 6324.6 | 8570.8 | 8362.9 | 6522.2 | 8710.2 |
| Both | 6790.7 | 9095.3 | 8362.9 | 7353.8 | 9583.3 |

The tuning exercise used April 1 through May 24, a total of 54 validation dates ending a week before testing. All four policies selected 1 from the five candidate penalties. All four had higher test MAE than their fixed-penalty counterparts. The fixed analysis was designated primary before scores were computed.

## Paired changes in absolute error

| Contrast | Fixed change | Fixed interval | Tuned change | Tuned interval |
|---|---:|---:|---:|---:|
| Both minus neither | 1027.6 | 298.4 to 1800.2 | 1438.3 | 515.0 to 2431.1 |
| Inputs only minus labels only | 313.8 | −64.5 to 657.7 | 122.0 | −261.6 to 480.4 |
| Interaction | 218.4 | 18.9 to 441.9 | 346.8 | 87.6 to 617.9 |

The second contrast was positive in both analyses. Both intervals include zero, so the ranking of the two delays remains uncertain. The interaction is the error with both delays minus the two single-delay errors plus the error with neither. In this series, delays together were more costly in absolute error than the sum of their separate increases. The earlier [four-policy analysis](factorial-study.md) had an interaction interval spanning zero.

We computed differences within each day before drawing 5,000 circular resamples of seven-day blocks, seed 419. Intervals are the 2.5th and 97.5th percentiles conditional on the observed series. Resampling does not refit models, establish independence across seasons or adjust for the number of comparisons.

## Operating-day sensitivity

Of the 183 evaluation dates, 11 had fewer than 24 functioning hours. On the remaining 172 dates, fixed-penalty MAE was 4934.5 with neither delay, 5176.8 with delayed labels, 5562.8 with delayed inputs and 6063.5 with both. The overall increase was 1129.0. This calculation filters evaluation errors after fitting. Earlier training dates stay intact. Service status would not be known at prediction time.

Both cities showed increased error under the combined simulated delay. This replication concerns a rolling evaluation procedure. It does not establish an effect of real reporting delays, justify combining city totals or demonstrate transfer of learned coefficients.

## Reproduce

Extract the forecast bundle. Use Python with NumPy. Running seoul.py overwrites the Seoul prediction and result files only.

```text
python -m unittest discover -s . -q
python seoul.py
python -m unittest discover -s . -q
```

A separate solver uses raw feature moments and a variance-weighted penalty. It checks all 20 validation MAEs and 1,464 evaluation predictions against the standardized implementation to within one millionth of a rental. Both implementations operate on the same daily extract. The included tests also check that unavailable observations do not affect the forecast.

Data credit for seoul-daily.csv and derived outputs: S. Easwaramoorthy (2020), [Seoul Bike Sharing Demand](https://doi.org/10.24432/C5F62R), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The extract retains dates, daily sums, holiday indicators and the count of functioning hours. To rebuild it, download the original ZIP linked in the protocol and run `python -c "import seoul; seoul.extract('uci-seoul.zip')"` in the extracted bundle directory with the archive saved there.
