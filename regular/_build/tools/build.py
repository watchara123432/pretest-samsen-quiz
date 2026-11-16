import glob, os, json, re, sys
W='/root/w'; OUT=W+'/out'
SETS=json.load(open(W+'/sets.json',encoding='utf8'))
for st in SETS:
    k=st['key']
    parts=[]
    for code in ['math','sci','thai','soc','eng']:
        p=f"{W}/parts/{k}_{code}.js"
        if os.path.exists(p): parts.append(open(p,encoding='utf8').read().strip())
    meta={x:st[x] for x in ['key','year','label','date','order']}
    meta['subjects']=[{'code':c} for c in ['math','sci','thai','soc','eng'] if os.path.exists(f"{W}/parts/{k}_{c}.js")]
    body="/* Pretest สามเสน ห้องเรียนปกติ — "+st['label']+" ปีการศึกษา "+st['year']+" */\nvar REGQ = window.REGQ = window.REGQ || {};\nwindow.REG_SETS = window.REG_SETS || [];\n"+"\n\n".join(parts)+"\n\nREG_SETS.push("+json.dumps(meta,ensure_ascii=False)+");\n"
    open(f"{OUT}/regular/data/{k}.js",'w',encoding='utf8').write(body)
tags="\n".join(f'<script src="regular/data/{st["key"]}.js"></script>' for st in SETS)
t=open(W+'/regular_template.html',encoding='utf8').read().replace('<!--DATA_SCRIPTS-->',tags)
open(OUT+'/regular.html','w',encoding='utf8').write(t)
print('built', [s['key'] for s in SETS])
