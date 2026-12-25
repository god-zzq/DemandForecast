# Which delay matters more?

Exploratory analysis after seeing the main results · AI-assisted · unpublished

An earlier comparison withheld the most recent week of training labels first, then delayed the inputs used for prediction. This left a question unanswered. Would delayed inputs still look more consequential if they were changed first?

## Four reporting policies

Every policy uses the same 184 dates, the same 16 features, the same expanding training window start and the same penalty of 10. A delay of zero includes reports through yesterday. Seven days means that yesterday and the previous six days are unavailable. Each historical feature row obeys the input policy for its own forecast date.

| Training labels | Current inputs | Inputs delayed seven days |
|---|---:|---:|
| Current | 778.9 | 991.7 |
| Delayed seven days | 798.0 | 1023.4 |

Entries are mean absolute errors in rentals per day. The newly added combination at top right represents a stale feature store with a current label feed. The model can learn from yesterday's outcome, but it must predict using inputs ending eight days before each target. The baseline dataset contains only one series. Separate feeds are simulated.

## Change the order

| Change | MAE increase | Paired block interval | Days with higher error |
|---|---:|---:|---:|
| Delay fitting labels with current inputs | 19.1 | 0.4 to 47.9 | 110 |
| Delay fitting labels with stale inputs | 31.7 | 14.7 to 51.6 | 128 |
| Delay inputs with current fitting labels | 212.8 | 96.0 to 366.1 | 125 |
| Delay inputs with stale fitting labels | 225.4 | 109.1 to 375.0 | 131 |

Delaying the inputs had the larger average penalty in both comparisons. The difference between the two input penalties was **12.6 rentals per day**. Equivalently, subtracting the fitting penalty under current inputs from the fitting penalty under stale inputs gives the same interaction before rounding.

The paired interval for that interaction ran from **−3.7 to 29.9**. It includes zero. The magnitude and direction of an interaction remain uncertain. Computing the difference for each day before resampling preserves the pairing. All intervals use 5,000 circular resamples of seven-day blocks, seed 419, with the 2.5th and 97.5th percentiles reported. They describe these fitted predictions on one historical series. They do not account for the choice to add this analysis after inspection.

Both paths have the same endpoints and an overall change of 244.5. The two paths reuse the same four error series. They provide a check on the order of comparison without adding new observations. Decisions about investing in a live feature service would require operational costs, actual report times and another evaluation period.

## Check the arithmetic and the fitting code

Extract the forecast bundle. Run the following commands in order. The first uses only the Python standard library. The other commands require NumPy.

```text
python -S replay.py
python forecast.py
python followup.py
python factorial.py
python -m unittest discover -s . -q
```

The replay withholds all data after June 23 during validation. It independently recomputes 3,500 fits, 20 validation MAEs and the four selected penalties. It then checks the primary forecasts. The crossed comparison uses both standardized regression and a separate solver based on sums of products in original units. All 736 policy-day predictions agree to within one millionth of a rental. Three policies reproduce the earlier comparison. The four columns overlap with earlier work and must not be added to the primary forecast count as new test observations.

Data adapted from Hadi Fanaee-T (2013), [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Only calendar dates, holiday flags and counts were retained. Forecasts and error differences are derived quantities.
