"""Gera assets derivados e o JSON da aventura. Uso: python3 tools/construir.py && node tools/empacotar.mjs"""
import hashlib, json, os, re, random
import markdown
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
ID='letras-miudas-eem'; M=f'modules/{ID}/assets'; B='modules/eem-bestiario-ptbr/assets'; ART='/home/claude/art/'
LV='defaultLevel0000'
ST={"coreVersion":"14.369","systemId":"land-of-eem-rpg","systemVersion":"2.2.6","createdTime":1798650000000,"modifiedTime":1798650000000,"lastModifiedBy":None,"compendiumSource":None,"duplicateSource":None,"exportSource":None}
AL="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
def gid(*p):
    n=int(hashlib.sha1(('barriga|'+'|'.join(map(str,p))).encode()).hexdigest(),16); s=''
    for _ in range(16): n,r=divmod(n,62); s+=AL[r]
    return s
# ---------------------------------------------------------------- assets
if os.path.isdir(ART):
    for src,n in (('capa2.jpg','capa'),('porto.jpg','porto'),('ilha.jpg','ilha'),('vila.jpg','vila'),('trono.jpg','trono')):
        i=Image.open(ART+src).convert('RGB')
        if i.width<2000 and i.width>i.height: i=i.resize((i.width*2,i.height*2),Image.LANCZOS)
        i.save(f'assets/cenas/{n}.webp',quality=85)
    i=Image.open(ART+'base_limpa.png').convert('RGB').resize((3072,2048),Image.LANCZOS); i.save('assets/mapas/leviata.webp',quality=88)
    Image.open('/home/claude/Mapa_do_Leviata_numerado.jpg').convert('RGB').resize((1920,1280),Image.LANCZOS).save('assets/mapas/leviata-mestre.webp',quality=85)
    for n in ('odete','marola','ebbra','nivaldo','korbinn','hoona','aldo','izzek'):
        i=Image.open(ART+n+'.png'); i.save(f'assets/retratos/{n}.webp',quality=88)
        i=i.crop(i.getchannel('A').getbbox()); i.thumbnail((512,512),Image.LANCZOS); i.save(f'assets/tokens/{n}.webp',quality=88)
