"""Compare retrieval strategies on the checked-in question set."""
import json
import os
os.environ["HF_HUB_OFFLINE"]="1"
os.environ["TRANSFORMERS_OFFLINE"]="1"
os.environ["USE_TF"]="0"
import re
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from assistant.qa import load_handbook
from assistant.retrieval import sections, retrieve, terms

chunks=sections(load_handbook())
cases=[c for c in json.loads(Path('tests/questions.json').read_text()) if c['section']]
results={}

def score(name, rankings):
    top1=sum(r[0].startswith(c['section']+' ') for c,r in zip(cases,rankings))
    top5=sum(any(s.startswith(c['section']+' ') for s in r[:5]) for c,r in zip(cases,rankings))
    results[name]={'top1':top1,'top5':top5,'questions':len(cases)}

keyword=[];bm25=[]
for case in cases:
    query=set(terms(case['question']))
    ranked=sorted(chunks,key=lambda c:len(query & set(terms(c['section']+' '+c['text']))),reverse=True)
    keyword.append([c['section'] for c in ranked[:5]])
    bm25.append([c['section'] for c in retrieve(case['question'],chunks,limit=5)])
score('heading_keyword_overlap',keyword)
score('heading_bm25',bm25)

current = re.split(r'^## Appendix A\b',load_handbook(),maxsplit=1,flags=re.M)[0]
headings=list(re.finditer(r'^### (\d+\.\d+[^\n]*)$',current,re.M))
words=list(re.finditer(r'\S+',current))
fixed=[]
for start in range(0,len(words),60):
    offset=words[start].start()
    previous=[h for h in headings if h.start()<=offset]
    if previous:
        end=words[min(start+79,len(words)-1)].end()
        fixed.append({'section':previous[-1][1].strip(),'text':current[offset:end]})
score('fixed_80_overlap_20_bm25',[[c['section'] for c in retrieve(case['question'],fixed,limit=5)] for case in cases])


if '--vectors' in sys.argv:
    from sentence_transformers import SentenceTransformer
    model=SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2',local_files_only=True)
    docs=model.encode([c['section']+'\n'+c['text'] for c in chunks],normalize_embeddings=True)
    queries=model.encode([c['question'] for c in cases],normalize_embeddings=True)
    ranks=[list((docs@q).argsort()[::-1]) for q in queries]
    score('heading_dense_minilm',[[chunks[i]['section'] for i in rank[:5]] for rank in ranks])
    hybrid=[]
    for dense,lexical in zip(ranks,bm25):
        dense_titles=[chunks[i]['section'] for i in dense]
        fused={c['section']:1/(60+dense_titles.index(c['section'])+1) for c in chunks}
        for rank,title in enumerate(lexical):fused[title]+=1/(60+rank+1)
        hybrid.append(sorted(fused,key=fused.get,reverse=True)[:5])
    score('heading_hybrid_rrf',hybrid)

Path('.local').mkdir(exist_ok=True)
Path('.local/retrieval-results.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
