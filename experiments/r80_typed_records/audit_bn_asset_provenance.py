#!/usr/bin/env python3
"""Metadata-only provenance/license screen for likely R80 source BN assets."""
from __future__ import annotations
import argparse,hashlib,json,re,urllib.request
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[2]
PAGES=['discrete-small.html','discrete-medium.html','discrete-verylarge.html','discrete-massive.html']
NETWORKS={'ASIA':['asia'],'ALARM':['alarm'],'CHILD':['child'],'INSURANCE':['insurance'],'MUNIN':['munin']}
BASE='https://www.bnlearn.com/bnrepository/'
def sha(b):return hashlib.sha256(b).hexdigest()
class PageParser(HTMLParser):
 def __init__(self):super().__init__();self.license_urls=[];self.entries=[];self.block_depth=0;self.block='';self.current_h3=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a' and a.get('rel')=='license' and a.get('href'):self.license_urls.append(a['href'])
  if tag=='div' and 'about-box' in a.get('class','').split():self.block_depth=1;self.block=''
  elif self.block_depth and tag=='div':self.block_depth+=1
  if self.block_depth:self.block+=f'<{tag} '+ ' '.join(f'{k}="{v}"' for k,v in attrs)+ '>'
 def handle_data(self,data):
  if self.block_depth:self.block+=data
 def handle_endtag(self,tag):
  if self.block_depth:
   self.block+=f'</{tag}>'
   if tag=='div':self.block_depth-=1
   if self.block_depth==0:
    h=re.search(r'<h3\b[^>]*>(.*?)</h3>',self.block,re.S)
    if h:
     name=re.sub(r'<.*?>','',h.group(1)).strip()
     links=re.findall(r'<a\s+href="([^"]+\.bif(?:\.gz)?)"',self.block,re.I)
     self.entries.append({'network_title':name,'bif_links':links})

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 pages={}
 for path in PAGES:
  req=urllib.request.Request(BASE+path,headers={'User-Agent':'legacy-architecture-revival-provenance-audit/1.0'})
  with urllib.request.urlopen(req,timeout=30) as r:
   raw=r.read(300000)
   if r.headers.get('Content-Type','').split(';')[0]!='text/html':raise ValueError('unexpected non-HTML metadata response')
  p=PageParser();p.feed(raw.decode('utf-8'))
  pages[path]={'url':BASE+path,'html_sha256':sha(raw),'page_license_links':sorted(set(p.license_urls)),'network_entries':p.entries}
 matches={}
 for group,needles in NETWORKS.items():
  found=[]
  for path,data in pages.items():
   for e in data['network_entries']:
    if any(n in e['network_title'].lower() for n in needles):found.append({'page':path,**e})
  matches[group]=found
 report={'study':'R80 Bayesian-network source asset provenance screen','status':'METADATA_ONLY_SOURCE_CANDIDATES_IDENTIFIED; ASSET_RIGHTS_AND_SUBNETWORK_MAPPING_UNRESOLVED','source':'bnlearn.com/bnrepository','pages':pages,'candidate_network_page_matches':matches,'network_groups_from_R80_fit':['ALARM','ASIA','CHILD','INSURANCE','MUNIN'],'full_paper_source_mapping_found':False,'exact_r80_subnetwork_to_bif_mapping_found':False,'per_download_bif_file_license_verified':False,'bif_or_cpt_payload_fetched':False,'files_saved_from_external_sources':False,'legal_observation':'BN repository HTML pages link CC BY-SA 3.0 for page contents. The audit did not establish that this license explicitly covers linked BIF files. The QUITE paper acknowledges permission from bnlearn author Marco Scutari to use BNs, but that statement is for the paper authors and does not specify downstream redistribution rights for each original asset. Do not download, redistribute, or build a public derived asset until exact source mapping and applicable rights are documented.','limits':['Network name matches identify candidates only; the paper does not map each QUITE subnetwork to these exact BIF files.','MUNIN has multiple repository subnetwork variants and the R80 munin0 target is not identified as one of them.','The bnlearn package mirror contains its own GPL (>=2) license and selected RDA data objects; that package license does not establish the license of distinct linked repository assets.']}
 a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({'status':report['status'],'pages':len(pages),'candidate_matches':{k:len(v) for k,v in matches.items()},'bif_fetched':False},sort_keys=True))
if __name__=='__main__':main()
