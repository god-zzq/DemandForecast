# DemandForecast

Measure how delayed reporting affects daily bike rental forecasts. Replay each forecast with only the counts available on its issue date.

```mermaid
flowchart LR
    Daily[Daily counts] --> Cutoff[Reporting cutoff] --> Models[Weekday and ridge forecasts] --> Errors[Paired errors]
```

## Run from the repository root

```sh
python -S check.py
python -S replay.py
python -m pip install numpy==2.0.2
python -m unittest discover -v
```

[Washington study](demand-study.md) · [Seoul replication](seoul-study.md) · [Factorial comparison](factorial-study.md)

中文指南：运行第一条命令核对指标，第二条独立重算预测。延迟为模拟条件，不能将城市间的差异归因于单一因素。

Code under MIT. The two linked city studies credit UCI sources, transformations and CC BY 4.0 terms for the data. No live API required.

AI-assisted development. Research results are exploratory and unpublished.


[Contiguous date deletion analysis](influence.md)
