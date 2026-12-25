# DemandForecast · 晚报一周，预测会差多少

[English](README.md) · [交互图表](https://zaki-zzz.github.io/DemandForecast/) · [下载 v0.2.0](https://github.com/zaki-zzz/DemandForecast/releases/tag/v0.2.0)

每天预测自行车租赁量时，只让模型看到当日已经上报的记录。在华盛顿的模拟中，数据晚到七天，日均绝对误差增加了 **244.5 次租赁**。

另一组实验把影响拆成两部分，分别延迟预测时输入的数据和训练时可用的记录。依次删除连续日期区间后，819 个窗口中输入延迟和训练延迟的误差增量之差始终为正。这些区间互相重叠。[敏感性分析](influence.md)

![上报延迟与预测误差](study.png)

## 本地复现

在仓库根目录依次运行。前两步只用 Python 标准库，先检查已有指标，再独立重算逐日预测。安装 NumPy 后运行测试，末步重算删除窗口分析。用浏览器打开 `index.html` 查看离线图表。

~~~sh
python -S check.py
python -S replay.py
python -m pip install numpy==2.0.2
python -m unittest discover -v
python -S influence.py
~~~

## 如何读结果

[华盛顿实验](demand-study.md)与[首尔复现](seoul-study.md)分别记录 UCI 数据来源、转换方式和 CC BY 4.0 数据条款。[析因实验](factorial-study.md)说明怎样分开比较两类延迟。上报延迟由实验模拟，比较城市时还要考虑样本时期和需求结构的差异。

开发使用 AI 辅助。研究结果尚未发表。代码采用 MIT 许可。
