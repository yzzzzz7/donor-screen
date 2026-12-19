# donor-screen

[简体中文](README.zh-CN.md)

With coding annotations and an autosome BED, one run compares two mating plans and recommends the balanced plan. With a joint VCF and sample sheet alone, selection prioritizes rare-allele gain.

## Install on Linux

**Version 0.2.16 for Linux x86-64** includes balanced selection and known disease-variant screening. Install this release directly from the project channel.

```bash
conda create -n donor-screen --override-channels \
  -c https://raw.githubusercontent.com/yzzzzz7/donor-screen/main \
  -c conda-forge -c bioconda --strict-channel-priority --no-default-packages \
  donor-screen=0.2.16
conda activate donor-screen
donor-screen --version
```

To use `conda install donor-screen` without a channel argument, run these commands once in an activated, dedicated environment. The settings apply only to that environment.

```bash
conda config --env --add channels bioconda
conda config --env --add channels conda-forge
conda config --env --add channels https://raw.githubusercontent.com/yzzzzz7/donor-screen/main
conda install donor-screen
donor-screen --version
```

For an existing installation use `conda update donor-screen`. If you use only [Bioconda](https://anaconda.org/bioconda/donor-screen) and conda-forge, availability depends on the [Bioconda update](https://github.com/bioconda/bioconda-recipes/pull/73680).

Installation fetches PLINK, bcftools, Java and R dependencies, along with the required Beagle and RZooRoH versions. KING is provided by PLINK 2. The [Bioconda recipe](https://github.com/bioconda/bioconda-recipes/pull/72231) is maintained in bioconda-recipes. See the [Linux installation test](https://github.com/yzzzzz7/donor-screen/actions/workflows/public-vcf-smoke.yml).

## Update the known-variant database

After installing **0.2.16** from the project channel, create the local OMIA database with:

```bash
donor-screen update-known-db --output omia-known.json
```

**Reminder:** repeat this command about once a month, or before a new analysis, to download the latest OMIA data. Updates are **manual**, not automatic; the source download is approximately 190 MiB. Reuse the same output path to update it. Each analysis records the database checksum for traceability.

## Copy-and-run synthetic example

After installing donor-screen 0.2.16, run this command from the repository root. It uses one synthetic VCF and plans **2 donors and 3 F1 slots**, with **50 simulated F1 per pair** for FROH.

```bash
donor-screen test/input/synthetic-contrast.vcf.gz test/input/roles.tsv --froh-bed test/input/autosomes.bed --cds-sites test/input/synthetic-cds.tsv --known-variants test/input/synthetic-known-variants.tsv --froh-chr-set 1 -k 2 -n 3 -r 50 -t 2 --java-memory 2g --out demo-two-donors
```

**[Test VCF](test/input/synthetic-contrast.vcf.gz)** · **[Complete 18-pair Excel workbook](https://yzzzzz7.github.io/donor-screen/05_pairwise/results.xlsx)** · [Bilingual report](https://yzzzzz7.github.io/donor-screen/)

Across the 18 pairs, expected F1 SNP heterozygosity ranges from **14.7% to 23.4%**. Total FROH is above zero in **18 pairs** and long FROH (>1 Mb) is above zero in **6 pairs**. The rare-first two-donor plan adds **650.0** expected rare alleles versus **147.5** for the high-heterozygosity reference.

The fixture uses artificial genotypes and CDS labels. The complete pairwise workbook preserves all 18 pairs, with KING in the first column and both FROH columns filled.

## Compare the two plans

[Download the Excel comparison](https://yzzzzz7.github.io/donor-screen/01_selection/comparison.xlsx)

| Plan | Donors | New rare alleles | F1 heterozygosity | Recent HBD | R | Total FROH | Long FROH |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Balanced (recommended) | Donor_02, Donor_03 | 447.5 | 18.23% | 1.014 × 10⁻⁹ | 48.79% | 24.83% | 0% |
| Rare-first | Donor_01, Donor_03 | 650.0 | 20.72% | 6.520 × 10⁻¹⁰ | 48.88% | 15.13% | 0% |

In this synthetic example the balanced plan has lower R, fewer new rare alleles, lower heterozygosity and higher total FROH. Long FROH is zero for both plans. The score uses long FROH. Total FROH is reported separately.

The example above generates both plans. Open `report.html` or `01_selection/comparison.xlsx` for adjacent rows per donor count. The recommended balanced plan and the rare-first plan show donors, pairings, distinct new rare alleles, F1 heterozygosity, recent HBD, R, total FROH and long FROH.

Both plans share kinship and recent HBD constraints and the same simulations. Balanced selection minimizes the largest equally weighted normalized gap on the Pareto front for rare gain, F1 heterozygosity, R and long FROH. R can exceed the no-introduction value. Rare-first selection breaks rare-gain ties by lower recent HBD.

Automatic comparison requires `--froh-bed` and either `--cds-sites` or `--cds-panel`. With either input class absent, the program uses rare-first selection. Use `--balanced` to require full inputs or `--rare-first` to run only the original strategy. Explicit R limits retain their own selection rule. [Methods](usage.md)

## Real-data example: Eurasian lynx

[Detailed methods, parameters and timings](test/eurasian-lynx.md)

We applied donor-screen 0.2.14 to a Eurasian lynx population to demonstrate donor selection and known-variant screening. Sample roles were assigned for workflow validation.

| Data and computing | Details |
| --- | --- |
| Individuals | 17: 6 recipients, 4 candidate donors, 7 reference samples |
| Reference genome | 18 autosomes, approximately 2.315 Gb |
| Joint VCF | 2,816,436 biallelic SNPs |
| Screening | 24 recipient–donor pairs; six two-donor combinations; three planned F1 |
| FROH simulation | 100 F1 per recipient–donor pair |
| Resources | Linux; 8 allocated CPU cores; 128 GiB requested memory |
| Runtime | 3 h 11 min 14 s total; 3 h 9 min 26 s for donor-screen |
| Peak memory and CPU time | 67.9 GiB; 13 h 23 min 13 s aggregate CPU time |

| Predicted outcome | Selected donors | High-heterozygosity reference |
| --- | ---: | ---: |
| Expected distinct new rare alleles across three F1 | 1,915.75 | 1,291.75 |
| Mean F1 SNP heterozygosity | 28.43% | 28.37% |
| Mean recent HBD (proportion) | 0.00000171 | 0.00000172 |
| Mean total FROH (≥100 kb) | 49.47% | 49.11% |
| Mean long FROH (>1 Mb) | 29.96% | 29.32% |

The FGF23 screen identified one pair of heterozygous carriers with a predicted 25% probability of an F1 inheriting two variant copies. Four pairwise results had a missing parental genotype. This probability describes the offspring genotype. See [Niehaus et al.](https://doi.org/10.1038/s41559-026-03204-0) and [OMIA](https://omia.org/OMIA003104/13125/). The coding-site R value was identical for all pairs in this dataset; its input provenance is under review, so it is not used for this comparison.

## Run on your data

Use a sorted, quality-filtered joint VCF of diploid biallelic SNPs and a tab-separated role sheet.

Before running, remove sites whose genotypes are missing in every sample included in the role sheet. Such sites contain no observed alleles for this analysis and the current version stops if they remain.

| Input | What to provide |
| --- | --- |
| `joint.vcf.gz` | Genotypes for recipients, donor candidates and any additional reference samples |
| `roles.tsv` | VCF sample IDs and their roles, plus the autosome list, reference length and KING panel setting. See the [example sample sheet](test/input/roles.tsv). |
| `autosomes.bed` | Whole-autosome coordinates for optional offspring FROH prediction, passed with `--froh-bed` |
| `coding.tsv` | Curated allele-matched CDS annotations for optional missense ratio R, passed with `--cds-sites` |

For the basic screen, which calculates expected rare-allele gain, offspring SNP heterozygosity and recent HBD:

```bash
donor-screen joint.vcf.gz roles.tsv --out run1
```

To include FROH and R on your own data, replace the test paths in the copy-and-run command above with your files.

| Option | What it controls |
| --- | --- |
| `-k 2` / `--donors 2` | Evaluate **exactly 2 donors** and the no-introduction control. Use `--max-donors 2` to compare the 1- and 2-donor scenarios alongside the control. |
| `-n 3` / `--offspring 3` | Allocate **3 F1 slots per plan**. Default: **3**. |
| `-r 50` / `--froh-replicates 50` | Simulate **50 F1 per parental pair** for FROH. Default: **100**. Requires `--froh-bed`. |
| `-t 8` / `--threads 8` | Use **8 threads** for PLINK 2 KING and Beagle. Default: **4**. FROH batches run sequentially. |

Donor count and F1 slots both support values from 1 to 3, with donor count at most the number of F1 slots. The example plans for three F1 and uses 50 simulations per pair to estimate FROH. Choose a new output directory. See the [full input formats and options](usage.md).

## Open the results

| Output | Contents |
| --- | --- |
| `report.html` | Summary tables, charts and Excel links. English by default, with a **中文 / English** switch. |
| `01_selection/`, `02_pairings/`, `03_combinations/` | Selection summaries, recommended pairings and candidate combinations |
| `05_pairwise/results.xlsx` | English workbook with a row for each recipient–donor pair. The first column is the KING coefficient. When FROH is enabled, both FROH columns are filled for every pair. |
| `04_predicted_froh/` | Optional total and long FROH predictions for comparing the selected plan, the high-heterozygosity reference and the no-introduction control |

For FROH measured from sequenced individuals, use `donor-screen froh --help`.

### Reading the screening figures

For each feasible nonzero donor budget, `01_selection/selected-plan-k*.svg` identifies the selected donors and reports expected distinct new rare alleles across the planned offspring, mean F1 SNP heterozygosity, recent HBD, R and optional FROH estimates. `02_pairings/planned-matings-k*.svg` links each donor to the assigned recipient and gives the number of planned F1. `03_combinations/eligible-combinations.svg` shows how many evaluated combinations passed the constraints. The HTML report embeds the figures. The Excel tables retain the high-heterozygosity reference and all pairwise estimates.


## Known disease-associated variants

Use the optional --known-variants variants.tsv argument to supply a curated biallelic SNP table with columns chrom, pos, ref, alt, effect_allele, gene, inheritance (dominant or recessive), and source. The coordinates and alleles must match the VCF reference assembly. The program reports observed parental genotypes and Mendelian F1 genotype probabilities for each recipient–donor pair in 06_known_variants/results.xlsx and the bilingual HTML report. Missing sites, missing genotypes and allele mismatches remain unknown. These probabilities describe genotypes; disease occurrence also depends on variant evidence and penetrance. These results do not alter the ranking.

An FGF23 variant associated with recessive organ mineralization in Eurasian lynx was heterozygous in two of 17 project samples, with one sample missing. Two heterozygous carriers have a 25% probability of an F1 inheriting two copies. The variant and reference assembly must be curated from the original study before applying the example to another dataset. See [Niehaus et al.](https://doi.org/10.1038/s41559-026-03204-0) and [OMIA](https://omia.org/OMIA003104/13125/).

### OMIA data citation

The Eurasian lynx example uses information from [Online Mendelian Inheritance in Animals (OMIA)](https://omia.org/). Cite Nicholas, F. W., Tammen, I. & Sydney Informatics Hub, *Online Mendelian Inheritance in Animals*, https://doi.org/10.25910/2AMR-PV70. OMIA data are made available through software support from the Sydney Informatics Hub, funded by the Ronald Bruce Anstee bequest to the Sydney School of Veterinary Science for AHIDA. Use `donor-screen update-known-db --output omia-known.json` to download the official OMIA dump and create or update a local database. Updates are user-initiated, and the source and database checksums are recorded. The official dump is approximately 190 MiB. The package does not redistribute OMIA data.

### Known disease-variant screening

**Scope:** This screen can only assess disease-associated variants recorded in the database that can be reliably matched to the reference genome and called in the VCF. No match does not mean that an individual carries no harmful variants.

Create or refresh the local database after installation:

```bash
donor-screen update-known-db --output omia-known.json
```

The first command downloads the official OMIA dump (approximately 190 MiB) and gene mapping. It filters for disease-associated variants and records the source SHA-256. P, LP, LP/P and not-yet-evaluated records remain distinguished. Repeat the command when you choose to update; no database is silently replaced during analysis. Cite the OMIA dataset and acknowledge its data support as described above.

Add `--known-database omia-known.json --known-species "Lynx lynx" --reference-fasta reference.fa` to a standard donor-screen run. The FASTA must be the reference used for the VCF. The program retrieves source flanks from NCBI, matches both 40-base flanks on both strands and uses only unique matches. To work offline, also supply `--known-source-fasta source.fa` with the OMIA accession names. The mapping workbook, provenance, F1 genotype probabilities and bilingual report are saved in `06_known_variants/`. Missing or ambiguous mappings are not treated as absence. These results do not alter donor ranking. Only biallelic autosomal SNPs with supported inheritance are currently used in F1 predictions; other records retain their mapping status.

For separate mapping run `donor-screen map-known --help`. Synthetic inputs are in `test/input/mapping-*`.
