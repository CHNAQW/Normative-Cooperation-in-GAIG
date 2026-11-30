# 复算主题情感结果 · Reproducing the sentiment results

下载并解压整个仓库，在含有 `Data/` 和 `replication/` 的目录运行脚本。Python 3.8 或更高版本自带全部计算所需的库。文件下载后即可离线使用，无需微词云会员、账号或 Excel。

Download and extract the repository. Run the script from the directory containing `Data/` and `replication/` using Python 3.8 or later. The calculations run offline with the standard library.

**Windows**

```powershell
py -3 replication/reproduce_sentiment.py
```

**macOS / Linux**

```sh
python3 replication/reproduce_sentiment.py
```

| 可选参数 / Option | 用途 / Effect |
|---|---|
| `--topics-only` | 仅从 CSV 生成主题、行为体和类别三张结果表。Generate the three topic-based tables using only CSV inputs. |
| `--plot` | 另存九个分图为 `figure2_from_public_topics.png`。Add the nine-panel figure. Install Matplotlib once with `py -3 -m pip install matplotlib` (Windows) or `python3 -m pip install matplotlib` (macOS/Linux). |
| `--out PATH` | 指定结果目录，默认为当前目录的 `results/`。Select the output folder. |
| `--data-dir PATH` | 指向仓库中 `Data/` 的本地副本。Read an alternative local copy of the data directory. |

## 输出 / Outputs

| 文件 / File | 行数 / Rows | 内容 / Contents |
|---|---:|---|
| `topic_sentiment.csv` | 114 | 主题中英文名、源表行号、概率、情感均值、极值、重算加权情感值及与源表的差额。One record per topic, with bilingual labels, source row, inputs, recomputed score and residual. |
| `actor_summary.csv` | 6 | 各行为体的主题数、正值／零值／负值主题数、概率合计、极值和加权主题情感合计。Actor summaries of the topic inventory. |
| `category_sentiment.csv` | 48 | 表 5 中实际出现的“类别 × 行为体”组合。每行列出成员主题的原始行号，其中 37 行对应图 2 的九个分图。Observed category–actor pairs, including the 37 pairs plotted in Figure 2. |
| `project_topic_check.csv` | 114 | 由项目独立核对的归属段落数、英文主题情感均值及极值、中文主题概率。Project-derived checks against the released topic inputs. |
| `table6_paragraph_check.csv` | 6 | 并列展示表 6 报告值和按段落复算值。Reported Table 6 values beside statistics calculated from archived paragraphs. |

CSV 使用带 BOM 的 UTF-8 编码，可直接用电子表格软件打开。缺失的计算值留空。主题表保留全部 114 行，包括未列入表 5 比较类别的 48 个主题。All CSVs use UTF-8 with BOM. A blank computed field indicates an unavailable or inapplicable calculation.

## 中文说明

**逐主题复算。** 脚本按“行为体＋主工作表行号”关联情感表和中英对照表。美国第 2 行“社会协同”和第 4 行“社会协作”的英译相同，仍分别计算。对每个主题，以情感均值乘以主题概率得到加权情感值。114 个结果分别与行为体分表和综合表的公开数值核对，绝对容差为 `1e-12`，并校验每个行为体的主题概率之和。以加拿大“稳健性”为例，`0.39 × 0.0968516867984785 ≈ 0.0377721578514066`。读者也可在任一行为体的中文工作簿主表中用 `=E2*I2` 核验第 2 行。各行为体的加权主题情感合计列在 `actor_summary.csv`，表 6 的段落统计另列。

**项目核验。** 脚本直接读取本地项目保存的段落—主题概率矩阵，按每行最大概率确定所属主题。114 个主题的归属段落数均与分表“条数”一致。对于五个英文行为体，先将归属段落的 `compound` 分数取至两位小数，对互异分值各计一次，再求平均并保留两位，即可核对全部 94 个主题的公开情感均值。第一步恰逢半分时取较大的值，均值按四舍五入处理。中国 20 个主题的概率可用项目保存的段落词数 `cut_length` 加权各段落的主题概率得到。主题模型和段落情感分类沿用项目保存的结果，中文主题情感均值沿用公开的人工处理值。

英文主题的段落极值另与源表逐项对照。两端均一致的有 91 个主题，负极值存在差异的是欧盟第 6 行及美国第 9、13 行，可筛选 `extrema_match=0` 查看。中国分表的“人工智能体系建设”“个人数据保护”“风险控制”三行，公开均值高于该行公开正极值，已在 `topic_sentiment.csv` 中用 `mean_outside_reported_extrema=1` 标记。复算保留源表数值。

