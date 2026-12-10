# Eurasian lynx real-data example

[中文](#中文)

This example describes a donor-screen 0.2.14 run on 17 Eurasian lynx individuals. Sample roles were assigned for workflow validation. The commands below describe the input types and parameters used; substitute your own paths and species-specific files.

| Input and settings | Value |
| --- | --- |
| Recipients / candidate donors / reference samples | 6 / 4 / 7 |
| Genomic scope | 18 autosomes, 2,314,732,886 bp |
| Joint SNP VCF | 2,816,436 biallelic SNPs |
| Candidate plans | Six two-donor combinations; three F1 slots |
| Pairwise output | 24 recipient–donor pairs |
| FROH | 100 simulated F1 per pair; total ≥100 kb; long >1 Mb |
| Known variant | OMIA FGF23 record; unique mapping to the target reference |
| Resources | Linux; 8 allocated CPU cores; 128 GiB requested memory |
| Time | Job 3:11:14; donor-screen 3:09:26; aggregate CPU 13:23:13 |
| Peak memory | 67.9 GiB |

```bash
donor-screen joint_observed.vcf.gz roles.tsv \
  --cds-sites coding.tsv --r-policy report \
  --froh-bed autosomes.bed --froh-chr-set 18 --froh-replicates 100 \
  --known-database omia-known.json --known-species "Lynx lynx" \
  --known-source-fasta source.fa --reference-fasta reference.fa \
  -k 2 -n 3 -t 8 --java-memory 24g --out results
```

The source FASTA used for this run consisted of the verified 81-bp NCBI FGF23 sequence at its original accession coordinate, with the remaining positions padded with N; the target reference was the complete project reference. Sample roles and VCF are project data and are not included here. Consult [usage.md](../usage.md) for input formats.

| Stage | Time or recorded interval |
| --- | --- |
| KING calculation | 4 s (PLINK log) |
| Beagle phasing | 1 min 26 s (Beagle log) |
| HBD and preparation | Approximately 86 min (output timestamps) |
| FROH simulation and estimation | Approximately 97 min (output timestamps) |
| Known-variant processing and final report | Approximately 1 min (output timestamps) |

Timestamp intervals are approximate and include adjacent preparation or output steps. CPU time is aggregate across processes; elapsed time is wall-clock time.

| Predicted outcome | Selected donors | High-heterozygosity reference |
| --- | ---: | ---: |
| Expected distinct new rare alleles across three F1 | 1,915.75 | 1,291.75 |
| Mean F1 heterozygosity | 28.43% | 28.37% |
| Mean recent HBD (proportion) | 0.00000171 | 0.00000172 |
| Mean total FROH | 49.47% | 49.11% |
| Mean long FROH | 29.96% | 29.32% |

The FGF23 screen identified one pair of heterozygous parents with a 25% probability of an F1 inheriting two variant copies; four pairwise results had a missing parental genotype. This is a genotype probability. References: [Niehaus et al.](https://doi.org/10.1038/s41559-026-03204-0), [OMIA](https://omia.org/OMIA003104/13125/). The coding-site R value was identical for all pairs and its input provenance is under review.

## 中文

本案例使用欧亚猞猁某种群的 17 个个体验证 donor-screen 0.2.14。临时分为 6 个受体、4 个候选供体和 7 个参考样本；18 条常染色体总长度为 2,314,732,886 bp，联合 VCF 包含 2,816,436 个双等位 SNP。软件比较 6 种双供体组合，输出 24 对受体与供体结果，每对模拟 100 个 F1 以预测 FROH。

运行环境为 Linux，分配 8 个 CPU 核心并申请 128 GiB 内存。任务总耗时 3 小时 11 分 14 秒，软件主流程耗时 3 小时 9 分 26 秒，累计 CPU 时间 13 小时 23 分 13 秒，内存峰值 67.9 GiB。KING 计算为 4 秒，Beagle 分相为 1 分 26 秒；根据文件时间估计，HBD 及准备约 86 分钟、FROH 模拟及计算约 97 分钟，已知变异处理与报告汇总约 1 分钟。后面三项包含相邻准备或输出步骤，属于估计时间。

| 预测指标 | 软件筛选方案 | 高杂合度对照方案 |
| --- | ---: | ---: |
| 3 个 F1 预计新增不同稀有等位基因 | 1,915.75 | 1,291.75 |
| 平均 F1 杂合度 | 28.43% | 28.37% |
| 平均近期 HBD（比例） | 0.00000171 | 0.00000172 |
| 平均总 FROH（≥100 kb） | 49.47% | 49.11% |
| 平均长 FROH（>1 Mb） | 29.96% | 29.32% |

FGF23 筛查识别出一对杂合携带者，其 F1 获得两个变异拷贝的预测概率为 25%；另有 4 对的亲本基因型缺失。该概率描述后代基因型。编码位点 R 在所有配对中相同，其输入来源正在核查。上述命令展示真实运行的参数，路径需替换为用户自己的文件；项目 VCF 和样本角色表未包含在此目录中。参考基因组匹配所用源文件包含 NCBI 核验的 81 bp FGF23 序列，其余位置以 N 填充，目标参考基因组为项目完整参考序列。
