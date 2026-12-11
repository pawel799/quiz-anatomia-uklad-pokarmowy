# apply10.py: notes_r10/ann_before_r10.json + notes_r10/ops.json -> zdjecia_src/ann.json ; ops: {pid:{idx:["keep",why]|["del",why]|["move",name,x,y,why]],"add":[[name,x,y,why]]}}
import json
B='/workspace/anatomia-quiz/'
A=json.load(open(B+'notes_r10/ann_before_r10.json',encoding='utf-8'))
cur=json.load(open(B+'zdjecia_src/ann.json',encoding='utf-8'))
for k in cur:
    if k not in A: A[k]=cur[k]   # nowe zdjęcia (Netter 342)
O=json.load(open(B+'notes_r10/ops.json',encoding='utf-8'))
for pid,ops in O.items():
    new=[]
    for i,it in enumerate(A[pid]['items']):
        op=ops.get(str(i+1),['keep',''])
        if op[0]=='del': continue
        if op[0]=='move': new.append({**it,'name':op[1],'x':op[2],'y':op[3]})
        else: new.append(it)
    for n,x,y,_ in ops.get('add',[]): new.append({'name':n,'x':x,'y':y})
    A[pid]['items']=new
json.dump(A,open(B+'zdjecia_src/ann.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok',sum(len(v['items']) for v in A.values()))
