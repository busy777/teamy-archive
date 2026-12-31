import json,sys
s=open('repo/index.html',encoding='utf-8').read()
i=s.find('const DATA = [');start=i+len('const DATA = ');j=s.find('];',start)
data=json.loads(s[start:j+1])
ids=[e.get('id') for e in data];urls=[e.get('url') for e in data]
errs=[]
if len(ids)!=len(set(ids)):errs.append('duplicate id')
if any(not x for x in ids):errs.append('empty id')
if len(urls)!=len(set(urls)):errs.append('duplicate url')
if [e['n'] for e in data]!=list(range(1,len(data)+1)):errs.append('numbering')
print('entries',len(data),'errors',errs or 'none')
sys.exit(1 if errs else 0)
