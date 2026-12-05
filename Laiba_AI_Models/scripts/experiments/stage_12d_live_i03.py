"""Variant-aware selective fusion development evaluation; predictions are never verified medicines."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
from optimized import experimental_matching as m
from optimized import ingredient_aware_matching as ia
BASE = ROOT/'results/experiments'
MODELS = ('resnet50','efficientnet_b0','efficientnet_b3','dinov2_small')
ENGINES = ('E01','E02','E05')

import argparse
import json
import subprocess
import tempfile

def rank_i03(h, text_by_engine):
    ids=sorted(m.df.drug_id.astype(str))
    if len(ids)!=168 or len(h)!=672 or h.duplicated(['model','candidate_id']).any() or set(h.model)!=set(MODELS) or set(text_by_engine)!=set(ENGINES):
        raise ValueError('Incomplete evidence')
    cache={}
    visual=[]; ranks=[]
    for model in MODELS:
        s=h[h.model.eq(model)].set_index('candidate_id').similarity.reindex(ids).to_numpy(float)
        if not np.isfinite(s).all(): raise RuntimeError('Invalid visual scores')
        visual.append((s-s.min())/max(s.max()-s.min(),1e-12))
        ranks.append(pd.Series(s).rank(ascending=False,method='average').to_numpy())
    scores=[]; evidence=[]
    for engine in ENGINES:
        t=text_by_engine[engine]
        if t not in cache: cache[t]={c['drug_id']:c for c in m.match_medicines_optimized(t,top_k=168)}
        cs=cache[t]; evidence.append(cs)
        scores.append(np.array([cs.get(d,{}).get('matching_score',0)*(.3 if cs.get(d,{}).get('numeric_strength_status')=='MISMATCH' else 1) for d in ids])/100)
    p,q,e=scores; paddle=np.maximum(p,q); text=np.maximum(paddle,.9*e)
    vis=np.mean(visual,axis=0); b3=visual[2]
    # Rank evidence is bounded; zero OCR evidence is not a positive text vote.
    rr=lambda a: np.where(a>0,1/pd.Series(a).rank(ascending=False,method='average').to_numpy(),0)
    strong=np.array([any(c.get('brand_score',0)>=90 and c.get('generic_score',0)>=85 and c.get('numeric_strength_status')=='MATCH' and not c.get('review_required',True) for c in [x.get(d,{}) for x in evidence]) for d in ids])
    allowed=text>0
    variants={'A01':p,'A02':.85*p+.15*b3,'A03':.85*text+.15*vis,'A04':.85*rr(text)+.15*np.mean([1/r for r in ranks],axis=0),'A05':text+.08*b3*(text>=max(text.max()-.15,0)),'A06':text+.08*vis+.06*strong+.03*((paddle>0)&(e>0))*np.minimum(paddle,e)}
    # Protect independently supported exact strength evidence, including combinations.
    exact=np.array([any(c.get('numeric_strength_status')=='MATCH' and c.get('brand_score',0)>=85 and c.get('generic_score',0)>=85 for c in [x.get(d,{}) for x in evidence]) for d in ids])
    conflict=np.array([any(c.get('numeric_strength_status')=='MISMATCH' and c.get('brand_score',0)>=85 for c in [x.get(d,{}) for x in evidence]) for d in ids])
    base_order=sorted(np.flatnonzero(p>0),key=lambda j:(-p[j],ids[j]))
    j0=base_order[0] if base_order else None
    protected=j0 is not None and exact[j0] and not conflict[j0]
    adaptive=variants['A06'].copy()
    selective=adaptive+.12*exact-.15*conflict
    # Only protect a baseline candidate if the OCR evidence supports its strength.
    guarded=selective.copy()
    if protected: guarded[j0]=max(guarded.max()+1,guarded[j0])
    # Conservative alternative: visual assistance only for weak baseline evidence.
    conservative=selective.copy()
    if j0 is not None and (protected or (p[j0]>=.8 and not conflict[j0])):
        conservative[j0]=conservative.max()+1
    variants.update({'C01':selective,'C02':guarded,'C03':conservative})
    # Compare only candidates in the existing C03 shortlist. No expected labels used.
    shortlist=sorted(np.flatnonzero(allowed),key=lambda j:(-conservative[j],ids[j]))[:5]
    d1=conservative.copy(); d2=conservative.copy()
    if shortlist:
        leader=shortlist[0]
        rows=[m.df.loc[m.df.drug_id.eq(ids[j])].iloc[0] for j in shortlist]
        brands=[m.normalize_text(m.get_value(r,'brand_name')) for r in rows]
        # Explicit brand family, not fuzzy similarity of unrelated names.
        family=[j for j,b in zip(shortlist,brands) if b and b==brands[0]]
        def votes(j):
            cs=[x.get(ids[j],{}) for x in evidence]
            return sum(c.get('brand_score',0)>=90 and c.get('generic_score',0)>=85 and c.get('numeric_strength_status')=='MATCH' and c.get('dosage_form_status') not in ('MISMATCH','AMBIGUOUS') and c.get('release_status') in ('MATCH','NOT_SPECIFIED') for c in cs)
        # Repeated exact numeric evidence is a ranking signal, not verification.
        supported=[j for j in family if j!=leader and votes(j)>=2 and votes(j)>votes(leader) and not conflict[j]]
        if len(supported)==1 and not protected:
            d1[supported[0]]=d1.max()+1
        d2=d1.copy()
        # Preserve a textual baseline over an unsupported same-brand strength override.
        # This is a conservative ranking preference, not a confirmed strength match.
        if j0 is not None and j0 in family and j0!=leader and not conflict[j0] and not exact[leader] and votes(leader)==0 and p[j0]>=.6:
            if d1[leader]>=max(d1[j] for j in shortlist):
                d2[j0]=d2.max()+1
    variants.update({'D01':d1,'D02':d2})
    d02_order=sorted(np.flatnonzero(allowed),key=lambda j:(-d2[j],ids[j]))[:5]
    texts=[text_by_engine[engine] for engine in ENGINES]
    variants.update(ia.rerank(ids,d02_order,d2,texts,evidence,conflict))
    order=sorted(np.flatnonzero(allowed),key=lambda j:(-variants['I03'][j],ids[j]))
    return {'configuration':'I03','prediction':ids[order[0]] if order else 'NO_PREDICTION','top5_ids':[ids[j] for j in order[:5]],'accepted':False,'verified':False}

def worker(kind, image, output):
    if kind=='visual':
        from stage_12b_live_visual import visual_scores
        visual_scores(image).to_csv(output,index=False)
        return
    import cv2
    import stage_09d3f_ocr_engine_comparison as o
    configs={'paddleocr':[('E01','original'),('E02','clahe')],'easyocr':[('E05','original')]}
    results={}
    with tempfile.TemporaryDirectory() as tmp:
        img=o.load_image(image)
        for key,method in configs[kind]:
            p=Path(tmp)/(key+'.png')
            if not cv2.imwrite(str(p),o.preprocess(img,method)):
                raise RuntimeError('Cannot write temporary image')
            results[key]=o.run_ocr(kind,p)
    output.write_text(json.dumps(results,ensure_ascii=False),encoding='utf-8')

def recognize(image):
    image=Path(image).resolve(strict=True)
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for kind,filename in [('visual','visual.csv'),('paddleocr','paddle.json'),('easyocr','easy.json')]:
            subprocess.run([sys.executable,str(Path(__file__).resolve()),'--image',str(image),'--worker',kind,'--output',str(folder/filename)],check=True)
        h=pd.read_csv(folder/'visual.csv')
        o=json.loads((folder/'paddle.json').read_text(encoding='utf-8'))
        o.update(json.loads((folder/'easy.json').read_text(encoding='utf-8')))
        result=rank_i03(h,{k:v['text'] for k,v in o.items()})
        result['ocr']=o
        result['image_path']=str(image)
        return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--image',type=Path,required=True)
    p.add_argument('--worker',choices=['visual','paddleocr','easyocr'])
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    if a.worker:
        if not a.output: p.error('--output required for worker')
        worker(a.worker,a.image,a.output)
        return
    result=recognize(a.image)
    out=a.output or BASE/'stage_12d_live_i03'/'prediction.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(result,indent=2,ensure_ascii=False))
    print('Saved:',out)

if __name__=='__main__': main()
