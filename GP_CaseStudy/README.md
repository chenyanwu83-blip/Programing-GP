# A 的湿度部分交接

Letian，我这边把 A 负责的湿度部分和运行结果放在这个文件夹里了。后续合并用这一版就好，之前 `case_study/` 下的月度湿度表和柱状图先不要沿用。

这次交付包括：18 个区 2025 年日最高湿度的 GET 获取、每个月的平均值和柱状图，以及第二阶段地图要用的年度湿度结果。AQHI 和 Folium 地图还没合进来，所以这份 Notebook 目前只是 A 模块，不是最终提交版。

## 怎么运行

1. 在 Jupyter 中打开 `GP_CaseStudy/Case_Study.ipynb`，工作目录保持在 `GP_CaseStudy/`。
2. 当前内核需要 `pandas`、`matplotlib`、`requests`。如果缺包，可以在 Notebook 里用 `%pip install pandas matplotlib requests` 安装。
3. 保持联网，重启内核后从上到下全部运行。程序每次会真实请求 Open-Meteo，结果写到 `A_outputs/`。

`data/` 也一起放进来了，方便你拉下来直接核对路径。它包含课程提供的地区、站点和 AQHI 数据，不代表 A 模块已经处理了 AQHI。

## 文件对应

| 文件 | 用途 |
| --- | --- |
| `Case_Study.ipynb` | A 的完整湿度代码，分成 C1–C10 |
| `A_outputs/humidity_monthly.csv` | 216 条地区月均值，字段为 `name, month, mean_day_max_rh` |
| `A_outputs/phase1_humidity.png` | 12 个月、每月 18 区的柱状图 |
| `A_outputs/humidity_annual.csv` | 给地图接入的 18 区年度湿度结果 |
| `A_outputs/humidity_daily.csv` | 365 天 × 18 区的每日最高湿度，方便复算 |
| `A_outputs/humidity_raw_responses.json` | 本次 API 原始响应，供查数用；程序不会用它代替下次 GET |

年度表的字段保持之前约定：

```text
name, latitude, longitude, annual_mean_day_max_rh
```

合并时按 `name` 匹配地区，不要按行号拼。年度值是直接对全年每日最高湿度求平均，没有把 12 个月均值简单再平均。

## 核对过的结果

这版计算逻辑与已经从新内核完整运行通过的 A 模块一致，只调整了注释和空行；当前 Notebook 保存的各步输出没有报错。交付前又根据这里的每日表重新算了 216 个月均值和 18 个年均值，全部一致。

十一月可以先看这三个值：

- North：80.9666666667%
- Tai Po：80.9666666667%
- Wan Chai：75.5666666667%

之前交付的月度表里，每个月 18 区都用了同一个数值；这版已经按各区自己的每日数据重新统计。不过有些地区在 API 中确实会返回相同的序列，所以不是要求每根柱子都不同，还是以各区原始响应和复算结果为准。

## 后面怎么接

你那边先把 AQHI 的空值处理修一下：`read_csv()` 读进来的空白会是 `NaN`，清洗函数需要明确把它转成 0，不能只判断空字符串。`aqhi_processing.py` 和 `build_notebook.py` 里的对应逻辑都要同步。当前 Daily Max 数据没有空白，因此已核验的 18 站年度 AQHI 结果没有受这个问题影响，但代码规则还是要补齐。

地图可以接这里的 `A_outputs/humidity_annual.csv`。等你把修复版和运行说明 push 后，我再复核 AQHI、接上两部分，最后一起从新内核跑完整流程，检查图和地图弹出框。

整合完成后再确定最终文件，按两个学号命名，并在 12 月 6 日前完成 Moodle 提交，保留后面三天余量。这次 GitHub push 只是模块交接，不算课程已经提交。

2026-11-29
