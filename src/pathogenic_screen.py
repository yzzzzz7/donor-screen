"""Report inheritance probabilities for user-curated, biallelic disease variants."""
import csv
import gzip
import json
import math
from pathlib import Path

from report import write_xlsx, html_table

COLUMNS = {
    "recipient": "Recipient", "donor": "Donor", "variant": "Variant",
    "gene": "Gene", "inheritance": "Inheritance", "recipient_gt": "Recipient genotype",
    "donor_gt": "Donor genotype", "risk": "Expected F1 affected-genotype probability",
    "carrier": "Expected F1 one-copy probability", "status": "Status",
    "source": "Evidence source",
}


def report_pathogenic(vcf_path, sites_path, data, out):
    with sites_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        required = {"chrom", "pos", "ref", "alt", "effect_allele", "gene", "inheritance", "source"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Known-variant file requires chrom, pos, ref, alt, effect_allele, gene, inheritance and source")
        sites = list(reader)
    by_position = {}
    for site in sites:
        chrom, pos, ref, alt = site["chrom"], int(site["pos"]), site["ref"].upper(), site["alt"].upper()
        if not chrom or pos < 1 or len(ref) != 1 or len(alt) != 1 or ref not in "ACGT" or alt not in "ACGT" or ref == alt:
            raise ValueError("Known-variant file supports biallelic SNPs with valid 1-based coordinates")
        if site["effect_allele"].upper() not in {ref, alt} or site["inheritance"].lower() not in {"dominant", "recessive"}:
            raise ValueError("Provide effect_allele as REF or ALT and inheritance as dominant or recessive")
        key = (chrom, pos)
        if key in by_position:
            raise ValueError("Repeated known-variant position")
        by_position[key] = site
    if not sites:
        raise ValueError("Known-variant file is empty")
    samples = None
    observed = {}
    with gzip.open(vcf_path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("##"):
                continue
            if line.startswith("#CHROM"):
                samples = line.rstrip("\n").split("\t")[9:]
                continue
            if line.startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t")
            key = (fields[0], int(fields[1]))
            if key not in by_position:
                continue
            if key in observed:
                raise ValueError(f"Duplicate VCF record at {key[0]}:{key[1]}")
            site = by_position[key]
            if (fields[3].upper(), fields[4].upper()) != (site["ref"].upper(), site["alt"].upper()):
                observed[key] = ("allele mismatch", {})
                continue
            fmt = fields[8].split(":")
            if "GT" not in fmt:
                observed[key] = ("no GT", {})
                continue
            gt_index = fmt.index("GT")
            genotypes = {}
            for sample, value in zip(samples, fields[9:]):
                values = value.split(":")
                gt = values[gt_index] if gt_index < len(values) else "./."
                alleles = gt.replace("|", "/").split("/")
                if len(alleles) != 2 or any(a not in {"0", "1"} for a in alleles):
                    genotypes[sample] = (gt, None)
                else:
                    effect_index = "0" if site["effect_allele"].upper() == site["ref"].upper() else "1"
                    genotypes[sample] = (gt, sum(a == effect_index for a in alleles))
            observed[key] = ("matched", genotypes)
    if samples is None:
        raise ValueError("VCF header is missing")
    rows = []
    for site in sites:
        key = (site["chrom"], int(site["pos"]))
        status, genotypes = observed.get(key, ("site absent from VCF", {}))
        variant = f'{site["chrom"]}:{site["pos"]}:{site["ref"]}>{site["alt"]}'
        for pair in data.get("pairwise", []):
            recipient, donor = pair["recipient"], pair["donor"]
            rg, rd = genotypes.get(recipient, ("—", None))
            dg, dd = genotypes.get(donor, ("—", None))
            state = status
            risk = carrier = None
            if state == "matched" and (rd is None or dd is None):
                state = "missing genotype"
            if state == "matched":
                p, q = rd / 2, dd / 2
                two = p * q
                carrier = p * (1 - q) + (1 - p) * q
                risk = two if site["inheritance"].lower() == "recessive" else two + carrier
            rows.append(dict(recipient=recipient, donor=donor, variant=variant, gene=site["gene"],
                             inheritance=site["inheritance"].lower(), recipient_gt=rg, donor_gt=dg,
                             risk=risk, carrier=carrier, status=state, source=site["source"]))
    folder = out / "06_known_variants"
    folder.mkdir(exist_ok=True)
    write_xlsx(folder / "results.xlsx", COLUMNS, rows)
    (folder / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return ('<section><h2>Known disease-associated variants</h2>'
            '<p>Probabilities describe the specified genotype under Mendelian inheritance, '
            'not the probability of clinical disease. Missing sites or genotypes remain unknown. '
            'The known-variant report does not alter donor rankings.</p>'
            '<p><a href="06_known_variants/results.xlsx">Download Excel</a></p>'
            + html_table(COLUMNS, rows) + '</section>')
