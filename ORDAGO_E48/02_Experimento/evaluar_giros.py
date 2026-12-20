exec(open('comparar47.py').read().split('with open')[0])
from potente import fusion_giros
giros=json.load(open('trabajo/giros.json'))
for sp in ['val','hist']:
 for t in (0,2,4):
    hit=Counter();fp=Counter();n=0;errores=[]
    for k,r in cases.items():
        if sp!=r[0] or k not in giros:continue
        real=r[1];ds=list(fusion_giros([r[4]]+giros[k][:t])) if t else r[4]
        out,_=combinar(r[2],seleccionar(ds,.5,.25))
        pred=sorted(x[0] for x in out);n+=real==pred
        if pred!=real:errores.append((k,pred))
        ok=Counter(pred)&Counter(real)
        hit+=ok;fp+=Counter(pred)-ok
    print(sp,t,n,sum(hit.values()),hit[2],hit[7],fp[2],fp[7],errores)
