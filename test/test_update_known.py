"""Exercise installed update-known-db with a tiny artificial OMIA-like dump."""
import gzip,json,subprocess,tempfile
from pathlib import Path
schemas={
'Variant':'variant_id gene_id phenotype deleterious allele type_id reference_sequence chromosome g_or_m c_or_n p other eva_id acknowledgements inferred_rsid source_id effect_id pathogenicity_id',
'Phene':'phene_id phene_name summary symbol marker clin_feat gen_test inherit_id inherit_text mol_gen map_info history control pathology prevalence defect singlelocus characterised characterised_year characterised_public omia_id gb_species_id genetic_engineering',
'Variant_Phene':'id variant_id species_specific_phene_id',
'Variant_Article':'id variant_id article_id',
'Inherit_Type':'inherit_id inherit_code inherit_name',
'PathogenicityClassification':'pathogenicity_class_id pathogenicity_class_name',
'Article':'article_id title journal volume pages year abstract pubmed_id landmark landmark_comment doi pmia_description pmia_sort_key url article_number'}
rows={
'Variant':[['1','101','Synthetic disease','yes','',None,'build1','chr1','source1:g.41A>G','','','','','','',None,None,'6'],['2','101','Uncertain condition','yes','',None,'build1','chr1','source1:g.42C>T','','','','','','',None,None,'4']],
'Phene':[['1','Synthetic disease','','','','','', '5','','','','','','','','yes','yes','yes',None,'yes','1','111','']],
'Variant_Phene':[['1','1','1'],['2','2','1']],
'Variant_Article':[['1','1','1']],
'Inherit_Type':[['5','R','Autosomal recessive']],
'PathogenicityClassification':[['6','P'],['4','VUS']],
'Article':[['1','A synthetic study','J','1','1','2026','','123','','','10.1234/example','','','','']]}
def sqlvalue(v):return 'NULL' if v is None else "'"+v.replace('\\','\\\\').replace("'","\\'")+"'"
with tempfile.TemporaryDirectory() as d:
 p=Path(d);lines=[]
 for name,cols in schemas.items():
  lines.append('CREATE TABLE `'+name+'` (\n')
  lines.extend('  `'+x+'` text,\n' for x in cols.split())
  lines.append(') ENGINE=InnoDB;\n')
  lines.append('INSERT INTO `'+name+'` VALUES '+','.join('('+','.join(map(sqlvalue,r))+')' for r in rows[name])+';\n')
 lines.append("INSERT INTO `taxonomy_names` VALUES (111,'Synthetic species','','scientific name');\n")
 with gzip.open(p/'input.sql.gz','wt') as f:f.writelines(lines)
 (p/'genes.csv').write_text('gene_id,symbol\n101,EXAMPLE\n')
 output=p/'db.json'
 cmd=['donor-screen','update-known-db','--source-sql',str(p/'input.sql.gz'),'--genes-csv',str(p/'genes.csv'),'--output',str(output)]
 subprocess.run(cmd,check=True)
 data=json.loads(output.read_text());assert len(data['records'])==1
 v=data['records'][0];assert v['species']=='Synthetic species' and v['gene']=='EXAMPLE' and v['classification']=='P' and v['position']==41
 assert v['inheritance']=='Autosomal recessive' and v['references'][0]['doi']=='10.1234/example'
 before=output.read_bytes()
 with gzip.open(p/'input.sql.gz','wt') as f:f.writelines(x.replace('`deleterious`','`changed`') for x in lines)
 assert subprocess.run(cmd,capture_output=True).returncode!=0 and output.read_bytes()==before
 print('Updater filtering, source fields and safe failure: PASS')
