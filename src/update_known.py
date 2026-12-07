"""Download OMIA's official dump on demand and build a disease-variant database."""
import argparse,csv,gzip,hashlib,json,os,re,tempfile,urllib.request
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
SOURCE='https://omia.org/static/omia.sql.gz'
GENES='https://omia.org/download/csv/genes/'
EXPECTED={
'Variant':['variant_id','gene_id','phenotype','deleterious','allele','type_id','reference_sequence','chromosome','g_or_m','c_or_n','p','other','eva_id','acknowledgements','inferred_rsid','source_id','effect_id','pathogenicity_id'],
'Phene':['phene_id','phene_name','summary','symbol','marker','clin_feat','gen_test','inherit_id','inherit_text','mol_gen','map_info','history','control','pathology','prevalence','defect','singlelocus','characterised','characterised_year','characterised_public','omia_id','gb_species_id','genetic_engineering'],
'Variant_Phene':['id','variant_id','species_specific_phene_id'],
'Variant_Article':['id','variant_id','article_id'],
'Inherit_Type':['inherit_id','inherit_code','inherit_name'],
'PathogenicityClassification':['pathogenicity_class_id','pathogenicity_class_name'],
'Article':['article_id','title','journal','volume','pages','year','abstract','pubmed_id','landmark','landmark_comment','doi','pmia_description','pmia_sort_key','url','article_number'],
}
def tuples(s):
 i=0;n=len(s)
 while i<n:
  if s[i]!='(':i+=1;continue
  i+=1;row=[];value=[];quoted=False;inside=False
  while i<n:
   c=s[i];i+=1
   if inside:
    if c=='\\' and i<n:
     e=s[i];i+=1;value.append({'n':'\n','r':'\r','t':'\t','0':'\0'}.get(e,e))
    elif c=="'":
     if i<n and s[i]=="'":value.append("'");i+=1
     else:inside=False
    else:value.append(c)
   elif c=="'":inside=True;quoted=True
   elif c in ',)':
    x=''.join(value);row.append(x if quoted else (None if x=='NULL' else x));value=[];quoted=False
    if c==')':yield row;break
   else:value.append(c)
def digest(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for part in iter(lambda:f.read(1024*1024),b''):h.update(part)
 return h.hexdigest()
def download(url):
 f=tempfile.NamedTemporaryFile(prefix='donor-screen-omia-',delete=False)
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'donor-screen/0.2'}),timeout=120) as response:
   while True:
    part=response.read(1024*1024)
    if not part:break
    f.write(part)
  f.close();return Path(f.name)
 except BaseException:
  f.close();os.unlink(f.name);raise
def build(sql,genes):
 data={k:[] for k in EXPECTED};schemas={};table=None
 with gzip.open(sql,'rt',encoding='utf8',errors='strict') as f:
  for line in f:
   if line.startswith('CREATE TABLE `'):
    name=line.split('`')[1];table=name if name in EXPECTED else None
    if table:schemas[table]=[]
   elif table and line.startswith('  `'):schemas[table].append(line.split('`')[1])
   elif table and line.startswith(') ENGINE'):table=None
   elif line.startswith('INSERT INTO `'):
    name=line.split('`',2)[1]
    if name in data:data[name].extend(tuples(line[line.index(' VALUES ')+8:]))
 for k,expected in EXPECTED.items():
  if schemas.get(k)!=expected:raise ValueError('OMIA schema changed for '+k+'; update parser before using this dump')
 if any(not data[k] for k in EXPECTED):raise ValueError('OMIA dump is incomplete')
 taxids={r[21] for r in data['Phene']};taxa={}
 pat=re.compile(r'\((?:'+'|'.join(sorted(taxids,key=len,reverse=True))+r'),')
 with gzip.open(sql,'rt',encoding='utf8',errors='strict') as f:
  for line in f:
   if line.startswith('INSERT INTO `taxonomy_names`'):
    for match in pat.finditer(line):
     r=next(tuples(line[match.start():]))
     if r[3]=='scientific name':taxa[r[0]]=r[1]
 genes_by_id={}
 with open(genes,encoding='utf8',newline='') as f:
  reader=csv.DictReader(f)
  if not {'gene_id','symbol'}.issubset(reader.fieldnames or []):raise ValueError('OMIA gene mapping schema changed')
  for r in reader:genes_by_id[r['gene_id']]=r['symbol']
 classes={r[0]:r[1] for r in data['PathogenicityClassification']};inherit={r[0]:r[2] for r in data['Inherit_Type']}
 variants={r[0]:r for r in data['Variant']};phenes={r[0]:r for r in data['Phene']};articles={r[0]:r for r in data['Article']};papers=defaultdict(list)
 for r in data['Variant_Article']:
  if r[2] in articles:
   a=articles[r[2]];papers[r[1]].append({'title':a[1],'pubmed_id':a[7],'doi':a[10]})
 records=[]
 for link in data['Variant_Phene']:
  v=variants.get(link[1]);p=phenes.get(link[2])
  if not v or not p:raise ValueError('OMIA dump contains an unresolved variant-phenotype link')
  grade=classes.get(v[17],'unknown')
  if v[3].lower()!='yes' or grade not in {'P','LP','LP/P','Not currently evaluated'}:continue
  m=re.fullmatch(r'([^:]+):g\.(\d+)([ACGT])>([ACGT])',(v[8] or '').replace(',',''))
  records.append({'variant_id':v[0],'species_taxid':p[21],'species':taxa.get(p[21]),'gene':genes_by_id.get(v[1]),'phenotype':v[2],'classification':grade,'inheritance':inherit.get(p[7]),'reference_assembly':v[6],'source_chromosome':v[7],'hgvs':v[8],'accession':m.group(1) if m else None,'position':int(m.group(2)) if m else None,'ref':m.group(3) if m else None,'alt':m.group(4) if m else None,'references':papers[v[0]]})
 if not records:raise ValueError('No disease variants extracted')
 return {'source':'https://omia.org/download/','source_url':SOURCE,'source_date':datetime.now(timezone.utc).isoformat(),'source_sha256':digest(sql),'gene_mapping_sha256':digest(genes),'filter':'OMIA deleterious=yes and P, LP, LP/P or not currently evaluated','records':records}
def main(argv=None):
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--output',required=True,type=Path,help='Local database JSON file');a.add_argument('--source-sql',type=Path,help='Existing official OMIA sql.gz (otherwise downloaded)');a.add_argument('--genes-csv',type=Path,help='Existing official OMIA gene CSV (otherwise downloaded)');args=a.parse_args(argv)
 if not args.output.parent.is_dir():raise ValueError('Output parent directory must already exist')
 temps=[]
 try:
  sql=args.source_sql
  if sql is None:print('Downloading OMIA database (approximately 190 MiB)...',flush=True);sql=download(SOURCE);temps.append(sql)
  genes=args.genes_csv
  if genes is None:genes=download(GENES);temps.append(genes)
  result=build(sql,genes)
  f=tempfile.NamedTemporaryFile('w',encoding='utf8',prefix='.donor-screen-',dir=args.output.parent,delete=False)
  temp=Path(f.name);temps.append(temp)
  with f:json.dump(result,f,ensure_ascii=False,indent=2)
  os.replace(temp,args.output);temps.remove(temp)
  print('Database:',args.output,'records:',len(result['records']),'source SHA256:',result['source_sha256'])
 finally:
  for path in temps:
   try:path.unlink()
   except FileNotFoundError:pass
if __name__=='__main__':main()
