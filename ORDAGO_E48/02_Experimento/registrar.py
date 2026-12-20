import sys,csv,json
sys.path.insert(0,'../01_App')
import app
from potente import *
torch.set_num_threads(3);cv.setNumThreads(1)
rows={}
for split,path,labels in [('val','reales/images/val/',[(r['id']+'.jpg',r['real']) for r in csv.DictReader(open('val_comparativa.csv')) if r['metodo']=='E43']),('hist','test/',[(r['archivo'],r['real']) for r in csv.DictReader(open('anterior.csv'))])]:
 for f,gt in labels:
    im=cv.imread(path+f)
    _,cs,_=app.detectar(app.modelo(),im,.5)
    regs=regiones(im)
    rows[f]=[split,json.loads(gt),cs,list(agrupar(im,regs,1088)),list(agrupar(im,regs))]
    print(f,flush=True)
    json.dump(rows,open('trabajo/casos.json','w'),default=float)
