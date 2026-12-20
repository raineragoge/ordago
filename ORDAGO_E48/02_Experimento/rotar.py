exec(open('registrar.py').read().split('rows={}')[0])
cases=json.load(open('trabajo/casos.json'))
rows={}
for f,(sp,gt,cs,ds,extra) in cases.items():
    path='test/' if sp=='hist' else 'reales/images/val/'
    im=cv.imread(path+f)
    rows[f]=list(giros(im))
    print(f,flush=True)
    json.dump(rows,open('trabajo/giros.json','w'),default=float)