**表 5 与图 2。** 分类对照按论文表 5 将 66 个公开主题归入 14 类，逐项列出行为体、源行号、工作簿标签和正文用名。其余 48 个主题在主题明细中保留，类别栏为空。同一行为体在同一类别中包含多个主题时，按下方公式汇总，区间两端取成员主题已公开极值中的最小值和最大值。图中三角标记的十倍放大仅用于展示。[表 5 分类对照](table5_topic_map.csv)

论文排版中两条类别公式的右端相同。脚本将图例中的叉号和三角分别按“主题均值的加权平均”和“主题加权情感值的加权平均”计算，完整数值列在类别表中。例如加拿大“风险”类的叉号为 0.253，三角横坐标为 0.377，与原图显示一致。按当前公开表重绘仍有差异。图 2-9 中国“教育与人才”的均值和三角横坐标分别为 0.417540 和 0.237085，原图标注为 0.35 和 0.199。

**表 6。** 比较时采用项目中全部段落的 `compound` 分数，包括未进入主题模型的段落。正负极值先各保留两位，再相减得到表中差值。段落分数的算术平均保留三位后，与论文“平均值（加权）”列逐行对照。欧盟、美国、加拿大、联大和 UNESCO 的四项统计量均吻合。中国尚缺逐段人工赋值，核验表保留报告值，复算栏留空。[表 6 报告值](table6_reported.csv)

联大最终项目包含 185 条段落分数，其中 175 段进入 15 主题模型。文件内模型标签使用关键词，最终中英文命名取自行为体分表。脚本按主题序号核对，15 个主题的归属段落数、情感均值及正负极值均一致。早期 18 主题项目保留用于版本对照。[联大最终项目](../Data/UNGA/un%28new_renamed%29.wcyengtopic) · [联大主题中英对照](../Data/UNGA/Topic_Labels_Bilingual.csv)

## Equations and checks

For topic $k$, let $p_k$ be its released probability and $s_k$ its released mean sentiment. The topic contribution is $S_k=p_k s_k$. For the topics of one actor in category $C$, the plotted coordinates use the following definitions.

$$
P_C=\sum_{k\in C}p_k,\qquad
\mu_C=\frac{\sum_{k\in C}p_k s_k}{P_C},\qquad
W_C=\frac{\sum_{k\in C}p_k S_k}{P_C}.
$$

The cross is at $\mu_C$ and the triangle is at $10 W_C$. The ends of the interval are the lowest and highest published extrema among the group's topics. The two category formulas in the typeset manuscript have identical right-hand sides. The implementation uses the figure legend to distinguish the two measures and exposes both calculations. The Table 5 map connects 66 topics to 14 categories and includes the original Chinese label and the label used in the manuscript. [Table 5 membership](table5_topic_map.csv)

**Topic tables.** The script joins each actor's sentiment export to its bilingual labels by original worksheet row and checks the English label against both exports. This preserves the two US topics translated as “Societal collaboration”. It checks each weighted score against the actor and consolidated exports and each actor's probability sum against one, using a `1e-12` absolute tolerance. Positive, zero and negative topic counts use the sign of the published mean. The actor-level sum of topic contributions and the Table 6 paragraph measure are reported in separate files.

**Project-level checks.** The maximum entry in each archived paragraph–topic probability vector gives its topic assignment. Counts agree for all 114 topics. For all 94 English-language topics, averaging the distinct two-decimal paragraph `compound` values for each topic reproduces the published mean at two decimals. The score bins use nearest-cent rounding with ties toward the larger value, and the final mean uses round-half-up. Both topic extrema agree for 91 of the 94 topics. The EU at source row 6 and the US at rows 9 and 13 have different lower endpoints. For China's 20 topics, the paragraph-length-weighted average of the archived probabilities, using `cut_length`, reproduces each released topic probability. The saved model and paragraph scoring results are inputs to these checks.

**Differences visible in the topic data.** China's mean is above the reported positive extreme at source rows 8, 13 and 18. These rows are flagged in the topic output. The optional plot reflects the released data. For China in Figure 2-9 the resulting cross and triangle are 0.417540 and 0.237085, compared with the original figure's 0.35 and 0.199. A spot check in Figure 2-3 gives 0.253 and 0.377 for Canada's risk category, matching the displayed markers.

**Table 6.** The script takes the extrema and arithmetic mean of all stored paragraph `compound` scores for each English-language actor. Subtracting the two-decimal endpoints gives the displayed range. The three-decimal paragraph mean matches the column headed “Weighted mean” for all five English-language actors. China's manual paragraph scores are unavailable, so the computed cells for that actor are empty. The final UNGA file contains 185 scored paragraphs and 175 modelled paragraphs across 15 topics. Its topic counts, rounded score-bin means and extrema match the 15-topic worksheet in source-row order. [Reported Table 6 values](table6_reported.csv) · [Final UNGA project](../Data/UNGA/un%28new_renamed%29.wcyengtopic)
