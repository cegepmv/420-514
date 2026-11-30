"""Générateur reproductible du lot 01 (Pillow, NumPy, imageio)."""
from pathlib import Path
import math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio.v2 as imageio

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'static' / 'animations' / 'ml' / 'fondations'
OUT.mkdir(parents=True,exist_ok=True)
W,H=960,540
INK='#10243D'; MUTED='#56687C'; BG='#F7F9FC'; WHITE='#FFFFFF'
BLUE='#3278DC'; TEAL='#089F94'; AMBER='#E8A43A'; PINK='#D95785'; VIOLET='#8266DD'; GRAY='#DEE6EE'
fontdir=Path('/usr/share/fonts/truetype/dejavu')
F=lambda size,bold=False:ImageFont.truetype(str(fontdir/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),size)
RNG=np.random.default_rng(11)

def txt(d,pos,t,size=19,color=INK,bold=False,anchor=None):
 d.text(pos,str(t),font=F(size,bold),fill=color,anchor=anchor)
def roundrect(d,xy,fill=WHITE,outline=None,r=16,width=1):
 d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=width)
def arrow(d,a,b,color=BLUE,width=4):
 d.line((a,b),fill=color,width=width)
 ang=math.atan2(b[1]-a[1],b[0]-a[0]); sz=12
 l=(b[0]-sz*math.cos(ang-.52),b[1]-sz*math.sin(ang-.52)); r=(b[0]-sz*math.cos(ang+.52),b[1]-sz*math.sin(ang+.52))
 d.polygon([b,l,r],fill=color)
def base(title,tag,p,sub):
 im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
 d.rectangle((0,0,W,10),fill=BLUE)
 txt(d,(44,34),tag.upper(),14,BLUE,True)
 txt(d,(44,63),title,32,INK,True)
 txt(d,(45,112),sub,17,MUTED)
 d.rounded_rectangle((44,503,916,509),radius=4,fill=GRAY)
 d.rounded_rectangle((44,503,44+int(872*p),509),radius=4,fill=TEAL)
 txt(d,(916,516),'ML VISUALISÉ  •  LOT 01',12,MUTED,anchor='ra')
 return im,d

def stage(p,n):return min(n-1,int(p*n))

def features(p):
 im,d=base('Caractéristiques, cible et labels','ML-002',p,'Une observation = des caractéristiques X et une réponse y')
 x0=48;y0=159;cw=[85,172,147,160,140];heads=['ID','Montant ($)','Pays','Heure','Fraude (y)']
 rows=[['T01','84','CA','09:20','Non'],['T02','1 450','FR','02:10','Oui'],['T03','67','CA','14:05','Non'],['T04','3 200','US','03:40','Oui']]
 xs=[x0];
 for w in cw:xs.append(xs[-1]+w)
 step=stage(p,4)
 for j in range(5):
  hcolor=TEAL if (step>=1 and j in [1,2,3]) else (PINK if step>=2 and j==4 else INK)
  d.rectangle((xs[j],y0,xs[j+1]-3,y0+42),fill=hcolor)
  txt(d,((xs[j]+xs[j+1])/2,y0+21),heads[j],14,WHITE,True,anchor='mm')
 for r,row in enumerate(rows):
  for j,v in enumerate(row):
   col='#E4F7F3' if step>=1 and j in [1,2,3] else ('#FDE7EF' if step>=2 and j==4 else (WHITE if r%2==0 else '#F0F4F8'))
   d.rectangle((xs[j],y0+45+r*42,xs[j+1]-3,y0+83+r*42),fill=col)
   txt(d,((xs[j]+xs[j+1])/2,y0+64+r*42),v,16,INK,anchor='mm')
 if step>=1:
  roundrect(d,(103,400,427,468),fill='#E2F7F3',outline=TEAL,r=12,width=2)
  txt(d,(265,423),'X : caractéristiques',21,TEAL,True,anchor='mm')
  txt(d,(265,449),'Montant • Pays • Heure',15,INK,anchor='mm')
 if step>=2:
  roundrect(d,(495,400,794,468),fill='#FCE5EE',outline=PINK,r=12,width=2)
  txt(d,(645,423),'y : cible / label',21,PINK,True,anchor='mm')
  txt(d,(645,449),'Fraude : Oui ou Non',15,INK,anchor='mm')
 if step==3: txt(d,(804,216),'Le modèle apprend',15,BLUE,True)
 return im

