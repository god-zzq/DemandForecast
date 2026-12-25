# Forecasting when usage reports arrive late

Local protocol, 25 December 2026. Recorded before computing any demand scores. The column names, row count, calendar coverage and source hash were checked. Other projects have published results for this dataset. This protocol is not an external preregistration.

## Scope and prior work

Use Hadi Fanaee-T, [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository (2013), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use day.csv from the [UCI download](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip), SHA-256 a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be. Require one row per date from 2011-01-01 to 2012-12-31. The redistribution will include only dates, holiday flags and rental totals along with derived forecast outputs. Attribution must accompany them.

[Temporal regression](https://github.com/aaronfpl-dev/bike-sharing-temporal-regression) already addresses temporal validation. [Bike demand planner](https://github.com/Nadercr7/bike-demand-planner) compares hourly forecasts with a weekly baseline. Our exercise measures how a simulated reporting delay affects both available features and the most recent training label. No novelty or cross-project leaderboard claim.

## Forecast contract

Predict the total rentals for day t at its start. A delay d of 0, 1, 3 or 7 days means the last available total is t−1−d. Simulate one constant reporting policy throughout each run, including every historical training example. No observations of weather, casual or registered rentals, or target-day activity are inputs. Assume holiday flags and the calendar are known in advance.

The baseline uses the most recent available matching weekday. For each delay use a ridge model with an unpenalized intercept and nonnegative predictions. Features are weekday indicators, holiday flag, elapsed days, one annual sine and cosine pair with period 365.25, last available total, trailing 7 and 28 day means ending on the last available day, and the two most recent available matching weekdays. Standardize on training rows only with population standard deviation, replacing zero scales by one. Refit daily on expanding history, starting training targets at index 35 for every policy. Stop before any unavailable label, even when retraining during evaluation.

Choose one penalty per delay from 0.1, 1, 10, 100, 1000, minimizing mean absolute error on daily forecasts for January 1 through June 23, 2012. Break ties toward lower penalties. The seven-day gap allows all tuning outcomes to arrive by the first evaluation forecast. Evaluate all 184 days from July 1 through December 31, 2012, with no later tuning.

Primary outcome is the change in ridge mean absolute error from zero to seven days of delay. Also report root mean squared error, baseline mean absolute error and monthly breakdowns. Use 5,000 paired circular moving-block resamples of the daily absolute-error differences with seven-day blocks, seed 419, and report the 2.5 and 97.5 percentiles. This descriptive interval is conditional on the realized series and fitted forecasts. It does not account for all dependence or model selection. The historical data contain no actual report timestamps. Do not claim realized cost savings, future deployment or a causal effect.
