#!/usr/bin/env python3
"""Corrected R32 train-only H1 fit; reads no dev/test payload."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,resource,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits,threadpool_info
ROOT=Path(__file__).resolve().parents[2];MAN=ROOT/'experiments/r32_fire/source_manifest.json';MM=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json';D=2048
sys.path.insert(0,str(ROOT/'experiments/r32_fire'));import fit_dev as core
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):return sha(Path(p).read_bytes())
def main(data_path,model_dir,out):
 t0=time.perf_counter();threadpool_limits(1);sm=json.loads(MAN.read_text());mm=json.loads(MM.read_text())
 if fsha(MM)!=sm['sentence_encoder_manifest_sha256']:raise SystemExit('MiniLM manifest hash mismatch')
 rows,src=core.verify_payload(Path(data_path),'train',sm)
 if len(rows)!=sm['expected_train_rows']:raise SystemExit('unexpected train row count')
 order=sorted({r['type'] for row in rows for r in row['relations']})
 if len(order)!=18:raise SystemExit('relation label count mismatch')
 texts,y,groups,pairids,bad=core.build_split(rows,order)
 if bad:raise SystemExit('invalid relation reference')
 sys.path.insert(0,str(ROOT/'experiments/r18_minilm_h1'));import run_candidate as r18
 assets=r18.download_assets(Path(model_dir),mm)
 import onnxruntime as ort
 from tokenizers import Tokenizer
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 t=time.perf_counter();sess=ort.InferenceSession(str(Path(model_dir)/'onnx/model_quint8_avx2.onnx'),sess_options=opts,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(Path(model_dir)/'tokenizer.json'));session_s=time.perf_counter()-t
 with threadpool_limits(1):emb,tok_s,enc_s=r18.embed_texts(texts,tok,sess,batch_size=32)
 X=core.lexical_matrix(texts);projection=core.projection();H=core.binarize(emb,projection)
 thA,cvA=core.oof_hdc_threshold(X,y,groups);thB,cvB=core.oof_hdc_threshold(H,y,groups)
 PA=core.prototypes(X,y);PB=core.prototypes(H,y);predA=(cvA>=thA).astype(np.uint8);predB=(cvB>=thB).astype(np.uint8)
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 np.savez_compressed(out/'models.npz',proto_A=PA,proto_B=PB,projection=projection,thresholds=np.array([thA,thB]),train_cv_scores_A=cvA,train_cv_scores_B=cvB,oof_pred_A=predA,oof_pred_B=predB)
 model_hash=fsha(out/'models.npz')
 def metric(p):return {'micro_f1':core.micro_f1(y,p),'exact_set_accuracy':float(np.mean(np.all(y==p,axis=1))),'positive_targets':int(y.sum()),'predicted_labels':int(p.sum())}
 result={'study':'R32 R2 corrected train-only H1 A/B','status':'TRAIN_ONLY_H1_FIT_COMPLETE_TEST_NOT_RUN','attempt_r1_invalid_archive':'results/fire_multilabel_hdc_dev_20261205_r1/README.md','source':src,'source_manifest_sha256':fsha(MAN),'model_manifest_sha256':fsha(MM),'encoder_revision':mm['immutable_revision'],'encoder_assets':assets,'relation_label_order':order,'train_rows':len(rows),'train_pair_count':len(y),'train_sentence_group_count':len(set(groups.tolist())),'train_pair_ids':pairids,'train_group_fingerprints':groups.tolist(),'train_class_positive_counts':{r:int(y[:,i].sum()) for i,r in enumerate(order)},'thresholds':{'A_lexical_hdc':thA,'B_minilm_hdc':thB},'oof_metrics':{'A_lexical_hdc':metric(predA),'B_minilm_hdc':metric(predB),'B_minus_A_micro_f1':metric(predB)['micro_f1']-metric(predA)['micro_f1']},'timing':{'session_init_s':session_s,'tokenization_s':tok_s,'encoder_s':enc_s,'batch_size':32,'ort_threads':1,'threadpool_info':threadpool_info()},'memory':{'peak_fit_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'model_archive_bytes':(out/'models.npz').stat().st_size},'environment':{'python':platform.python_version(),'numpy':np.__version__,'sklearn':__import__('sklearn').__version__,'onnxruntime':ort.__version__,'tokenizers':__import__('tokenizers').__version__,'platform':platform.platform(),'cpu_model':next((q.split(':',1)[1].strip() for q in Path('/proc/cpuinfo').read_text().splitlines() if q.lower().startswith('model name')),None),'elapsed_s':time.perf_counter()-t0},'models_sha256':model_hash,'runner_sha256':fsha(Path(__file__)),'dev_opened_by_runner':False,'test_opened':False}
 (out/'train_result.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'status':result['status'],'train_pairs':len(y),'groups':result['train_sentence_group_count'],'A_oof_f1':metric(predA)['micro_f1'],'B_oof_f1':metric(predB)['micro_f1'],'B_minus_A':result['oof_metrics']['B_minus_A_micro_f1'],'elapsed_s':result['environment']['elapsed_s']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--model-dir',required=True);p.add_argument('--out',required=True);a=p.parse_args();main(a.train,a.model_dir,a.out)