def split(p):
 im,d=base('Entraînement · Validation · Test','ML-003',p,'Des données séparées pour apprendre, choisir et évaluer')
 cells=[(92+(i%15)*51,176+(i//15)*38) for i in range(60)]
 perm=np.random.default_rng(22).permutation(60); labels=np.zeros(60,dtype=int);labels[perm[36:48]]=1;labels[perm[48:]]=2
 colors=[BLUE,TEAL,AMBER]; progress=min(60,int(p*77));
 for i,(x,y) in enumerate(cells):
  idx=labels[i]; col=colors[idx] if i<progress else '#CFD9E5'
  d.ellipse((x-10,y-10,x+10,y+10),fill=col)
 legends=[('Entraînement',36,BLUE,'60 %','Apprendre les paramètres'),('Validation',12,TEAL,'20 %','Choisir les réglages'),('Test',12,AMBER,'20 %','Évaluer une seule fois')]
 for j,(lab,c,col,frac,desc) in enumerate(legends):
  xx=60+j*300; yy=370
  roundrect(d,(xx,yy,xx+278,466),WHITE,'#D8E3EF',12,2)
  d.ellipse((xx+13,yy+14,xx+30,yy+31),fill=col)
  txt(d,(xx+39,yy+14),lab,17,INK,True)
  txt(d,(xx+15,yy+47),frac+'  •  '+desc,13,MUTED)
 if p>.82: txt(d,(480,483),'Le test reste isolé des choix de modèle.',15,PINK,True,anchor='mm')
 return im

def supervised(p):
 im,d=base('Apprentissage supervisé','ML-005',p,'Apprendre à prédire une étiquette à partir d’exemples connus')
 roundrect(d,(60,151,614,466),WHITE,'#DCE5EF',15,2)
 d.line((110,420,575,420),fill='#92A4B5',width=2);d.line((110,420,110,192),fill='#92A4B5',width=2)
 pts=np.random.default_rng(33).uniform(0,1,(36,2))
 cls=(pts[:,1]>.77-0.71*pts[:,0]).astype(int)
 for i,(a,b) in enumerate(pts):
  x,y=130+420*a,405-188*b
  col=BLUE if cls[i] else PINK
  if i <= p*46:
   d.ellipse((x-6,y-6,x+6,y+6),fill=col)
 progress=max(0,min(1,(p-.37)/.35));
 if progress>0:
  x1=155;y1=405-188*(.77-.71*.06+(.24*(1-progress)))
  x2=548;y2=405-188*(.77-.71*.95-(.14*(1-progress)))
  d.line((x1,y1,x2,y2),fill=TEAL,width=5)
 if p>.75:
  x,y=440,280;d.ellipse((x-10,y-10,x+10,y+10),fill=AMBER,outline=INK,width=2)
  txt(d,(456,272),'Nouvelle donnée',15,INK,True)
 roundrect(d,(644,160,901,452),WHITE,'#DCE5EF',16,2)
 txt(d,(671,187),'1. Exemples étiquetés',17,INK,True)
 txt(d,(671,226),'●  Classe A',17,PINK)
 txt(d,(671,258),'●  Classe B',17,BLUE)
 txt(d,(671,312),'2. Apprendre',17,INK,True)
 txt(d,(671,339),'Une frontière',15,MUTED)
 txt(d,(671,368),'3. Prédire',17,INK,True)
 txt(d,(671,395),'Sur de nouvelles',15,MUTED)
 txt(d,(671,415),'observations',15,MUTED)
 return im

def unsupervised(p):
 im,d=base('Apprentissage non supervisé','ML-006',p,'Découvrir des regroupements sans étiquettes connues')
 roundrect(d,(54,151,706,468),WHITE,'#DCE5EF',16,2)
 centers=np.array([[.22,.25],[.76,.25],[.48,.76]])
 pts=np.vstack([np.random.default_rng(101+i).normal(c,.095,(20,2)) for i,c in enumerate(centers)])
 initial=np.array([[.19,.64],[.77,.67],[.60,.16]])
 mu=initial.copy(); states=[mu.copy()]; assignments=[]
 for k in range(4):
  lab=((pts[:,None,:]-mu[None,:,:])**2).sum(axis=2).argmin(1)
  assignments.append(lab.copy());mu=np.vstack([pts[lab==j].mean(0) if np.any(lab==j) else mu[j] for j in range(3)])
  states.append(mu.copy())
 ix=min(3,int(max(0,p-.20)*5)); lab=assignments[ix]
 for i,(a,b) in enumerate(pts):
  x=92+560*a;y=434-248*b
  color='#98A9B9' if p<.22 else [BLUE,TEAL,PINK][lab[i]]
  d.ellipse((x-6,y-6,x+6,y+6),fill=color)
 if p>=.22:
  c=states[min(4,ix+1)]
  for j,(a,b) in enumerate(c):
   x=92+560*a;y=434-248*b
   d.line((x-10,y-10,x+10,y+10),fill=INK,width=4)
   d.line((x-10,y+10,x+10,y-10),fill=INK,width=4)
 roundrect(d,(726,163,909,449),WHITE,'#DCE5EF',15,2)
 txt(d,(744,187),'Sans labels',18,INK,True)
 txt(d,(744,226),'1. Distances',16,INK)
 txt(d,(744,267),'2. Groupes',16,INK)
 txt(d,(744,308),'3. Centroïdes',16,INK)
 txt(d,(744,355),f'Itération : {ix+1}',17,TEAL,True)
 txt(d,(744,409),'Exemple K-means',13,MUTED)
 return im

def pipeline(p):
 im,d=base('Pipeline de Machine Learning','ML-004',p,'Un processus complet, reproductible, du problème à la prédiction')
 names=[('Données','Collecter'),('Préparation','Nettoyer'),('Séparation','Train / test'),('Entraînement','Ajuster'),('Évaluation','Mesurer'),('Prédiction','Inférence')]
 xx=[54,204,354,504,654,804];st=min(5,int(p*6))
 for j,(title,subtitle) in enumerate(names):
  x=xx[j]; y=220
  col=TEAL if j==st else (BLUE if j<st else '#E7EEF6')
  textcol=WHITE if j<=st else INK
  roundrect(d,(x,y,x+128,y+120),col,None,15)
  txt(d,(x+64,y+37),str(j+1).zfill(2),24,textcol,True,anchor='mm')
  txt(d,(x+64,y+76),title,13,textcol,True,anchor='mm')
  txt(d,(x+64,y+99),subtitle,12,textcol,anchor='mm')
  if j<5: arrow(d,(x+130,y+62),(xx[j+1]-6,y+62),BLUE,3)
 boxtexts=[
  'Données brutes : observations et variables',
  'Valeurs manquantes, encodage et mise à l’échelle',
  'Séparer pour éviter toute fuite de données',
  'Ajuster les paramètres uniquement sur le train',
  'Tester sur des données jamais vues',
  'Appliquer exactement les transformations apprises'
 ]
 roundrect(d,(65,383,896,465),WHITE,'#DCE5EF',14,2)
 txt(d,(89,405),f'ÉTAPE {st+1} — {names[st][0].upper()}',16,BLUE,True)
 txt(d,(89,435),boxtexts[st],18,INK)
 return im

SPECS=[('ml-002-features-target-labels',features,'Caractéristiques, cible et labels'),('ml-003-train-validation-test',split,'Séparation entraînement, validation et test'),('ml-005-apprentissage-supervise',supervised,'Apprentissage supervisé'),('ml-006-apprentissage-non-supervise',unsupervised,'Apprentissage non supervisé'),('ml-004-pipeline-ml',pipeline,'Pipeline de Machine Learning')]

def export(name,fn,title):
 fps=8;n=32
 frames=[fn(i/(n-1)) for i in range(n)]
 # MP4 quality/web-friendly
 mp4=OUT/(name+'.mp4')
 wr=imageio.get_writer(str(mp4),fps=fps,codec='libx264',quality=7,macro_block_size=16,ffmpeg_params=['-pix_fmt','yuv420p','-movflags','+faststart'])
 for im in frames:wr.append_data(np.asarray(im))
 wr.close()
 # Resize GIF, controlled palette; per-frame quantization for accurate colors
 gif=OUT/(name+'.gif')
 small=[im.resize((768,432),Image.Resampling.LANCZOS).quantize(colors=96,method=Image.Quantize.FASTOCTREE) for im in frames]
 small[0].save(gif,save_all=True,append_images=small[1:],duration=125,loop=0,optimize=True,disposal=2)
 frames[23].save(OUT/(name+'-poster.png'),optimize=True)
 return {'id':name.split('-')[1],'title':title,'gif':'fondations/'+gif.name,'mp4':'fondations/'+mp4.name,'poster':'fondations/'+name+'-poster.png','duration_seconds':n/fps}

if __name__=='__main__':
 manifest=[]
 for name,fn,title in SPECS:
  print('Generating',name,flush=True)
  manifest.append(export(name,fn,title))
 (HERE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 print('COMPLETE')
