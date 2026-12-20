"""E47. Reutiliza detecciones y recortes para comparar lectores y resoluciones."""
from predecir import cargar,modelo,recorte,p,np,torch,cv,lru_cache
from ordago44 import candidatos,elegir
@lru_cache(None)
def reforzado():
    net=modelo()
    net.load_state_dict(torch.load(p/'lector47.pt',map_location='cpu',weights_only=True))
    return net.eval()
def regiones(im):
    m,net=cargar()
    im=cv.resize(im,(1024,1024),interpolation=cv.INTER_AREA)
    gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
    out=[]
    for size in (832,1088,1408):
        r=m.predict(im,imgsz=size,conf=.025,iou=.45,agnostic_nms=True,device='cpu',verbose=False,max_det=20)[0]
        for b,s,c in zip(r.boxes.xywh.tolist(),r.boxes.conf.tolist(),r.boxes.cls.tolist()):
            out.append((b,s,int(c),size))
    if not out:return []
    ten=torch.tensor(np.stack([recorte(gray,[x,y,w*t,h*t]) for (x,y,w,h),*_ in out for t in (.92,1.08)]))[:,None]
    with torch.inference_mode():
        batch=torch.cat([ten,ten.flip([2,3])])
        def leer(n):return n(batch).softmax(1).reshape(2,-1,2,10).mean((0,2)).numpy()
        return sorted(zip(out,leer(net),leer(reforzado())),key=lambda a:-a[0][1])
def agrupar(im,regs,size=1408):
    grupos=[]
    for (b,s,c,t),a,n in regs:
        if t>size:continue
        g=next((g for g in grupos if np.linalg.norm(np.subtract(b[:2],g[0][0][:2]))<.55*max(b[2:])),None)
        if g is None:g=[];grupos.append(g)
        g.append((b,s,c,a,n))
    ds=[]
    for g in grupos:
        b,s,*_=g[0]
        ds.append(dict(xywh=b,conf=s,yolo=np.average([np.eye(10)[r[2]] for r in g],axis=0,weights=[r[1] for r in g]).tolist(),cnn=np.mean([r[3] for r in g],0).tolist(),nuevo=np.mean([r[4] for r in g],0).tolist()))
    for d in candidatos(im,ds):
        d0=next(r for r in ds if r['xywh']==d['caja'])
        d['nuevo']=d0['nuevo']
        yield d
def seleccionar(ds,peso=.5,voto=0):
    from predecir import V
    arr=[]
    for d in ds:
        pr=(1-voto)*((1-peso)*np.array(d['cnn'])+peso*np.array(d['nuevo']))+voto*np.array(d['yolo'])
        arr.append(dict(d,valor=V[int(pr.argmax())],score=d['conf']*float(pr.max())))
    return elegir(sorted(arr,key=lambda d:-d['score']),umbral=.05,prioridad=0)
def giros(im,angulos=(-35,35,-90,90)):
    im=cv.resize(im,(1024,1024),interpolation=cv.INTER_AREA)
    for ang in angulos:
        M=cv.getRotationMatrix2D((512,512),ang,1.)
        inv=cv.invertAffineTransform(M)
        rot=cv.warpAffine(im,M,(1024,1024),borderMode=cv.BORDER_CONSTANT,borderValue=(110,110,110))
        regs=regiones(rot)
        ds=list(agrupar(rot,regs))
        for d in ds:
            x,y,w,h=d['caja']
            d['caja']=[*(inv@[x,y,1]),w,h]
        yield ds
def fusion_giros(series):
    grupos=[]
    for d in sorted((q for ds in series for q in ds),key=lambda q:-q['conf']):
        b=d['caja']
        g=next((g for g in grupos if np.linalg.norm(np.subtract(b[:2],g[0]['caja'][:2]))<.65*max(b[2:])),None)
        if g is None:g=[];grupos.append(g)
        g.append(d)
    for g in grupos:
        pesos=[d['conf']**2 for d in g]
        yield dict(g[0],**{k:np.average([d[k] for d in g],axis=0,weights=pesos).tolist() for k in ('cnn','nuevo','yolo')})
def fotografiar(im):
    h,w=im.shape[:2]
    regs=regiones(im)
    base=seleccionar(agrupar(im,regs,1088),0,0)
    if h==w:return base,seleccionar(agrupar(im,regs),.5,.25)
    # Conservar la proporción. Se deshace el relleno en el sistema 1024 de la Mesa.
    lado=max(w,h)
    a,b=max(1,round(w*1024/lado)),max(1,round(h*1024/lado))
    l,t=(1024-a)//2,(1024-b)//2
    marco=np.full((1024,1024,3),114,np.uint8)
    marco[t:t+b,l:l+a]=cv.resize(im,(a,b),interpolation=cv.INTER_AREA)
    ds=seleccionar(agrupar(marco,regiones(marco)),.5,.25)
    for d in ds:
        x,y,u,v=d['caja']
        d['caja']=[(x-l)*1024/a,(y-t)*1024/b,u*1024/a,v*1024/b]
    return base,ds
