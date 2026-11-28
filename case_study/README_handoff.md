# 交接说明（成员 B → 队友 A / 全组）

编制日期：2026-11-21。对应《双人分工与时间线执行方案》B1–B8 及 A 线草稿。

## 交付物清单

| 文件 | 说明 | 对应任务 |
|---|---|---|
| `../case_study.ipynb` | **最终单文件 Notebook**（项目根目录），9 格按方案运行顺序：导入→读坐标→GET 湿度→月度图→年度湿度→AQHI 清洗统计→folium 地图。已在干净内核从头执行通过（0 错误） | A6/B6 |
| `aqhi_annual.csv` | 18 站年度结果：name, latitude, longitude, annual_mean_day_max_aqhi | B4 |
| `humidity_monthly.csv` | 18×12 月度湿度：name, month, mean_day_max_rh | A4 |
| `humidity_annual.csv` | 18 区年度湿度：name, latitude, longitude, annual_mean_day_max_rh | A4 |
| `case_study_map.html` / `phase1_humidity.png` | 地图与柱状图成品预览 | A5/B5/B6 |
| `aqhi_processing.py` 等 | 模块化开发与复核脚本（最终 notebook 已内联同等逻辑，不依赖这些模块） | B1–B3 |
| `check_independent.py` | **独立抽算脚本**（纯 csv，无 pandas）——A 复核 AQHI 的入口 | A7 |
| `cache/` | 仅开发期缓存的 API 原始响应；最终 notebook 是真实 GET | 风险条款 |

## 正确性锚点（比"跑通"更强的证据）

- **Sha Tin 年度 AQHI = 4.1068493150684935**，与作业 PDF 弹窗样例**逐位一致**
- **Kowloon City 年度湿度 = 90.53150684931506**，与作业 PDF 弹窗样例**逐位一致**
- 独立复算（另一套逻辑）18 站全部一致，365 天无缺、无重复
- 地图 18 蓝 + 18 红，弹窗值与统计表一致

## 统计口径（双方已按此实现）

1. mean day-max：先取每日最大值再求平均；年度值**直接对 365 个日值求平均**，不是 12 个月均值的不加权平均
2. AQHI 只用 `Daily Max` 行，不与小时行混合
3. 清洗：删 `+`/`*`；空值填 0；仅装饰格（如 `*`）按空值处理填 0；Date 空格延续上一行日期，不填 0
4. `relative_humidity_2m_max`（不是 mean 字段）

## 已知问题（需老师确认）

数据中存在 **171 处 `-` / `-*`**（作业文本未定义）。当前按 `DASH_POLICY = "zero"`（当缺失填 0）实现，
开关集中在 `aqhi_processing.py` 顶部与 notebook 第 6 格，老师回复后一键切换。邮件草稿见下。

## 给 A 的复核入口

- AQHI 数字：跑 `python check_independent.py`（应全 PASS 且两个锚点 True）
- 湿度参数：查 `humidity_fetch.py` 的 `params`（latitude/longitude/start_date/end_date/daily）
- 最终整合以根目录 `case_study.ipynb` 为基础修改，改后 `jupyter nbconvert --to notebook --execute --inplace case_study.ipynb` 完整复跑

## 邮件草稿（发老师，主题建议：CDS532 Case Study AQHI 数据中 "-" 值的含义）

> 老师您好：我们在处理 2025 年 AQHI 月度 CSV（如 202501_Eng.csv）时，发现部分数值为 "-" 或 "-*"（全年共约 171 处）。
> 作业说明只规定删除 "+" 和 "*"、空值填 0，未说明 "-" 的含义。请问应将其视为缺失值填 0，
> 还是视为当日数据无效（不计入该站平均值）？目前我们暂按"填 0"处理，收到您的回复后会立即调整。谢谢！

## 提交前待办（人工作业）

1. `case_study.ipynb` 与 `asg3/asg3.ipynb` 第 1 格填真实姓名/学号
2. PA3 重命名 `<你的学号>_asg3.ipynb`（11-30 23:59 前）
3. 案例研究重命名 `<学号1>_<学号2>_case_study.ipynb`（内部红线 12-06）
