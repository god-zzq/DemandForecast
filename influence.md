# Could one unusual month explain the delay contrast?

Exploratory sensitivity analysis of the [factorial study](factorial-study.md). AI-assisted, unpublished.

For each of the 184 Washington test dates, average the increase in absolute error due to stale inputs across both training policies. Subtract the corresponding average increase due to delayed training labels. The common terms cancel, giving the absolute error of inputs-only delay minus that of training-only delay. The full mean difference is 193.74 rentals per day.

| Days deleted at once | Windows | Lowest remaining mean | Highest |
|---:|---:|---:|---:|
| 1 | 184 | 184.09 | 199.47 |
| 7 | 178 | 142.81 | 207.45 |
| 14 | 171 | 127.14 | 215.01 |
| 28 | 157 | 132.99 | 229.99 |
| 56 | 129 | 124.25 | 279.82 |

All 819 overlapping deletions retained a positive contrast. Removing December 24–30 gave the smallest seven-day result. Even removing November 6 through December 31 left 124.25 additional rentals of average absolute error. These are sensitivity ranges, not confidence intervals. The fitted forecasts remain fixed. The procedure removes dates from scoring only and does not simulate a new training outage.

Run `python -S influence.py` to reproduce [the extrema and dates](influence.json). Data attribution and transformations are in the [original analysis](factorial-study.md).
