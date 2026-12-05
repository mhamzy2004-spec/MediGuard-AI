"""Conservative post-ranking gate. Never verifies medicine identity or ingestion."""
from pathlib import Path
import sys
import math
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from optimized import experimental_matching as m


def assess_safety(result):
    prediction = result.get('prediction')
    out = {'status': 'UNCERTAIN', 'medicine_id': None, 'accepted': False,
           'verified': False, 'confirmation_required': True, 'reasons': []}
    rows = m.df.loc[m.df.drug_id.eq(prediction)]
    if len(rows) != 1:
        out['reasons'] = ['NO_VALID_CANDIDATE']
        return out
    row = rows.iloc[0]
    evidence = []
    for key in ('E01', 'E02', 'E05'):
        item = result.get('ocr', {}).get(key, {})
        text = item.get('text', '')
        conf = float(item.get('confidence') or 0)
        if not text.strip() or not math.isfinite(conf) or conf < .85:
            continue
        c = m.match_single_medicine(row, text)
        brand = m.normalize_text(c['brand_name'])
        exact_brand = bool(brand and (' '+brand+' ') in (' '+m.normalize_text(text)+' '))
        evidence.append((key, c, exact_brand))
    if not evidence:
        out['reasons'] = ['INSUFFICIENT_OCR_EVIDENCE']
        return out
    # A clearly conflicting strength is never overridden by visual ranking.
    if any(exact and c['numeric_strength_status']=='MISMATCH' for _,c,exact in evidence):
        out.update(status='UNKNOWN_OR_UNSUPPORTED', reasons=['STRENGTH_MISMATCH'])
        return out
    if not any(exact for _,c,exact in evidence):
        out.update(status='UNKNOWN_OR_UNSUPPORTED', reasons=['BRAND_NOT_CONFIRMED'])
        return out
    if any(exact and (c['numeric_strength_status'] in ('PARTIAL','MISMATCH') or c['dosage_form_status'] in ('MISMATCH','AMBIGUOUS') or c['release_status']=='REVIEW_REQUIRED') for _,c,exact in evidence):
        out['reasons'] = ['CONFLICTING_PRODUCT_EVIDENCE']
        return out
    supported = [(key,c) for key,c,exact in evidence if exact and c['generic_score']==100 and c.get('all_ingredients_detected') and c['numeric_strength_status']=='MATCH' and c['dosage_form_status']=='MATCH' and c['release_status'] in ('MATCH','NOT_SPECIFIED') and not c['review_required'] and not c['combination_medicine']]
    if len(supported)<2:
        out['reasons'] = ['INSUFFICIENT_COMPLETE_PRODUCT_EVIDENCE']
        return out
    # Two preprocessing views are corroboration, not independent clinical evidence.
    out.update(status='CANDIDATE_IDENTIFIED', medicine_id=prediction,
               reasons=['HUMAN_CONFIRMATION_REQUIRED'])
    return out