FT='/home/claude/pdf/londrina.ttf'
K=3072/2353
ROOMS={ # sala: (título, pino, polígono) em coordenadas de 2353 px
1:('A boca',(343,896),None),
2:('O esôfago',(505,937),[(338,925),(560,890),(622,885),(622,1040),(488,1092),(488,1236),(385,1240),(258,1030),(330,1020)]),
3:('A despensa',(534,1105),[(490,1078),(722,1078),(722,1235),(640,1255),(490,1245)]),
4:('O lago gástrico',(672,907),[(638,868),(940,868),(1002,1015),(985,1052),(638,1048)]),
5:('Vila Bucho',(707,696),[(668,645),(950,645),(950,730),(925,868),(668,868)]),
6:('As costelas',(672,436),[(405,480),(450,400),(640,380),(900,378),(1062,450),(1062,560),(970,628),(405,588)]),
7:('Os cristais do canto',(1124,421),[(1075,372),(1305,372),(1320,590),(1078,590)]),
8:('O nó dos nervos',(1438,492),[(1390,520),(1460,455),(1580,460),(1655,520),(1690,655),(1390,665)]),
9:('A porta da caveira',(1690,673),[(1640,640),(1760,608),(1882,660),(1882,800),(1620,800)]),
10:('As gaiolas',(1598,856),[(1553,798),(1885,798),(1885,930),(1780,1062),(1553,1062)]),
11:('A geleia',(1124,1110),[(1030,1060),(1455,1045),(1455,1190),(1390,1272),(1100,1272),(1030,1190)]),
12:('O cofre',(1545,1117),[(1490,1065),(1880,1060),(1880,1200),(1820,1272),(1490,1262)]),
13:('A sala do trono',(1078,734),[(1036,688),(1425,688),(1425,932),(1036,932)]),
14:('A saída',(2181,765),[(2190,665),(2262,800),(2255,1000),(2090,985),(2110,740)])}
TILES={}
# a névoa é o próprio Leviatã visto por fora, recortado em um pedaço por sala
import numpy as np, cv2
fora=Image.open(ART+'leviata_fora.png').convert('RGB'); fora.save('assets/mapas/leviata-por-fora.webp',quality=90)
Wm,Hm=fora.size; cob=[n for n,r in ROOMS.items() if r[2]]; ruido=np.random.default_rng(7).normal(0,1,(Hm//32+2,Wm//32+2)).astype(np.float32); ruido=cv2.resize(ruido,(Wm,Hm),interpolation=cv2.INTER_CUBIC)*16
dist=[]
for n in cob:
    m=np.full((Hm,Wm),255,np.uint8); cv2.fillPoly(m,[np.int32(np.array(ROOMS[n][2])*K)],0); dist.append(cv2.distanceTransform(m,cv2.DIST_L2,5)+ruido*(1 if n%2 else -1)*(m>0))
dono=np.argmin(np.stack(dist),0); del dist
dentro=np.abs(np.asarray(fora).astype(int)-np.asarray(Image.open('assets/mapas/leviata.webp').convert('RGB')).astype(int)).max(2).astype(np.uint8)
dentro=cv2.morphologyEx((cv2.GaussianBlur(dentro,(0,0),3)>9).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((41,41),np.uint8)); k_,lab,st_,_=cv2.connectedComponentsWithStats(dentro); dentro=np.isin(lab,[i for i in range(1,k_) if st_[i,4]>3000])
for j,n in enumerate(cob):
    r=((dono==j)&dentro).astype(np.uint8); d_=cv2.distanceTransform(1-r,cv2.DIST_L2,5); al_=np.clip(1-(d_-4)/22,0,1); ys,xs=np.where(al_>0); x0,x1,y0,y1=int(xs.min()),int(xs.max())+1,int(ys.min()),int(ys.max())+1
    t_=fora.crop((x0,y0,x1,y1)); t_.putalpha(Image.fromarray((al_[y0:y1,x0:x1]*255).astype(np.uint8))); t_.save(f'assets/nevoa/sala-{n:02d}.webp',quality=90,exact=True); TILES[n]=(x0,y0,x1-x0,y1-y0)
for n in ROOMS:
    s=128; i=Image.new('RGBA',(s,s),(0,0,0,0)); d=ImageDraw.Draw(i); d.ellipse((5,5,s-6,s-6),fill='#f6e3b4',outline='#2a1a1a',width=9)
    d.text((s/2,s/2+2),str(n),font=ImageFont.truetype(FT,74),fill='#2a1a1a',anchor='mm'); i.save(f'assets/nevoa/pino-{n:02d}.webp')
for d in ('cenas','mapas'):
    for f in os.listdir('assets/'+d):
        i=Image.open(f'assets/{d}/{f}').convert('RGB'); i.thumbnail((360,360)); i.save(f'assets/thumbs/{d}-{f}',quality=80)
# ---------------------------------------------------------------- pastas
def folder(n,t,c,parent=None,so=0): return {"_id":gid('f',t,n),"name":n,"type":t,"folder":parent,"sorting":"m","sort":so,"color":c,"description":"","flags":{},"_stats":ST}
FO={t:folder('Letras Miúdas',t,'#4a2a63') for t in('Actor','Scene','JournalEntry','RollTable','Macro','Playlist')}
Fadv=folder('Adversários','Actor','#a9371d',FO['Actor']['_id'],2); Fnpc=folder('Elenco','Actor','#1d6b66',FO['Actor']['_id'],1)
Fpj=folder('Personagens prontos','Actor','#c4622d',FO['Actor']['_id'],0)
Famb=folder('Ambientação','Scene','#1d6b66',FO['Scene']['_id'],1); Fmap=folder('Mapas','Scene','#a9371d',FO['Scene']['_id'],2)
FOLD=list(FO.values())+[Fpj,Fadv,Fnpc,Famb,Fmap]
# ---------------------------------------------------------------- texto
md=open('src/aventura.md',encoding='utf-8').read().split('\n',4)[4]
md='\n'.join(l for l in md.split('\n') if 'Mapa do Leviatã com as salas numeradas' not in l)
md=re.sub(r'^- \[ \] ',r'- ☐ ',md,flags=re.M)
conv=lambda t: markdown.markdown(t,extensions=['tables','sane_lists'])
SEC=[(s.split('\n',1)[0].strip(),s.split('\n',1)[1]) for s in re.split(r'^## ',md,flags=re.M)[1:]]
sec=dict(SEC)
def h3s(body):
    a=re.split(r'^### ',body,flags=re.M); return a[0],[(x.split('\n',1)[0].strip(),x.split('\n',1)[1]) for x in a[1:]]
FICH=dict(h3s(sec['Fichas completas'])[1])
# ---------------------------------------------------------------- atores
A={}
def token(name,src,size=1,disp=-1,link=False):
    return {"name":name,"displayName":20,"actorLink":link,"appendNumber":False,"prependAdjective":False,"width":size,"height":size,
     "texture":{"src":src,"anchorX":.5,"anchorY":.5,"fit":"contain","scaleX":1,"scaleY":1,"tint":"#ffffff","alphaThreshold":.75},"lockRotation":True,"rotation":0,"alpha":1,"disposition":disp,
     "displayBars":20 if disp==-1 else 0,"bar1":{"attribute":"courage" if disp==-1 else None},"bar2":{"attribute":None},"ring":{"enabled":False},"sight":{"enabled":False,"range":0}}
def actor(k,name,typ,fold,img,tok,system,size=1,disp=-1,link=False,so=0):
    A[k]={"_id":gid('a',k),"name":name,"type":typ,"img":img,"folder":fold['_id'],"sort":so,"system":system,"prototypeToken":token(name.split(' (')[0],tok,size,disp,link),"items":[],"effects":[],"ownership":{"default":0},"flags":{},"_stats":ST}
CO={'goon':-2,'bruiser':0,'champion':2,'':0}
inl=lambda t: re.sub(r'^<p>|</p>$','',conv(t))
COND={'Atordoado':'ATORDOADO','Enredado':'ENREDADO','Engolfado':'ENGOLFADO','Cegos':'CEGOS','Paralisado':'PARALISADO','Enfraquecido':'ENFRAQUECIDO'}
def ficha(k,fich,extra=''):
    """Converte a lista do guia no formato de seções que o Bestiário e a ficha personalizada leem."""
    S_={'hab':[],'Vulnerabilidades':[],'Combate':[],'Derrota':[]}
    for m in re.finditer(r'^- \*\*(.+?)\*\*\s*(.+)$',FICH[fich],flags=re.M):
        n,t=m.group(1).rstrip(':. '),m.group(2)
        if '(só Shanda)' in n:
            if k!='shanda': continue
            n=n.replace(' (só Shanda)','')
        if k=='craca' and n not in('Craca','Craca solta'): continue
        t=inl(t)
        for a,b in COND.items(): t=re.sub(r'\b'+a+r'\b',b,t)
        if n.startswith('No que a vítima vira'): S_['hab'][-1]+='<table class="eem-bestiario"><tbody>'+''.join(f'<tr><td><strong>{a}</strong></td><td>{b.strip().capitalize()}</td></tr>' for a,b in re.findall(r'(\d) ([^,.]+)',t))+'</tbody></table>'
        elif n in('Jeito',): S_['Combate'].append(f'<p>{t[0].upper()+t[1:]}</p>')
        elif n=='Derrotado': S_['Derrota'].append(f'<p>{t[0].upper()+t[1:]}</p>')
        elif n in('Fraqueza','Fraquezas','Focinho'): S_['Vulnerabilidades'].append(f'<p>{"<strong>Focinho.</strong> " if n=="Focinho" else ""}{t}</p>')
        else: S_['hab'].append(f'<p><strong class="ability">{n}</strong> {t}</p>')
    h=extra+'<h3>Habilidades</h3>'+''.join(S_['hab'])
    for x in('Vulnerabilidades','Combate','Derrota'):
        if S_[x]: h+=f'<h3>{x}</h3>'+''.join(S_[x])
    return h
def adv(k,name,slug,cls,lv,cor,at,de,bl,dr,ac,par,typ,keys,fich,size=1,own=False,link=False,extra=''):
    img=f'{M}/retratos/{slug}.webp' if own else f'{B}/art/{slug}.webp'; tok=f'{M}/tokens/{slug}.webp' if own else f'{B}/tokens/{slug}.webp'
    actor(k,name,'adversary',Fadv,img,tok,{"actions":ac,"attack":at,"block":bl,"class":cls,"courage":{"max":cor,"value":cor},"defense":de,"description":ficha(k,fich,extra),"dread":'1'+dr,"dreadDie":dr,"dreadMod":0,"keywords":keys,"level":lv,"parley":str(par),"type":typ,"skills":{"mettle":CO[cls]}},size,-1,link,len(A)*10)
P=lambda t:f'<p>{t}</p>'
adv('izzek','Izzek Metabatida','izzek','champion',3,20,1,-1,0,'d6',2,2,'creature',['Pequeno','Lacaios','Sortilegista'],'Izzek Metabatida, kobold',own=True,link=True,extra=P('<em>Gerente regional da Barriga S.A.</em>'))
MR='Masmorreiros rivais: Shanda e os capangas'
adv('shanda','Dona Shanda','masmorreiro-rival','bruiser',2,7,1,-1,0,'d8',1,2,'creature',['Povo','Lacaios'],MR,link=True,extra=P('<em>Supervisora de turno.</em> Luta até Izzek ficar com metade da Coragem.'))
adv('capanga','Capanga da Barriga S.A.','masmorreiro-rival','goon',1,1,1,-1,0,'d8',1,2,'creature',['Povo'],MR,extra=P('Não recebe há dois meses. Larga as armas com facilidade. Não usa Demolições nem Subordinado.'))
for k,n in(('gary','Gary'),('may','May')): adv(k,n,'masmorreiro-rival','goon',1,1,1,-1,0,'d8',1,2,'creature',['Povo'],MR,link=True,extra=P('Guarda das gaiolas (sala 10). Teste de Charme, Inspirar ou Trapaça 6+ basta para que largue o posto.'))
adv('tubarao','Tubarão-ligre com craca zumbi','tubarao-ligre','bruiser',2,9,2,0,1,'d10',1,0,'critter',['Grande','Aquático'],'Tubarão-ligre com craca zumbi',2)
adv('craca','Craca zumbi','craca-zumbi','',1,0,1,0,0,'d4',1,'','creeper',['Pequeno','Aquático'],'Tubarão-ligre com craca zumbi')
adv('agourimo','Agourimo','agourimo','goon',1,1,1,-1,0,'d6',1,1,'creature',['Aquático','Grupo'],'Agourimos')
adv('mucilasco','Mucilasco','mucilascos','',1,0,1,0,0,'d6',1,'','creeper',['Rastejante'],'Mucilascos')
adv('bandido','Pirata com crachá','bandido','goon',1,1,0,0,0,'d6',1,2,'creature',['Povo','Grupo'],'Bandidos')
adv('goliota','Goliota','goliota','goon',3,6,2,-1,0,'d8',1,2,'critter',['Grande','Voador'],'Goliotas',2)
adv('enguia','Enguia-relâmpago','enguia-relampago','goon',1,1,1,-1,0,'d8',1,1,'critter',['Aquático','Rápido'],'Enguias-relâmpago')
adv('barbatano','Barbatano','barbatano','goon',1,1,0,0,0,'d6',1,2,'creature',['Povo','Aquático','Grupo'],'Barbatanos')
rows=[[c.strip() for c in l.strip().strip('|').split(' | ')] for l in sec['Elenco'].split('\n') if l.startswith('| **')]
FOLK={'odete':'Goblin','marola':'Humana','ebbra':'Balena','nivaldo':'Boblin','korbinn':'Alígero','hoona':'Alígera','aldo':'Transformado em vaso'}
JOB={'odete':'Gerente de sinistros da FCS','marola':'Dona do Quase Novo','ebbra':'Cozinheira da Vila Bucho','nivaldo':'Ex-contador do Lucro Líquido','korbinn':'Navegador do Custo Zero','hoona':'Engenheira das alavancas','aldo':'Auditor da Krog & Filhos'}
KN=['odete','marola','ebbra','nivaldo','korbinn','hoona','aldo','izzek']; NM={}
EXTRA={'ebbra':'<p><strong>O que ela sabe:</strong> o Grandão dorme cada vez menos, e o canto dele ficou fraco. A dor vem “lá do alto, atrás dos cristais”. Ela não sabe das alavancas.</p>','aldo':'<p><strong>Pista:</strong> a Krog mandou encerrar a filial há um mês. Izzek escondeu a ordem. O testemunho dele dá Vantagem ao negociar no trono. Ocupa 2 Espaços.</p>','hoona':'<p><strong>O que ela sabe:</strong> a isca, as alavancas e o golpe. Ordem segura para desligar: <strong>Boca, Rumo, Fundo</strong>.</p>','korbinn':'<p>Quer sair e ver a filha. Os outros moradores temem que o resgate traga as corporações de volta.</p>'}
for k,r in zip(KN,rows):
    NM[k]=re.match(r'\*\*(.+?)\*\*',r[0]).group(1)
    if k=='izzek': continue
    actor(k,NM[k],'npc',Fnpc,f'{M}/retratos/{k}.webp',f'{M}/tokens/{k}.webp',{"description":f'<blockquote><p>{r[3]}</p></blockquote>'+EXTRA.get(k,''),"detail":r[1],"folk":FOLK[k],"job":JOB[k],"motivation":r[2]},1,0 if k=='odete' else 1,True,KN.index(k)*10)
# ---------------------------------------------------------------- tabelas
TB={}
def table(k,name,formula,res,desc=''):
    tid=gid('t',k)
    TB[k]={"_id":tid,"name":name,"img":"icons/svg/d20-grey.svg","description":desc,"formula":formula,"replacement":True,"displayRoll":True,"folder":FO['RollTable']['_id'],"sort":len(TB)*10,"ownership":{"default":0},"flags":{},"_stats":ST,
     "results":[{"_id":gid('tr',k,i),"type":"text","name":n,"description":d,"img":"icons/svg/d20-black.svg","weight":b-a+1,"range":[a,b],"drawn":False,"flags":{},"_stats":ST} for i,(a,b,n,d) in enumerate(res)]}
def nlist(txt):
    o=[]
    for m in re.finditer(r'^(\d+)\. (.+)$',txt,flags=re.M):
        t=m.group(2); b=re.match(r'\*\*(.+?)\*\*\s*(.*)',t); n,d=(re.sub(r'[*\\]','',b.group(1)).rstrip('.: '),b.group(2)) if b else ('',t); d=d[:1].upper()+d[1:]
        o.append((int(m.group(1)),int(m.group(1)),n,inl(d)))
    return o
def block(txt,start,level='####'):
    i=txt.index(level+' '+start); j=re.search(r'^#{2,'+str(len(level))+r'} ',txt[i+5:],flags=re.M); return txt[i:i+5+j.start()] if j else txt[i:]
def rng(s,top=12):
    s=s.replace('*','').strip()
    if s.endswith('+'): return int(s[:-1]),top
    q=re.split('[–-]',s); return int(q[0]),int(q[-1])
def tmd(txt,cols=1):
    o=[]
    for l in txt.split('\n'):
        c=[x.strip() for x in l.strip().strip('|').split(' | ')]
        if l.startswith('|') and re.match(r'^\d+([–-]\d+|\+)?$',c[0]): a,b=rng(c[0]); o.append((a,b,re.sub(r'\*','',c[1]) if cols==2 else '',inl(c[cols])))
    return o
a1=sec['Ato 1: a ilha que não era ilha']; a2=sec['Ato 2: Barriga S.A.']; rg=sec['Regras à mão']
viagem=[x for x in tmd(block(a1,'A viagem','###').split('**Pescar ou coletar**')[0])][:5]
table('viagem','01 Teste de Viagem (1d12 + Terras)','1d12',viagem)
table('perigosos','02 Encontros Perigosos','1d4',nlist(block(a1,'Encontros Perigosos')))
table('arriscados','03 Encontros Arriscados','1d4',nlist(block(a1,'Encontros Arriscados')))
table('perturb','04 Perturbações no Caminho','1d6',nlist(block(a1,'Perturbações')))
table('descob','05 Descobertas','1d4',nlist(block(a1,'Descobertas')))
table('peixes','06 Peixes da costa','1d6',tmd(block(rg,'Peixes da costa','###'),2))
table('ritmo','07 Quando o ritmo cair','1d6',nlist(block(a2,'Quando o ritmo cair','###')))
table('tesouro','08 Pilha Velha do cofre','1d12',tmd(block(rg,'Pilha Velha','###')))
table('magico','09 Itens Mágicos','1d6',nlist(block(rg,'Itens Mágicos','###')))
table('tracos','10 Traços Magníficos','1d6',nlist(block(rg,'Traços Magníficos','###')))
table('maldicoes','11 Maldições','1d6',nlist(block(rg,'Maldições','###')))
def inlinelist(txt,label):
    s=re.search(r'\*\*'+re.escape(label)+r'\*\*\s*(.+)',txt).group(1); s=s.split(' Na dúvida')[0].rstrip('.')
    return [(int(a),int(a),'',b.strip()[0].upper()+b.strip()[1:]) for a,b in re.findall(r'(\d) (.+?)(?=[;,.] \d |$)',s)]
table('transmog','12 No que a vítima vira','1d6',inlinelist(FICH['Izzek Metabatida, kobold'],'No que a vítima vira (1d6):'))
table('critica','13 Falha Crítica','1d6',inlinelist(rg,'Falha Crítica, 1d6:'))
table('amais','14 Um A Mais','1d6',inlinelist(rg,'A Mais, 1d6:'))
for t in TB.values():
    r=t['results']; mx=int(t['formula'].split('d')[1]); cov=sorted(x for q in r for x in range(q['range'][0],q['range'][1]+1)); assert cov==list(range(1,mx+1)),(t['name'],cov)
# ---------------------------------------------------------------- cenas
SC={}
def scene(k,name,fold,img,nav,grid=100,dark=0.0,battle=False,walls=(),lights=(),tokens=(),tiles=(),notes=(),journal=None):
    w,h=Image.open('assets/'+img).size
    SC[k]={"_id":gid('s',k),"name":name,"active":False,"navigation":False,"navOrder":len(SC)*10,"navName":nav,"thumb":f"{M}/thumbs/{img.replace('/','-')}","width":w,"height":h,"padding":0,"shiftX":0,"shiftY":0,
     "initial":{"x":w//2,"y":h//2,"scale":.45},"initialLevel":LV,"grid":{"type":0,"size":grid,"style":"solidLines","thickness":1,"color":"#000000","alpha":.2,"distance":1.5,"units":"m"},
     "tokenVision":False,"fog":{"mode":0},"environment":{"darknessLevel":dark,"darknessLock":False,"cycle":True,"globalLight":{"enabled":True}},
     "levels":[{"_id":LV,"name":"Cena","elevation":{"bottom":0,"top":20},"background":{"color":"#1b0f22","src":f"{M}/{img}","tint":"#ffffff","alphaThreshold":0},"foreground":{"src":None},"fog":{"src":None},"textures":{"anchorX":.5,"anchorY":.5,"offsetX":0,"offsetY":0,"fit":"fill","scaleX":1,"scaleY":1,"rotation":0},"visibility":{"levels":[]},"sort":0,"flags":{}}],
     "drawings":[],"tokens":list(tokens),"lights":list(lights),"notes":list(notes),"sounds":[],"regions":[],"tiles":list(tiles),"walls":list(walls),"playlist":None,"playlistSound":None,"journal":None,"journalEntryPage":None,"weather":"","folder":fold['_id'],"sort":len(SC)*10,"ownership":{"default":0},"flags":{},"_stats":ST}
def T(sk,i,ak,x,y,g,hidden=True,name=None):
    p=A[ak]['prototypeToken']; s=p['width']
    t={k:v for k,v in p.items() if k not in('appendNumber','prependAdjective')}
    return {**t,"_id":gid('tk',sk,i),"name":name or p['name'],"actorId":A[ak]['_id'],"delta":{},"x":round(x-g*s/2),"y":round(y-g*s/2),"elevation":0,"level":LV,"sort":0,"locked":False,"hidden":hidden,"flags":{}}
def L(sk,i,x,y,dim,bright,color='#ffc266',al=.35,anim='torch'):
    return {"_id":gid('l',sk,i),"x":round(x),"y":round(y),"elevation":0,"rotation":0,"walls":True,"vision":False,"hidden":False,"config":{"alpha":al,"angle":360,"bright":bright,"dim":dim,"color":color,"coloration":1,"attenuation":.6,"luminosity":.35,"animation":{"type":anim,"speed":2,"intensity":2,"reverse":False}},"flags":{}}
def W(sk,i,pts,s=2):
    return [{"_id":gid('w',sk,i,j),"c":[round(a[0]*s),round(a[1]*s),round(b[0]*s),round(b[1]*s)],"light":20,"move":20,"sight":20,"sound":20,"dir":0,"door":0,"ds":0,"flags":{}} for j,(a,b) in enumerate(zip(pts,pts[1:]))]
JID=gid('j','guia'); pid=lambda t: gid('p',t)
scene('capa','0.0 Capa',Famb,'cenas/capa.webp','Letras Miúdas')
scene('porto','1.1 Porto Tramoia',Famb,'cenas/porto.webp','Porto Tramoia',tokens=[T('porto',0,'odete',1700,1330,150,False)],grid=150)
c='conves'
scene(c,'1.2 Convés do Quase Novo',Fmap,'mapas/conves.webp','No mar',grid=130,tokens=[T(c,0,'marola',380,830,130,False)]+[T(c,1+i,'bandido',x,y,130) for i,(x,y) in enumerate([(1050,250),(1220,250),(1390,250),(1220,100)])]+[T(c,5,'goliota',1900,250,130),T(c,6,'goliota',2150,400,130)]+[T(c,7+i,'enguia',x,1420,130) for i,x in enumerate((900,1200,1500))]+[T(c,10+i,'barbatano',x,1550,130) for i,x in enumerate((1900,2050,2200))])
scene('ilha','1.3 A ilha',Famb,'cenas/ilha.webp','A ilha')
scene('placa','1.4 Barriga S.A. (revelação)',Famb,'cenas/placa.webp','Barriga S.A.')
c='leviata'; q=lambda x,y:(x*K,y*K)
scene(c,'2.0 Mapa do Leviatã',Fmap,'mapas/leviata.webp','Onde estamos?',grid=80,
 tiles=[{"_id":gid('tile',n),"name":f"Névoa: sala {n}","texture":{"src":f"{M}/nevoa/sala-{n:02d}.webp","anchorX":0,"anchorY":0,"fit":"fill","scaleX":1,"scaleY":1,"tint":"#ffffff","alphaThreshold":0},"width":w,"height":h,"x":x,"y":y,"elevation":0,"levels":[],"sort":100+n,"rotation":0,"alpha":1,"hidden":False,"locked":True,"restrictions":{"light":False,"weather":False},"occlusion":{"modes":[],"alpha":0},"video":{"loop":True,"autoplay":True,"volume":0},"flags":{ID:{"sala":n}}} for n,(x,y,w,h) in TILES.items()],
 notes=[{"_id":gid('n',n),"author":None,"entryId":JID,"pageId":pid(f'{n}. {t}' if n!=14 else '14. A saída nada elegante'),"x":round(p[0]*K),"y":round(p[1]*K),"elevation":0,"levels":[],"sort":0,"locked":True,"texture":{"src":f"{M}/nevoa/pino-{n:02d}.webp","anchorX":.5,"anchorY":.5,"fit":"contain","scaleX":1,"scaleY":1,"tint":"#ffffff","alphaThreshold":0},"iconSize":76,"text":f"{n}. {t}","fontFamily":"","fontSize":40,"textAnchor":1,"textColor":"#ffffff","global":True,"flags":{}} for n,(t,p,_) in ROOMS.items()],
 tokens=[T(c,0,'nivaldo',*q(420,880),80),T(c,1,'ebbra',*q(790,800),80),T(c,2,'korbinn',*q(850,810),80),T(c,3,'aldo',*q(463,550),80),T(c,4,'gary',*q(1595,1010),80),T(c,5,'may',*q(1665,1010),80),T(c,6,'hoona',*q(1710,920),80),T(c,7,'izzek',*q(1238,830),80),T(c,8,'marola',*q(190,930),80)]
  +[T(c,10+i,'agourimo',*q(x,1000),80) for i,x in enumerate((700,770,840,910))]+[T(c,14+i,'mucilasco',*q(x,1200),80) for i,x in enumerate((1150,1275,1330))])
SC['leviata']['thumb']=f'{M}/thumbs/mapas-leviata-por-fora.webp'
c='corredor'
up=[(0,235),(60,240),(110,205),(200,175),(290,195),(370,215),(420,260),(500,300),(570,265),(640,210),(700,165),(790,115),(880,135),(980,115),(1060,170),(1110,220),(1248,240)]
lo=[(0,600),(70,610),(140,665),(230,690),(330,712),(430,715),(520,680),(600,635),(670,625),(715,670),(750,760),(790,832)]
lo2=[(960,832),(925,740),(890,660),(878,605),(920,580),(1000,590),(1080,605),(1160,590),(1248,560)]
scene(c,'2.1 Corredor alagado',Fmap,'mapas/corredor.webp','Corredor alagado',grid=130,dark=.45,walls=W(c,0,up)+W(c,1,lo)+W(c,2,lo2),lights=[L(c,i,x*2,y*2,6,2) for i,(x,y) in enumerate(((213,280),(786,222),(458,605),(1074,510)))],tokens=[T(c,0,'tubarao',1500,960,130),T(c,1,'craca',1500,860,130)])
scene('vila','2.2 Vila Bucho',Famb,'cenas/vila.webp','Vila Bucho')
scene('trono','3.1 A sala do trono',Famb,'cenas/trono.webp','A sala do trono')
c='tronomapa'
b1=[(0,335),(60,322),(75,240),(100,170),(170,105),(260,68),(400,72),(640,72),(860,62),(990,75),(1090,120),(1150,190),(1175,260),(1195,360),(1195,480),(1160,590),(1120,660),(1040,720),(940,760),(800,768),(600,765),(470,770),(430,790),(428,832)]
b2=[(305,832),(300,780),(230,745),(140,690),(95,610),(75,520),(0,500)]
scene(c,'3.2 Sala do trono (combate)',Fmap,'mapas/trono.webp','A sala do trono',grid=130,dark=.3,walls=W(c,0,b1)+W(c,1,b2),lights=[L(c,i,x*2,y*2,5,2) for i,(x,y) in enumerate(((343,140),(904,140),(216,695),(905,695)))]+[L(c,9,1248,832,8,3,'#ffd98a',.35)],
 tokens=[T(c,0,'izzek',1950,820,130,False),T(c,1,'shanda',1640,620,130,False)]+[T(c,2+i,'capanga',x,y,130,i>3) for i,(x,y) in enumerate(((1560,1000),(1400,560),(1400,1080),(1050,560),(1050,1080)))]+[T(c,8,'aldo',330,830,130)])
# ---------------------------------------------------------------- macros
MA=[{"_id":gid('m',k),"name":n,"type":"script","author":None,"img":ic,"scope":"global","command":f"const api = game.modules.get('{ID}')?.api\nif (api) api.{cmd}\nelse ui.notifications.warn('Ative o módulo Letras Miúdas neste mundo.')","folder":FO['Macro']['_id'],"sort":i*10,"ownership":{"default":0},"flags":{},"_stats":ST} for i,(k,n,ic,cmd) in enumerate((('salas','Leviatã: revelar salas','icons/svg/door-open-outline.svg','salas()'),('folego','Leviatã: Fôlego','icons/svg/heal.svg','folego()')))]
# ---------------------------------------------------------------- personagens prontos
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import personagens as PP
for a_ in PP.montar(gid,ST,M,token,Fpj['_id'],None): A['pj-'+next(p['k'] for p in PP.PJ if p['nome']==a_['name'])]=a_
# ---------------------------------------------------------------- trilha
# (arquivo, título, quando tocar, cenas que já começam com ela)
TRI=[('01-letras-miudas','Letras Miúdas','Tema da aventura: enquanto a mesa se ajeita e em Porto Tramoia',('capa','porto')),('02-quase-novo','Quase Novo','A travessia, com o vento a favor',('conves',)),('03-briga-a-bordo','Briga a Bordo','Combate no convés e o tubarão no corredor',()),
('04-calmo-demais','Calmo Demais','A ilha, o mar parado e o corredor alagado',('ilha','corredor')),('05-hora-marcada','Hora Marcada','Depois da revelação: a exploração da barriga',('placa','leviata')),('06-vila-bucho','Vila Bucho','A vila, a oficina e a cozinha',('vila',)),('07-canto-do-grandao','Canto do Grandão','Momentos com o Leviatã: Ebbra cantando, a despedida e o epílogo',()),
('08-reuniao-de-diretoria','Reunião de Diretoria','A conversa com Izzek na sala do trono',('trono',)),('09-hora-extra','Hora Extra','O combate na sala do trono',('tronomapa',)),('10-saida-de-emergencia','Saída de Emergência','A fuga pela cauda',())]
PLID=gid('pl','trilha')
PL={"_id":PLID,"name":"Letras Miúdas — Trilha","description":"Cada faixa toca em loop contínuo. Tocar uma faixa para a anterior.","sounds":[{"_id":gid('ps',f),"name":n,"description":q_,"path":f"{M}/trilha/{f}.ogg","channel":"music","playing":False,"pausedTime":None,"repeat":True,"volume":.5,"fade":1500,"sort":i*1000,"flags":{},"_stats":ST} for i,(f,n,q_,_) in enumerate(TRI)],
 "channel":"music","mode":0,"playing":False,"fade":1500,"folder":FO['Playlist']['_id'],"sorting":"m","seed":None,"sort":0,"ownership":{"default":0},"flags":{},"_stats":ST}
for f,_,_,cs in TRI:
    for c_ in cs: SC[c_]['playlist']=PLID; SC[c_]['playlistSound']=gid('ps',f)
MUS={n:f'@UUID[Playlist.{PLID}.PlaylistSound.{gid("ps",f)}]{{{n}}}' for f,n,_,_ in TRI}
# ---------------------------------------------------------------- diário
tl=lambda k,t='Rolar na tabela':f'<p class="bsa-link">@UUID[RollTable.{TB[k]["_id"]}]{{{t}}}</p>'
sl=lambda k:f'<p class="bsa-link">@UUID[Scene.{SC[k]["_id"]}]{{Abrir a cena: {SC[k]["name"]}}}</p>'
al=lambda *ks:'<p class="bsa-link">'+' '.join(f'@UUID[Actor.{A[k]["_id"]}]{{{A[k]["name"]}}}' for k in ks)+'</p>'
ml=lambda i:f'<p class="bsa-link">@UUID[Macro.{MA[i]["_id"]}]{{{MA[i]["name"]}}}</p>'
fig=lambda f:f'<figure class="bsa-fig"><img src="{M}/{f}.webp"></figure>'
TOP={'Visão geral':fig('cenas/capa').replace('bsa-fig','bsa-fig bsa-capa')+sl('capa'),'Porto Tramoia':fig('cenas/porto')+sl('porto')+al('odete'),'A viagem no Quase Novo':sl('conves')+al('marola'),'A ilha':fig('cenas/ilha')+sl('ilha'),'Ato 2: Barriga S.A.':fig('mapas/leviata-mestre')+sl('leviata')+ml(0)+ml(1),
 'O Fôlego do Leviatã (novo)':ml(1),'1. A boca':fig('cenas/placa')+sl('placa')+al('nivaldo','marola'),'Encontro no corredor alagado: o tubarão':sl('corredor')+al('tubarao','craca'),'4. O lago gástrico':al('agourimo')+tl('magico','Rolar o item Mágico'),'5. Vila Bucho':fig('cenas/vila')+sl('vila')+al('ebbra','nivaldo','korbinn'),
 '6. As costelas':al('aldo'),'10. As gaiolas':al('gary','may','hoona'),'11. A geleia':al('mucilasco'),'12. O cofre':tl('tesouro','Rolar a Pilha Velha'),'Quando o ritmo cair':tl('ritmo'),'13. A sala do trono':fig('cenas/trono')+sl('trono')+sl('tronomapa')+al('izzek','shanda','capanga')+tl('maldicoes','Rolar uma Maldição')+tl('transmog','No que a vítima vira'),
 'Ataque':tl('critica','Rolar Falha Crítica')+tl('amais','Rolar Um A Mais'),'Pilha Velha do cofre':tl('tesouro'),'Itens Mágicos (1d6)':tl('magico'),'Traços Magníficos (1d6)':tl('tracos'),'Peixes da costa (1d6)':tl('peixes'),'Maldições (1d6)':tl('maldicoes'),
 'Izzek Metabatida, kobold':al('izzek')+tl('transmog','No que a vítima vira'),MR:al('shanda','capanga','gary','may'),'Tubarão-ligre com craca zumbi':al('tubarao','craca'),'Agourimos':al('agourimo'),'Mucilascos':al('mucilasco'),'Bandidos':al('bandido'),'Goliotas':al('goliota'),'Enguias-relâmpago':al('enguia'),'Barbatanos':al('barbatano')}
H4={'Encontros Perigosos (1d4)':tl('perigosos')+al('bandido','goliota','enguia'),'Encontros Arriscados (1d4)':tl('arriscados')+al('barbatano'),'Perturbações no Caminho (1d6)':tl('perturb'),'Descobertas (1d4)':tl('descob')+tl('peixes','Rolar um peixe')}
SPLIT={'Ato 1: a ilha que não era ilha','Ato 2: Barriga S.A.','Ato 3: a sala do trono e a fuga','Regras à mão','Fichas completas'}
used=set(); pages=[]
def page(t,body,lv):
    h=conv(body)
    for k,v in H4.items(): h=h.replace(f'<h4>{k}</h4>',f'<h4>{k}</h4>{v}')
    if t in TOP: h=TOP[t]+h; used.add(t)
    if t=='A viagem no Quase Novo': h=h.replace('<th>O que acontece</th>',f'<th>O que acontece @UUID[RollTable.{TB["viagem"]["_id"]}]{{Rolar}}</th>',1)
    pages.append({"_id":pid(t),"name":t.replace(' (novo)',''),"type":"text","sort":(len(pages)+1)*100000,"title":{"show":True,"level":lv},"text":{"format":1,"content":f'<div class="letras-miudas">{h}</div>',"markdown":""},"image":{},"video":{"controls":True,"volume":.5},"src":None,"system":{},"ownership":{"default":-1},"category":None,"flags":{},"_stats":ST})
for t,b in SEC:
    if t in SPLIT:
        i,s=h3s(b); page(t,i if i.strip() else 'Escolha uma página abaixo.',1)
        for x,y in s: page(x,y,2)
    elif t=='Elenco':
        page(t,b,1); q_=''.join(f'<div class="bsa-card"><img src="{M}/retratos/{k}.webp"><div><h3>{NM[k]}</h3><p><strong>Traços:</strong> {inl(r[1])}.</p><p><strong>Quer:</strong> {inl(r[2])}.</p><p><em>{r[3]}</em></p><p>@UUID[Actor.{A[k]["_id"]}]{{Abrir a ficha}}</p></div></div>' for k,r in zip(KN,rows))
        rest=conv('**Como interpretar Izzek.**'+b.split('**Como interpretar Izzek.**')[1]); pages[-1]['text']['content']=f'<div class="letras-miudas"><div class="bsa-cards">{q_}</div>{rest}</div>'
    else: page(t,b,1)
# páginas extras: personagens prontos e trilha
GAN={'novelo':'Quer o final da história. Deixe que a mesa o ajude a narrar o epílogo: é o primeiro final que ele consegue contar.','tibia':'O crachá azul é da FCS. Se quiser usar, Odete ou Nivaldo reconhecem o modelo antigo: ela trabalhava lá. O cargo e o motivo ficam com você e com quem joga.','filomeno':'O Censo dos Últimos é o espelho do Leviatã, que passou a vida achando que era o único. Dê a ele a cena de dizer que não é.','salvia':'A sala do trono pode acabar em acordo. A bandeira branca foi feita para isso.','tonho':'Lica pode ser uma das 43 pessoas da Vila Bucho, na cozinha, ao lado de Ebbra. O pedido de desculpas cabe num almoço.','alfinete':'Passa por fechaduras, grades e cabos. As gaiolas (10) e o cofre (12) são o palco dela. A dívida com Odete some se a prova do sumiço aparecer.','esporadica':'O sonho das três noites é do Leviatã, que não dorme há três meses. Ela pode devolvê-lo.','guiche':'Metal + Story faz cabos e alavancas contarem quem os instalou. É um caminho novo para a verdade sobre Izzek.','cubiculo':'Os mucilascos da geleia (11) podem tratá-lo como parente. Ele jura que nunca os viu. O espelho encomendado pode estar na Vila Bucho: o que ele vê ali, e o que os amigos dizem que veem, é a cena dele. <strong>Adaptação:</strong> pela regra, Unicorn é Classe e Povo ao mesmo tempo. Aqui a Classe é Unicorn e o Povo é Gosma Gelatinosa, com os Benefícios de gosma no lugar dos de unicórnio. Ele entende a Língua do Povo, mas não fala.','casimiro':'A remessa de pérolas pode estar no cofre (12) ou enfeitando a Vila Bucho. Ficar com elas ou deixá-las é a pergunta da sessão.'}
def extra(t,h,lv=1):
    pages.append({"_id":pid(t),"name":t,"type":"text","sort":(len(pages)+1)*100000,"title":{"show":True,"level":lv},"text":{"format":1,"content":f'<div class="letras-miudas">{h}</div>',"markdown":""},"image":{},"video":{"controls":True,"volume":.5},"src":None,"system":{},"ownership":{"default":-1},"category":None,"flags":{},"_stats":ST})
extra('Personagens prontos','<p>Dez fichas de nível 1, uma por Classe, sem repetir Povo, Terra Natal nem história. Todas têm um motivo para aceitar o contrato e três vínculos com as outras. Vale o vínculo de quem estiver na mesa; os outros se ignoram.</p><p><strong>Antes de jogar:</strong> depois da escolha, dê a cada jogador a permissão de Dono na ficha. Esta página é só sua: ela diz onde cada história encosta na aventura.</p><div class="bsa-cards">'+''.join(f'<div class="bsa-card"><img src="{M}/retratos/pj-{p["k"]}.webp"><div><h3>{p["nome"]}</h3><p><strong>{A["pj-"+p["k"]]["system"]["class"]}, {A["pj-"+p["k"]]["system"]["folk"]}.</strong> {p["resumo"]}.</p><p><strong>Na aventura:</strong> {GAN[p["k"]]}</p><p>@UUID[Actor.{A["pj-"+p["k"]]["_id"]}]{{Abrir a ficha}}</p></div></div>' for p in PP.PJ)+'</div>')
extra('Trilha sonora','<p>As faixas tocam em loop. As cenas marcadas já começam com a música certa ao serem ativadas. Clique no nome de uma faixa para tocar ou parar.</p><table><thead><tr><th>Faixa</th><th>Quando tocar</th><th>Começa sozinha em</th></tr></thead><tbody>'+''.join(f'<tr><td>{MUS[n]}</td><td>{q_}</td><td>{", ".join(SC[c_]["name"] for c_ in cs) or "Só quando você tocar"}</td></tr>' for f,n,q_,cs in TRI)+'</tbody></table>')
assert not set(TOP)-used,set(TOP)-used
ids={p['_id'] for p in pages}; assert len(ids)==len(pages)
for n in SC['leviata']['notes']: assert n['pageId'] in ids,n['text']
J={"_id":JID,"name":"Letras Miúdas — Guia do Mestre","folder":FO['JournalEntry']['_id'],"sort":0,"categories":[],"pages":pages,"ownership":{"default":0},"flags":{},"_stats":ST}
aid=gid('adv','barriga')
ADV={"_id":aid,"_key":f"!adventures!{aid}","name":"Letras Miúdas","img":f"{M}/cenas/capa.webp","caption":"Uma one-shot de Land of Eem para nível 1",
 "description":f"<p>Três navios segurados sumiram perto de Porto Tramoia. O seguro quer respostas. O mar está calmo demais.</p><p>Importa o Guia do Mestre completo, {len(SC)} cenas, {len(A)} fichas, {len(TB)} tabelas, 2 macros e a trilha com {len(TRI)} faixas. Inclui 10 personagens prontos. Os adversários começam ocultos nos mapas.</p>",
 "actors":list(A.values()),"combats":[],"items":[],"journal":[J],"scenes":list(SC.values()),"tables":list(TB.values()),"macros":MA,"cards":[],"playlists":[PL],"folders":FOLD,"folder":None,"sort":0,"flags":{},"_stats":ST}
os.makedirs('src/pack',exist_ok=True); json.dump(ADV,open('src/pack/letras-miudas.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
s=json.dumps(ADV,ensure_ascii=False)
for p in set(re.findall(r'modules/letras-miudas-eem/([^"\']+?\.webp)',s)): assert os.path.exists(p),p
for p in set(re.findall(r'modules/eem-bestiario-ptbr/([^"\']+?\.webp)',s)): assert os.path.exists('/home/claude/pedronaraujo/eem-bestiario-ptbr/'+p),p
print(len(A),'fichas',len(SC),'cenas',len(pages),'páginas',len(TB),'tabelas')
for t in TB.values(): print(t['name'],[(r['range'],r['name'],r['description'][:40]) for r in t['results']][:2])
