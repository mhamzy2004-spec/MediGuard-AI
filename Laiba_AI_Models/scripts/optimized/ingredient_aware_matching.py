"""Conservative ingredient evidence for development ranking, not verification."""
import re
from . import experimental_matching as m

ALIASES = {'acetylsalicylic acid': 'aspirin', 'clopidogrel bisulfate': 'clopidogrel', 'clopidogrel bisulphate': 'clopidogrel', 'metformin hcl': 'metformin'}
def canonical(s):
    s=m.normalize_ingredient(s)
    return ALIASES.get(s,s)

def ingredients(s):
    return set(map(canonical,m.split_ingredients(s)))

# Only explicit adjacent ingredient/strength mentions; no inference from order.
def evidence(text, names):
    text=m.normalize_strength_text(text)
    result={}
    for name in names:
        forms={name}|{k for k,v in ALIASES.items() if v==name}|{k for k,v in m.INGREDIENT_ALIASES.items() if v==name}
        for form in forms:
            pattern=r'(?<!\w)'+r'\s+'.join(map(re.escape,form.split()))+r'(?!\w)'
            for hit in re.finditer(pattern,text):
                result.setdefault(name,set())
                tail=text[hit.end():]
                match=re.match(r'\s*(?:(?:usp|bp|hcl|hydrochloride|bisulfate|bisulphate)\b[\s.:]*)*[\s.:=]*(\d+(?:\.\d+)?)\s*(mg|mcg|ug|g)\b(?!\s*/\s*(?:ml|g|dose))',tail)
                if match:
                    try: result[name].add(m.normalize_strength(*match.groups()))
                    except (ValueError,ArithmeticError): pass
    return result

def expected_values(strength):
    # Preserve multiplicity; only simple explicit mass expressions supported.
    s=m.normalize_strength_text(strength)
    if not re.fullmatch(r'\s*\d+(?:\.\d+)?\s*(?:mg|mcg|ug|g)(?:\s*[/+]\s*\d+(?:\.\d+)?\s*(?:mg|mcg|ug|g))*\s*',s): return []
    return [m.normalize_strength(n,u) for n,u in re.findall(r'(\d+(?:\.\d+)?)\s*(mg|mcg|ug|g)\b',s)]

def rerank(ids, order, scores, texts, candidate_evidence, conflicts):
    import numpy as np
    out={k:scores.copy() for k in ('I01','I02','I03')}
    if not order: return out
    rows={j:m.df.loc[m.df.drug_id.eq(ids[j])].iloc[0] for j in order}
    names={j:ingredients(m.get_value(r,'generic_name')) for j,r in rows.items()}
    universe=set().union(*names.values())
    observed=[evidence(t,universe) for t in texts]
    leader=order[0]
    def brand(j): return m.normalize_text(m.get_value(rows[j],'brand_name'))
    def related(j):
        a,b=brand(j),brand(leader)
        return bool(a and b and (a==b or a.startswith(b+' ') or b.startswith(a+' ')))
    def support(j,paired):
        if not related(j) or conflicts[j] or not names[j]: return False
        if not any(e.get(ids[j],{}).get('brand_score',0)>=85 for e in candidate_evidence): return False
        vals=expected_values(m.get_value(rows[j],'strength'))
        for obs in observed:
            if set(obs)!=names[j]: continue
            if not paired: return True
            if len(vals)!=len(names[j]) or any(len(obs[n])!=1 for n in names[j]): continue
            if sorted(v for n in names[j] for v in obs[n])==sorted(vals): return True
        return False
    for key,paired in [('I01',False),('I02',True),('I03',True)]:
        supported=[j for j in order if support(j,paired)]
        if len(supported)!=1 or supported[0]==leader: continue
        j=supported[0]
        # I03 only resolves a combination with equal explicit ingredient strengths;
        # unequal ingredient-to-dose mapping is not established by the dataset order.
        if key=='I03':
            vals=expected_values(m.get_value(rows[j],'strength'))
            if len(names[j])<2 or len(set(vals))!=1 or not names[leader]<names[j]: continue
        out[key][j]=max(scores)+1
    return out
