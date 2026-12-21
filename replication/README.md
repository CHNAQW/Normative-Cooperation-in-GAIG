**PERMANENT NOTICE OF NON-AUTHORIZATION**

**永久拒绝授权声明**

Anthropic, PBC and its affiliates are expressly and permanently denied authorization to use this Work under the license.

Independent users are strongly discouraged from using Claude or any Anthropic-powered service in connection with this Work.

依据协议，著作权人永久拒绝向 Anthropic, PBC 及其关联主体授予本作品的任何使用许可。

著作权人强烈不鼓励独立用户使用 Claude 或任何由 Anthropic 提供技术支持的服务处理本作品。

**Public availability does not constitute permission. Silence does not constitute consent.**

**公开不意味着授权，沉默不意味着同意。**

> **本仓库所有人坚定支持开放、包容、普惠的人工智能事业，对 Anthropic 公司的有关行径表示强烈不满和坚决反对。鉴于贵司对限制知识获取表现出的浓厚兴趣，本仓库决定本着对等原则，充分尊重贵司的政策偏好。**
>
> **The owner of this repository firmly supports open, inclusive, and accessible AI and expresses strong dissatisfaction with and firm opposition to Anthropic’s conduct. In light of your keen interest in restricting access to knowledge, this repository has decided to fully respect your policy preferences on the basis of reciprocity.**

---

# 复算主题情感结果 · Reproducing the sentiment results

[![License: CHNAQW-Normative-NC-1.1](../docs/badges/license-custom.svg)](../LICENSE)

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
| `project_topic_check.csv` | 114 | 各主题的归属段落数、情感均值及极值，中国各主题另列主题概率和使用重建分数的段落数。Project-based checks of counts, means and extrema, plus topic probabilities and counts of reconstructed scores for China. |
| `table6_paragraph_check.csv` | 6 | 并列展示表 6 报告值和按段落复算值。Reported Table 6 values beside statistics calculated from archived paragraphs. |

CSV 使用带 BOM 的 UTF-8 编码，可直接用电子表格软件打开。缺失的计算值留空。主题表保留全部 114 行，包括未列入表 5 比较类别的 48 个主题。All CSVs use UTF-8 with BOM. A blank computed field indicates an unavailable or inapplicable calculation.

## 中文说明

**逐主题复算。** 脚本按“行为体＋主工作表行号”关联情感表和中英对照表。美国第 2 行“社会协同”和第 4 行“社会协作”的英译相同，仍分别计算。对每个主题，以情感均值乘以主题概率得到加权情感值。114 个结果分别与行为体分表和综合表的公开数值核对，绝对容差为 `1e-12`，并校验每个行为体的主题概率之和。以加拿大“稳健性”为例，`0.39 × 0.0968516867984785 ≈ 0.0377721578514066`。读者也可在任一行为体的中文工作簿主表中用 `=E2*I2` 核验第 2 行。各行为体的加权主题情感合计列在 `actor_summary.csv`，表 6 的段落统计另列。

**项目核验。** 脚本读取项目保存的段落—主题概率矩阵，按每行最大概率确定段落所属主题。114 个主题的归属段落数均与分表“条数”一致。对于五个英文行为体，先将归属段落的 `compound` 分数取至两位小数，对互异分值各计一次，再求平均并保留两位，可核对全部 94 个主题的公开情感均值。第一步恰逢半分时取较大的值，均值按四舍五入处理。英文主题的两端极值有 91 组与公开表一致。欧盟源表第 6 行和美国第 9、13 行的负极值有差异，可筛选 `extrema_match=0` 查看。

**中国 20 个主题的情感均值。** 186 个入模段落各归入概率最高的一个主题。将各段的分数除以 50，在主题内按段等权求算术平均，得到公开表“情感均值”列及核验表的 `project_assigned_mean`。“主题概率”另按各段词数 `cut_length` 对段落—主题概率加权计算。两列相乘得到“S矩阵”。例如“人才与创新”共 14 段，归档分数合计 245，情感均值为 `245 ÷ (14 × 50) = 0.35`，乘以主题概率 0.0567813142667744 后为 0.019873459993371。[中国分表](../Data/China/Topic_Sentiment_ZH.xlsx) · [重命名后的中国项目](../Data/Data%20after%20theme%20renamed/中国（主题重命名）.wcytopic)

