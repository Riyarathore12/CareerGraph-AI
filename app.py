from flask import Flask,render_template,request,jsonify
import requests,re,io,csv
from pypdf import PdfReader
from collections import Counter
app=Flask(__name__)
BASE='https://www.onetcenter.org/dl_files/database/db_30_0_text/'
@app.get('/')
def home(): return render_template('index.html')
@app.post('/analyze')
def analyze():
 try:
  f=request.files.get('resume'); text=request.form.get('skills','')
  if f and f.filename: text+=' '+ ' '.join(p.extract_text() or '' for p in PdfReader(io.BytesIO(f.read())).pages)
  user=request.form.get('github','').strip(); langs=Counter()
  if user:
   if not re.fullmatch(r'[A-Za-z0-9-]{1,39}',user): raise ValueError('Invalid GitHub username')
   r=requests.get(f'https://api.github.com/users/{user}/repos',params={'per_page':100,'sort':'updated'},timeout=25);r.raise_for_status()
   for repo in r.json():
    if not repo['fork'] and repo['language']: langs[repo['language']]+=1
   text+=' '+ ' '.join(langs)
  tech=request.files.get('technology'); occ=request.files.get('occupations')
  if not tech or not occ: raise ValueError('Upload O*NET Technology Skills.txt and Occupation Data.txt')
  def rows(f): return list(csv.DictReader(io.StringIO(f.read().decode('utf-8-sig')),delimiter='\t'))
  titles={r['O*NET-SOC Code']:r['Title'] for r in rows(occ)}; roles={}
  for r in rows(tech):
   code=r['O*NET-SOC Code']; skill=r['Example'].strip()
   if skill: roles.setdefault(code,set()).add(skill)
  def match(s): return bool(re.search(r'(?<!\w)'+re.escape(s)+r'(?!\w)',text,re.I))
  result=[]
  for code,skills in roles.items():
   if code not in titles: continue
   found=sorted(s for s in skills if match(s)); missing=sorted(skills-set(found))
   if found: result.append(dict(title=titles[code],matched=found,missing=missing,score=round(100*len(found)/len(skills),1)))
  result.sort(key=lambda x:(x['score'],len(x['matched'])),reverse=True)
  return jsonify(roles=result[:20],languages=dict(langs),occupations=len(roles))
 except Exception as e: return jsonify(error=str(e)),400
