# donor-screen

[English](README.md)

提供编码区注释和常染色体 BED 时，一次运行同时比较两套供体和配对方案，默认推荐综合平衡方案。仅提供联合 VCF 和样品名单时采用稀有变异优先方案。

## Linux 安装

**Linux x86-64 版 0.2.16** 支持综合平衡筛选和已知疾病变异筛查。以下命令明确指定项目渠道和版本。

```bash
conda create -n donor-screen --override-channels \
  -c https://raw.githubusercontent.com/yzzzzz7/donor-screen/main \
  -c conda-forge -c bioconda --strict-channel-priority --no-default-packages \
  donor-screen=0.2.16
conda activate donor-screen
donor-screen --version
```

若想直接用 `conda install donor-screen`，可先在已激活的独立环境中配置渠道。以下配置仅适用于当前环境。

```bash
conda config --env --add channels bioconda
conda config --env --add channels conda-forge
conda config --env --add channels https://raw.githubusercontent.com/yzzzzz7/donor-screen/main
conda install donor-screen
donor-screen --version
```

已安装旧版的用户可运行 `conda update donor-screen`。仅使用 [Bioconda](https://anaconda.org/bioconda/donor-screen) 时，可安装的版本取决于官方发布进度（[更新申请](https://github.com/bioconda/bioconda-recipes/pull/73680)）。

安装时会自动获取 PLINK、bcftools、Java 和 R 等依赖，以及所需版本的 Beagle 和 RZooRoH。KING 亲缘关系由 PLINK 2 计算。[Bioconda 配方](https://github.com/bioconda/bioconda-recipes/pull/72231) 在 bioconda-recipes 中维护。参见 [Linux 安装测试](https://github.com/yzzzzz7/donor-screen/actions/workflows/public-vcf-smoke.yml)。

## 更新已知变异数据库

通过项目渠道安装 **0.2.16** 后，运行以下命令建立本地 OMIA 数据库：

```bash
donor-screen update-known-db --output omia-known.json
```

**更新提醒：**建议每月或开展新分析前重复运行一次该命令，以获取 OMIA 的最新数据。更新由用户**手动发起，不会自动更新**；下载的原始压缩包约 190 MiB。再次使用相同输出路径即可更新，分析结果会记录数据库校验值，便于追溯。

## 可直接运行的模拟数据示例

安装 donor-screen 0.2.16 后，在仓库根目录运行以下命令。示例使用模拟 VCF，计划引入 **2 个供体、繁育 3 个 F1 后代**，并针对每个亲本配对模拟 **50 个 F1 后代**以估计 FROH。

```bash
donor-screen test/input/synthetic-contrast.vcf.gz test/input/roles.tsv --froh-bed test/input/autosomes.bed --cds-sites test/input/synthetic-cds.tsv --froh-chr-set 1 -k 2 -n 3 -r 50 -t 2 --java-memory 2g --out demo-two-donors
```

**[测试 VCF](test/input/synthetic-contrast.vcf.gz)** · **[完整的 18 个配对 Excel 结果](https://yzzzzz7.github.io/donor-screen/05_pairwise/results.xlsx)** · [中英文示例报告](https://yzzzzz7.github.io/donor-screen/)

18 个配对的预期 F1 SNP 杂合率为 **14.7%–23.4%**。18 个配对的总 FROH 均大于零，其中 6 个配对的长片段 FROH（>1 Mb）大于零。稀有变异优先的双供体方案预计新增 **650.0** 个稀有等位基因，而高杂合率参考方案为 **147.5** 个。

示例使用人工构建的基因型与 CDS 注释，不代表真实种群的实证结果。完整配对工作簿保留全部 18 个配对，首列为 KING 系数，两个 FROH 指标均有结果。

## 比较两套方案

[下载两套方案的 Excel 对比表](https://yzzzzz7.github.io/donor-screen/01_selection/comparison.xlsx)

| 方案 | 供体 | 预计新增数 | F1 杂合率 | 近期 HBD | R | 总 FROH | 长 FROH |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 综合平衡（推荐） | Donor_02, Donor_03 | 447.5 | 18.23% | 1.014 × 10⁻⁹ | 48.79% | 24.83% | 0% |
| 稀有变异优先 | Donor_01, Donor_03 | 650.0 | 20.72% | 6.520 × 10⁻¹⁰ | 48.88% | 15.13% | 0% |

在这份模拟数据中，综合平衡方案的 R 较低，预计新增数和杂合率也较低，总 FROH 较高。两套方案的长片段 FROH 均为零。评分使用长片段 FROH，总 FROH 单独报告。

上面的命令一次完成两种筛选。打开 `report.html` 或 `01_selection/comparison.xlsx`，每个供体名额下的两行分别列出推荐的综合平衡方案和稀有变异优先方案，包括供体、配对、新增稀有等位基因种数、F1 杂合率、近期 HBD、R、总 FROH 和长片段 FROH。

两套方案共用亲缘和近期 HBD 限制以及同一批模拟结果。综合平衡方案在帕累托前沿上等权考虑新增稀有变异、F1 杂合率、R 和长片段 FROH，选择最大标准化差距最小的方案。R 可以高于无引入对照。稀有变异优先方案在预计新增种数相同时选择近期 HBD 较低者。

自动比较需要 `--froh-bed` 和 `--cds-sites` 或 `--cds-panel`。缺少任一类输入时采用稀有变异优先。`--balanced` 要求输入完整，`--rare-first` 单独运行原方案。明确指定 R 上限时沿用该限制。[方法详情](usage.md)

## 真实数据示例：欧亚猞猁

[查看详细方法、参数与耗时](test/eurasian-lynx.md#中文)

我们使用欧亚猞猁某种群的全基因组数据，展示 donor-screen 0.2.14 的供体筛选和已知变异筛查。样本角色为验证软件流程而临时指定。

| 数据与计算 | 内容 |
| --- | --- |
| 个体数 | 17 个：6 个受体、4 个候选供体、7 个参考样本 |
| 参考基因组 | 18 条常染色体，总长度约 23.15 亿 bp |
| 联合 VCF | 2,816,436 个双等位 SNP |
| 筛选规模 | 24 对受体与供体；6 种双供体组合；每个方案计划 3 个 F1 |
| FROH 模拟 | 每对受体与供体模拟 100 个 F1 |
| 计算资源 | Linux；分配 8 个 CPU 核心，申请 128 GiB 内存 |
| 运行时间 | 任务总计 3 小时 11 分 14 秒；软件主流程 3 小时 9 分 26 秒 |
| 内存峰值与累计 CPU 时间 | 67.9 GiB；13 小时 23 分 13 秒 |

| 预测指标 | 软件筛选方案 | 高杂合度对照方案 |
| --- | ---: | ---: |
| 3 个 F1 预计新增不同稀有等位基因数 | 1,915.75 | 1,291.75 |
| 平均 F1 SNP 杂合度 | 28.43% | 28.37% |
| 平均近期 HBD（比例） | 0.00000171 | 0.00000172 |
| 平均总 FROH（≥100 kb） | 49.47% | 49.11% |
| 平均长 FROH（>1 Mb） | 29.96% | 29.32% |

FGF23 筛查识别出一对均为杂合携带者的亲本，其 F1 获得两个变异拷贝的预测概率为 25%；另有 4 对因亲本基因型缺失而无法判断。该概率描述后代基因型。研究依据见 [Niehaus 等](https://doi.org/10.1038/s41559-026-03204-0)和 [OMIA](https://omia.org/OMIA003104/13125/)。此数据集中各配对的编码位点 R 值相同，输入来源正在核查，因此本比较暂不使用 R。

## 使用自己的数据

输入经过排序和质量控制的二倍体双等位 SNP 联合 VCF，以及以制表符分隔的样本角色表。

运行前，应去除在角色表所列全部样本中基因型均缺失的位点。这些位点对本次分析没有观测到的等位基因；当前版本遇到此类位点会停止运行。

| 输入文件 | 内容 |
| --- | --- |
| `joint.vcf.gz` | 受体、候选供体及其他参考样本的基因型 |
| `roles.tsv` | VCF 样本 ID 及其角色、常染色体列表、参考基因组长度和 KING 标记面板设置。参见[示例样本表](test/input/roles.tsv)。 |
| `autosomes.bed` | 常染色体全长坐标，用于可选的后代 FROH 预测，通过 `--froh-bed` 指定。 |
| `coding.tsv` | 与等位基因匹配、经过整理的 CDS 注释，用于可选的错义比例 R 计算，通过 `--cds-sites` 指定。 |

基础筛选计算预计新增稀有等位基因数、后代 SNP 杂合率和近期 HBD：

```bash
donor-screen joint.vcf.gz roles.tsv --out run1
```

如需计算 FROH 和 R，将上面示例命令中的输入路径替换为自己的文件。

| 参数 | 功能 |
| --- | --- |
| `-k 2` / `--donors 2` | 评估恰好引入 2 个供体的方案及不引入供体的对照。使用 `--max-donors 2` 可同时比较引入 1 个、2 个供体及对照方案。 |
| `-n 3` / `--offspring 3` | 每个方案计划繁育 3 个 F1 后代，默认值为 3。 |
| `-r 50` / `--froh-replicates 50` | 每个亲本配对模拟 50 个 F1 后代以估计 FROH，默认值为 100，需要指定 `--froh-bed`。 |
| `-t 8` / `--threads 8` | 为 PLINK 2 的 KING 分析与 Beagle 定相使用 8 个线程，默认值为 4。FROH 批次依次运行。 |

供体数与计划繁育的 F1 数均支持 1–3，且供体数不能超过计划 F1 数。上述示例计划繁育 3 个 F1，每个配对通过 50 次后代模拟估计 FROH。请使用新的输出目录。完整输入格式及参数见[使用说明（英文）](usage.md)。

## 查看结果

| 输出 | 内容 |
| --- | --- |
| `report.html` | 汇总表、图件及 Excel 下载链接；默认为英文，支持 **中文 / English** 切换。 |
| `01_selection/`、`02_pairings/`、`03_combinations/` | 筛选汇总、推荐配对及候选供体组合。 |
| `05_pairwise/results.xlsx` | 英文工作簿，每行对应一个受体–供体配对，首列为 KING 系数。启用 FROH 时，每个配对均提供两个 FROH 指标。 |
| `04_predicted_froh/` | 可选的总 FROH 与长片段 FROH 预测，用于比较入选方案、高杂合率参考方案及不引入供体的对照。 |

如需计算已测序个体的观测 FROH，请使用 `donor-screen froh --help` 查看参数。

### 筛选结果图解读

对于每个存在可行解且供体数不为零的方案，`01_selection/selected-plan-k*.svg` 展示入选供体、计划后代中预计新增的不同稀有等位基因数（去重计数）、平均 F1 SNP 杂合率、近期 HBD、R 和可选的 FROH 估计。`02_pairings/planned-matings-k*.svg` 展示各供体与受体的配对关系及计划繁育的 F1 数。`03_combinations/eligible-combinations.svg` 展示通过约束条件的候选组合数。HTML 报告嵌入这些图件，Excel 表格保留高杂合率参考方案及所有逐对估计结果。


## 已知疾病相关变异
使用 --known-variants variants.tsv 提供经过核实的双等位 SNP 清单，列名依次为 chrom、pos、ref、alt、effect_allele、gene、inheritance 和 source。坐标与等位基因须对应输入 VCF 的参考基因组。Excel 位于 06_known_variants/results.xlsx，网页报告支持中英文切换。位点或基因型缺失时标为未知，概率描述基因型而非疾病是否发生。

### OMIA 数据引用

欧亚猞猁案例使用 [OMIA 动物遗传数据库](https://omia.org/)的信息。引用：Nicholas, F. W., Tammen, I. & Sydney Informatics Hub, *Online Mendelian Inheritance in Animals*, https://doi.org/10.25910/2AMR-PV70。OMIA 数据由 Sydney Informatics Hub 提供软件支持，资金来自 Ronald Bruce Anstee 对悉尼大学兽医学院 AHIDA 的遗赠。安装后运行 `donor-screen update-known-db --output omia-known.json` 从 OMIA 官方下载并建立或更新本地库；更新由用户主动发起，记录来源及校验值，软件包不再分发 OMIA 数据。

### 已知疾病相关变异筛查

**筛查范围：**该功能只能评估数据库中已有记录、能够可靠匹配到参考基因组且在 VCF 中有可判断基因型的疾病相关变异。没有匹配结果不代表个体不携带其他有害变异。

安装后运行 `donor-screen update-known-db --output omia-known.json` 下载 OMIA 官方数据并建立本地库。原始压缩包约 190 MiB；以后重复该命令即可更新，分析时不会自动覆盖。

在常规命令后添加 `--known-database omia-known.json --known-species "Lynx lynx" --reference-fasta reference.fa`。软件从 NCBI 获取位点两侧序列，匹配输入 VCF 使用的参考基因组，只有唯一匹配并且遗传方式受支持的双等位常染色体 SNP 用于后代预测。离线可另加 `--known-source-fasta source.fa`。匹配 Excel、数据库来源和配对结果位于 `06_known_variants/`；无法匹配不代表没有变异。结果不改变供体排序。