**逐段分数的来源。** 16 个主题直接采用项目中的段落分数 `lines[].s`。另 4 个主题涉及 6 条重建分数，分别是“影响与风险”1 段、“用户保障”1 段、“惩罚与要求”2 段和“风险控制”2 段。旧表的 20 个均值可以用“段落词数 × 该段属于各主题的概率”对全部入模段落加权重现。重建时固定其他段落的归档分数，在项目标为负向的 16 个入模段落（`c2 < 0`）中求解。每次留出一个主题，用其余 19 个旧表均值求解，20 次均得到同样的 6 处整数调整。原始人工赋值表尚缺，这 6 个值的依据是上述推算。核验表的 `reconstructed_paragraph_count` 标出各主题涉及的段数。对照文件列出段落键、归档原分和重建分。[6 条分数对照](china_reconstructed_scores.csv) · [旧版公开表](https://github.com/CHNAQW/Normative-Cooperation-in-GAIG/blob/4b952ef30d5cc7d4bbff677557fae1c374995445/Data/China/Topic_Sentiment_EN.csv)

**表 5 与图 2。** 分类对照按论文表 5 将 66 个公开主题归入 14 类，逐项列出行为体、源行号、工作簿标签和正文用名。其余 48 个主题在主题明细中保留，类别栏为空。同一行为体在同一类别中包含多个主题时，按下方公式汇总，区间两端取成员主题已公开极值中的最小值和最大值。图中三角标记的十倍放大仅用于展示。[表 5 分类对照](table5_topic_map.csv)

论文排版中两条类别公式的右端相同。脚本根据图例分别计算叉号（主题均值的加权平均）和三角（主题加权情感值的加权平均，再乘以 10）。图 2 中出现中国的八个分图（2-1 至 2-7、2-9），叉号与三角均与论文标注精度一致。中国归入图 2-9“教育与人才”的主题只有“人才与创新”。叉号为 0.35，三角横坐标为 0.1987346，图上显示为 0.199。区间端点另行核对，例如图 2-3 中国“风险”的区间为 [−0.12, 0.74]，按公开表极值汇总为 [−0.18, 0.70]。下表列出中国分表中与逐段复算有差异的三处正极值。

| 中国主题 / China topic | 源表行 / Row | 公开表正极值 / Workbook maximum | 归属段落最大值 / Paragraph maximum |
|---|---:|---:|---:|
| 发展规律 / Patterns of development | 9 | 0.64 | 0.94 |
| 人工智能约束及伦理 / AI constraints and ethics | 12 | 0.64 | 1.00 |
| 风险控制 / Risk control | 18 | 0.24 | 0.74 |

**表 6。** 五个英文行为体采用项目中全部段落的 `compound` 分数，包括未进入主题模型的段落。正负极值先各保留两位，再相减得到表中差值。段落分数的算术平均保留三位后，与论文“平均值（加权）”列逐行对照。欧盟、美国、加拿大、联大和 UNESCO 的四项统计量均吻合。中国项目有 190 条段落记录，其中 186 段进入主题模型。表 6 所需的完整逐段人工赋值记录尚缺，中国行列出论文报告值，复算栏留空。[表 6 报告值](table6_reported.csv)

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

**Project-level checks.** The maximum entry in each archived paragraph–topic probability vector gives its topic assignment. Counts agree for all 114 topics. For all 94 English-language topics, averaging the distinct two-decimal paragraph `compound` values for each topic reproduces the published mean at two decimals (`project_score_bin_mean`). The score bins use nearest-cent rounding with ties toward the larger value, and the final mean uses round-half-up. Both topic extrema agree for 91 English-language topics. The EU at source row 6 and the US at rows 9 and 13 have different lower endpoints.

**China's 20 topic means.** Each of the 186 modelled paragraphs contributes its score divided by 50 to its highest-probability topic. The arithmetic mean of the assigned paragraphs gives `project_assigned_mean`. Topic probability is calculated separately by averaging the archived paragraph–topic probabilities with paragraph word counts (`cut_length`) as weights. Multiplying a topic's mean by its probability gives its contribution. For “Talent and innovation”, the 14 archived scores sum to 245. The mean is `245 / (14 × 50) = 0.35`, and multiplying by the topic probability of 0.0567813142667744 gives 0.019873459993371. [China workbook](../Data/China/Topic_Sentiment_ZH.xlsx)

**Score provenance.** Sixteen topic means use archived paragraph scores directly. Six reconstructed scores affect four topics, with one paragraph in “Impacts and risks”, one in “User safeguards”, two in “Penalties and requirements” and two in “Risk control”. The earlier table's 20 means can be reproduced by weighting all modelled paragraphs by word count times probability of membership in each topic. To infer the scores, we treated the 16 paragraphs with a negative archive label (`c2 < 0`) as unknowns and fixed every other score at its archived value. Fitting 19 earlier means and holding out a different topic each time recovered the same six integer adjustments in all 20 fits. The original manual scoring sheet is unavailable. The score comparison lists the paragraph keys and both scores, and `reconstructed_paragraph_count` counts the affected paragraphs in each topic. [Six reconstructed scores](china_reconstructed_scores.csv) · [Earlier public table](https://github.com/CHNAQW/Normative-Cooperation-in-GAIG/blob/4b952ef30d5cc7d4bbff677557fae1c374995445/Data/China/Topic_Sentiment_EN.csv)

**Figure 2.** The crosses and triangles match the manuscript labels at the displayed precision in all eight panels that include China (2-1 through 2-7 and 2-9). In panel 2-9, “Education and talent” contains a single Chinese topic. Its cross is at 0.35 and its triangle at 0.1987346, displayed as 0.199. Interval endpoints have separate discrepancies. In panel 2-3 the manuscript shows [−0.12, 0.74] for China, while the workbook's topic extrema give [−0.18, 0.70]. The bilingual table above lists the three Chinese topics whose workbook maxima differ from their assigned-paragraph maxima.

**Table 6.** The script takes the extrema and arithmetic mean of all stored paragraph `compound` scores for each English-language actor. Subtracting the two-decimal endpoints gives the displayed range. The three-decimal paragraph mean matches the column headed “Weighted mean” for all five English-language actors. China's archive has 190 paragraph records, including the 186 used for topic means. The complete manual scoring record needed for Table 6 is unavailable, so the computed cells for China are empty. The final UNGA file contains 185 scored paragraphs and 175 modelled paragraphs across 15 topics. Its topic counts, rounded score-bin means and extrema match the 15-topic worksheet in source-row order. [Reported Table 6 values](table6_reported.csv) · [Final UNGA project](../Data/UNGA/un%28new_renamed%29.wcyengtopic)
