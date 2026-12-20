from pathlib import Path
import cv2 as cv,numpy as np,torch,sys
from ultralytics import YOLO
from scipy.optimize import linear_sum_assignment
torch.set_num_threads(3);cv.setNumThreads(1)
net=YOLO('../01_App/modelos/numeros.pt')
imgs=sorted(Path('sint/train/images').glob('*.jpg'))
assert len(imgs)==400, "Se necesitan las 400 composiciones de E46 en sint/train"
X=[];Y=[];K=[]
for j in range(0,len(imgs),8):
    files=imgs[j:j+8]
    ims=[cv.resize(cv.imread(str(f)),(1024,1024),interpolation=cv.INTER_AREA) for f in files]
    rs=net.predict(ims,imgsz=832,conf=.07,agnostic_nms=True,iou=.45,device='cpu',verbose=False,max_det=12)
    for im,f,r in zip(ims,files,rs):
        boxes=np.loadtxt(f.parents[1]/'labels'/(f.stem+'.txt'))
        pts=r.boxes.xywh.numpy()
        if not len(pts):continue
        targets=[]
        for c,x,y,w,h in boxes:
            for a in [-1,1]:targets.append((int(c),x,y,w,h,a))
        scores=[]
        for c,x,y,w,h,a in targets:
            u=(pts[:,0]/1024-x)/w;v=(pts[:,1]/1024-y)/h
            scores.append(np.hypot(u-a*.33,v-a*.39))
        u,v=linear_sum_assignment(scores)
        for k,l in zip(u,v):
            if scores[k][l]>.30:continue
            if min([scores[t][l] for t in range(8) if t!=k and targets[t][0]!=targets[k][0]]+[1])<scores[k][l]+.085:continue
            x,y,w,h=pts[l];a=48/(max(w,h)*1.6)
            m=np.float32([[a,0,24-x*a],[0,a,24-y*a]])
            X.append(cv.warpAffine(cv.cvtColor(im,cv.COLOR_BGR2GRAY),m,(48,48),borderMode=cv.BORDER_REPLICATE));Y.append(targets[k][0]);K.append(f.name)
    if j%40==0:print(j,len(Y),flush=True)
np.savez_compressed('trabajo/sinteticos_repetidos.npz',x=X,y=Y,nombre=K)
print(np.bincount(Y))
