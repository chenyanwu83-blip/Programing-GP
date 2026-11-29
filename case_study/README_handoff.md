# 交接说明（成员 B → 队友 A / 全组）

编制日期：2026-11-21。对应《双人分工与时间线执行方案》B1–B8 及 A 线草稿。

## 更新（2026-11-29，对 GitHub 上 A 交接的响应）

收到 `GP_CaseStudy/` 的 A 线交接（README + Case_Study.ipynb + A_outputs），已全部核验：

1. **数据互证通过**：A 的年度/月度湿度与我们 GET 结果逐位一致（18 区年度 diff=0；216 行月度 diff=0）。
   A 的 C1–C10 notebook 参数核对无误（同端点、同 daily 字段、显式 timezone=GMT），0 错误输出。
2. **A 指出的两处问题均属实，已修复并复跑**：
   - 月度表 bug（此前 216 行里 18 区共用同一序列，B 线 `humidity_fetch.py` 推导式误用循环残留变量）
     → 已修复，重生成 `humidity_monthly.csv` 与 `phase1_humidity.png`，现与 A 的 `A_outputs` 完全一致；
     **最终 `case_study.ipynb` 的柱状图本就按区直算（不经月度 CSV），不受此 bug 影响，已再次复跑确认**；
   - 清洗函数 NaN 缺陷（`read_csv` 空白格为 NaN，`float('nan')` 会绕过空串判断）→ `clean_aqhi_value`
     已加 `pd.isna` 显式转 0，模块与最终 notebook 第 6 格同步修复，干净内核复跑 0 错误、
     两官方锚点值仍逐位命中。
3. **待办流转**：请 A 按其 README 计划继续——复核本修复版 AQHI → 接入 `humidity_annual.csv`（或
   `A_outputs` 同值版）→ 合并两阶段 → 新内核完整复跑。当前 Daily Max 行无空白，18 站年度 AQHI 数值
   不受 NaN 缺陷影响，无需重算。`-`/`-*` 仍按填 0 实现，等老师回复。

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

## 运行说明（B 线修复版，2026-11-29）

**A. 跑最终两阶段 Notebook（推荐入口）**
1. 项目根目录（含 `data/` 的那层）启动 Jupyter，打开 `case_study.ipynb`
2. 依赖：`pandas`、`requests`、`matplotlib`、`folium`、`jupyter`（缺就用 `%pip install pandas requests matplotlib folium`）
3. Restart Kernel → Run All，保持联网（湿度是真实 GET，18 次请求约 20–40 秒）
4. 产物：notebook 内嵌 3×4 柱状图 + 根目录 `case_study_map.html`（18 蓝 + 18 红）
5. 验收锚点：地图弹窗应含 `90.53150684931506`（Kowloon City 湿度）与 `4.1068493150684935`（Sha Tin AQHI）

**B. 只复核 AQHI 数字（不跑 API）**
```
cd case_study/
python b1_check_files.py      # 12 文件 / 18 站列名 / 365 Daily Max，全 PASS
python b3_b4_annual.py        # 生成 aqhi_annual.csv（18 站年度表）
python check_independent.py   # 纯 csv 独立复算，应全 PASS 且两个锚点 True
```

**C. 给 A 的合并要点**
- 湿度整合以 `GP_CaseStudy/A_outputs/humidity_annual.csv` 为准（与 B 线 `humidity_annual.csv` 逐位相同，用哪个都行）
- AQHI 接入：`aqhi_annual.csv` 或 notebook 第 6–7 格逻辑
- 地图：notebook 第 8 格 / `map_build.py`，**全部按 `name` merge**（district/station 坐标文件不按行号拼）
- 最终合并版放项目根目录（`data/` 在同级），运行顺序按分工方案：导入→坐标→GET→月度图→年度湿度→AQHI→地图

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
