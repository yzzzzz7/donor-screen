#!/usr/bin/env python3
"""Conservative mapping of curated OMIA biallelic SNPs using exact flanks.

Inputs: local curated JSON and target FASTA used for the VCF. Source flanks
are retrieved from NCBI unless a source FASTA is supplied. Both 40-bp flanks
must match exactly at a unique target position.
"""
import argparse,csv,json,os,sys,time,urllib.parse,urllib.request
from collections import defaultdict
from pathlib import Path

COMP=str.maketrans('ACGT','TGCA')
def rc(seq): return seq.translate(COMP)[::-1]
def fasta(path):
    name=None; parts=[]
    with open(path,encoding='ascii') as handle:
        for line in handle:
            if line.startswith('>'):
                if name is not None: yield name,''.join(parts).upper()
                name=line[1:].split()[0]; parts=[]
            else: parts.append(line.strip())
        if name is not None: yield name,''.join(parts).upper()
def inheritance(label):
    return {'Autosomal recessive':'recessive','Autosomal recessive lethal':'recessive','Autosomal recessive, semi-lethal':'recessive','Autosomal dominant':'dominant','Autosomal dominant with variable expressivity':'dominant','Autosomal dominant with incomplete penetrance':'dominant'}.get(label)
def find_hits(seq, chrom, query, ref, alt, flank):
    hits=set()
    for strand, pattern, r, a in (('+',query,ref,alt),('-',rc(query),rc(ref),rc(alt))):
        left,right=pattern[:flank],pattern[flank+1:]
        start=0
        while True:
            i=seq.find(left,start)
            if i<0:break
            center=i+flank
            if center+1+flank<=len(seq) and seq[center+1:center+1+flank]==right and seq[center] in (r,a):
                hits.add((chrom,center+1,seq[center],r,a,strand))
            start=i+1
    return hits
def map_records(records,species,source_fasta,target_fasta,flank=40):
    selected=[dict(r) for r in records if r.get('species')==species]
    by_source=defaultdict(list); queries={}; states={}; hits=defaultdict(set)
    for i,r in enumerate(selected):
        if not all(r.get(k) is not None for k in ('accession','position','ref','alt')):
            states[i]='unsupported_variant';continue
        by_source[r['accession']].append(i)
    if source_fasta is None:
        last_request=0.0; cache={}
        for acc,indices in by_source.items():
            for i in indices:
                r=selected[i]; pos=r['position']; key=(acc,pos)
                if key not in cache:
                    if pos<=flank: cache[key]=None
                    else:
                        delay=0.4-(time.monotonic()-last_request)
                        if delay>0:time.sleep(delay)
                        params=urllib.parse.urlencode({'db':'nuccore','id':acc,'seq_start':pos-flank,'seq_stop':pos+flank,'rettype':'fasta','retmode':'text'})
                        req=urllib.request.Request('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?'+params,headers={'User-Agent':'donor-screen/0.2'})
                        try:
                            last_request=time.monotonic()
                            with urllib.request.urlopen(req,timeout=45) as response: text=response.read().decode('ascii')
                            lines=text.splitlines();cache[key]=''.join(lines[1:]).upper() if lines and lines[0].startswith('>') else None
                        except (OSError,UnicodeError):cache[key]=None
                q=cache[key]
                if q is None or len(q)!=2*flank+1:states[i]='source_fetch_failed';continue
                if q[flank]!=r['ref'] or any(b not in 'ACGT' for b in q):states[i]='source_reference_mismatch_or_unknown';continue
                queries[i]=q
    else:
        seen=set()
        for chrom,seq in fasta(source_fasta):
            if chrom in seen: raise ValueError('Duplicate source FASTA sequence name: '+chrom)
            seen.add(chrom)
            for i in by_source.get(chrom,[]):
                r=selected[i]; pos=r['position']-1
                if pos<flank or pos+flank>=len(seq):states[i]='source_flank_unavailable';continue
                q=seq[pos-flank:pos+flank+1]
                if q[flank]!=r['ref'] or any(b not in 'ACGT' for b in q):states[i]='source_reference_mismatch_or_unknown';continue
                queries[i]=q
        for i in (x for values in by_source.values() for x in values):
            if i not in queries and i not in states:states[i]='source_accession_missing'
    seen=set()
    for chrom,seq in fasta(target_fasta):
        if chrom in seen: raise ValueError('Duplicate target FASTA sequence name: '+chrom)
        seen.add(chrom)
        for i,q in queries.items():
            r=selected[i];hits[i].update(find_hits(seq,chrom,q,r['ref'],r['alt'],flank))
    for i,r in enumerate(selected):
        if i in states: pass
        elif len(hits[i])==0: states[i]='no_exact_match'
        elif len(hits[i])>1: states[i]='ambiguous_match'
        else:
            chrom,pos,target_base,src_ref,effect,strand=next(iter(hits[i]))
            other=effect if target_base==src_ref else src_ref
            r.update(target_chrom=chrom,target_pos=pos,target_ref=target_base,target_alt=other,effect_allele=effect,strand=strand)
            states[i]='matched' if inheritance(r.get('inheritance')) else 'matched_inheritance_not_supported'
        r['mapping_status']=states[i];r['candidate_count']=len(hits[i])
    return selected

def main(argv=None):
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--database',required=True);a.add_argument('--species',required=True);a.add_argument('--source-fasta',help='Source reference FASTA; otherwise fetch each flank from NCBI');a.add_argument('--target-fasta',required=True);a.add_argument('--out-prefix',required=True);args=a.parse_args(argv)
    with open(args.database,encoding='utf8') as f: db=json.load(f)
    results=map_records(db['records'],args.species,args.source_fasta,args.target_fasta)
    if not results: raise SystemExit('No records for species: '+args.species)
    with open(args.out_prefix+'.mapping.json','w',encoding='utf8') as f:json.dump(results,f,ensure_ascii=False,indent=2)
    with open(args.out_prefix+'.known-variants.tsv','w',encoding='utf8',newline='') as f:
        w=csv.writer(f,delimiter='\t');w.writerow(['chrom','pos','ref','alt','effect_allele','gene','inheritance','source'])
        emitted=set()
        for r in results:
            if r['mapping_status']!='matched':continue
            key=(r['target_chrom'],r['target_pos'])
            if key in emitted: raise ValueError('Multiple curated records map to the same VCF position; resolve before screening: '+str(key))
            emitted.add(key);w.writerow([r['target_chrom'],r['target_pos'],r['target_ref'],r['target_alt'],r['effect_allele'],r['gene'],inheritance(r['inheritance']),'OMIA:variant:'+str(r['variant_id'])])
    print('records:',len(results),'usable:',len(emitted),'mapping report:',args.out_prefix+'.mapping.json')
if __name__=='__main__':main()

