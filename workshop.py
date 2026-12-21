import production
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
from classic import italic,menu_bar
from economy import money

from production import PARTS,source_spec,provenance as design_label
TABS=('Fabbrica','Produzione','Progettazione','Galleria del vento','Vetture')

@lru_cache(maxsize=2)
def scene(name):
    with Image.open(Path(__file__).parent/'ambienti'/(name+'-HD.png')) as im:
        return im.convert('RGB')

def draw(skin,a,W,H):
    out=skin.background(W,H,True)
    u=min(W/1440,H/810)
    def xy(x,y):return round(W/2+(x-720)*u),round(H/2+(y-405)*u)
    def box(x,y,w,h):return (*xy(x,y),*xy(x+w,y+h))
    d=ImageDraw.Draw(out)
    gold='#ffcb66'
    def text(x,y,label,n=23,c='white',anchor='lm',width=700):
        fs=max(7,round(n*u))
        while fs>7 and italic(fs).getlength(label)>width*u:fs-=1
        d.text(xy(x,y),label,font=italic(fs),anchor=anchor,fill=c,stroke_width=max(1,round(u)),stroke_fill='#130e19')
    def panel(x,y,w,h):skin.panel(out,box(x,y,w,h))
    def btn(x,y,w,h,label,cmd,n=0,on=False):
        l,t,r,b=box(x,y,w,h)
        im=menu_bar(r-l,b-t,on,False)
        out.paste(im,(l,t),im)
        text(x+w/2,y+h/2,label,21,gold if on else 'white','mm',w-24)
        a.buttons.append((l,t,r,b,(cmd,n)))
    def picture(im,x,y,w,h,fit=False):
        l,t,r,b=box(x,y,w,h)
        img=ImageOps.fit(im,(r-l,b-t),Image.Resampling.LANCZOS) if fit else skin.illustration(im,(r-l,b-t))
        out.paste(img,((l+r-img.width)//2,(t+b-img.height)//2),img if img.mode=='RGBA' else None)
    k=a.department
    panel(43,30,1354,68)
    text(68,64,'REGOLAMENTO E RIVALI' if k==5 else 'ASSETTO E PROVE' if k==6 else 'STRUTTURE E CANTIERI' if k==7 else TABS[k].upper(),36,gold)
    text(1056,64,a.teams[a.team].upper(),26,'white','rm',454)
    btn(1080,39,288,50,'Torna in ufficio','office')
    panel(43,106,1354,586)
    staff=a.finance.staff[a.team]
    def people(i,x,y):
        count,cost,who,pay=staff[i]
        text(x,y,'INGEGNERE',16,gold)
        btn(x,y+17,343,49,who or 'Posto vacante','engineers',i)
        text(x,y+92,'MECCANICI',16,gold)
        text(x,y+128,str(count),26)
        text(x,y+184,'PERSONALE AL MESE',16,gold)
        text(x,y+220,money(cost//12+pay//12),26)
    if k==7:
        import cantieri
        cantieri.draw(a,text,btn,gold,panel)
    elif k==6:
        import prove
        prove.draw(a,text,btn,gold,panel)
    elif k==5:
        import tecnica
        tecnica.draw(a,text,btn,gold)
    elif k in (0,3):
        picture(scene('fabbrica' if k==0 else 'galleria'),48,111,1344,576,True)
        px=1000 if k==0 else 96
        panel(px-23,136,390,522)
        text(px,177,'PRODUZIONE' if not k else 'AERODINAMICA',26,gold)
        people(1 if not k else 2,px,237)
        if not k:
            btn(87,510,462,53,'Strutture e cantieri','department',7)
            btn(87,579,462,53,'Regolamento e rivali','department',5)
            text(px,533,'Pezzi pianificati',20)
            text(1338,533,str(sum(a.production)),25,gold,'rm')
            btn(px,578,343,53,'Piano di produzione','department',1)
        else:
            import prove
            prove.wind_draw(a,text,btn,gold,panel)
            btn(px,506,343,53,'Assetto e prove','department',6)
            btn(px,578,343,53,'Apri progettazione','department',2)
    elif k==2:
        text(72,149,'COMPONENTI',24,gold)
        for i,label in enumerate(PARTS):
            btn(67,178+53*i,368,46,label,'part',i,i==a.part)
        panel(457,128,510,534)
        text(712,171,PARTS[a.part].upper(),26,gold,'mm')
        picture(skin.car,485,194,454,101)
        text(712,311,design_label(a.designs[a.part])+'  •  Livello '+str(a.designs[a.part][2]),20,gold,'mm')
        due=production.pending(a,a.part)
        days,price=production.design_quote(a,a.part)
        source=source_spec(a,a.part)
        ready=source and a.designs[a.part][1]>source[3][1]
        editable=source and not due and not ready and days
        base=production.origin_axes(a,a.part) if editable else production.offsets(a.design_axes[a.part])
        for axis,label in enumerate(('Parametro A','Parametro B')):
            y=351+42*axis
            v=base[axis]+(a.draft[a.part][axis] if editable else 0)
            text(481,y,label,18)
            d.rectangle(box(609,y-6,260,12),fill='#17151c',outline='#aaa')
            if base[axis]:d.rectangle(box(609,y-5,4*base[axis],10),fill='#798a96')
            if v>base[axis]:d.rectangle(box(609+4*base[axis],y-5,4*(v-base[axis]),10),fill='#ac57cb')
            d.rectangle(box(609+4*v,y-12,4,24),fill=gold)
            text(943,y,f'+{v}',19,gold,'rm')
            if editable:
                for pos in range(65):
                    a.buttons.append((*box(609+4*pos,y-18,4,36),('design_axis',65*axis+max(0,pos-base[axis]))))
        if due:
            text(712,483,f'In progettazione fino al {due:%d.%m.%Y}',21,gold,'mm')
        else:
            btn(484,488,196,54,'Base','base_design')
            if not source:text(813,514,'Serve un pezzo prodotto',16,'white','mm')
            elif not days:text(813,514,'Assegna un progettista',16,'white','mm')
            elif ready:text(813,514,'Revisione pronta',16,gold,'mm')
            else:
                text(712,450,f'{days} giorni   •   Costo {money(price)}',22,gold,'mm')
                if price>a.cash.balance:text(813,514,'Fondi insufficienti',18,gold,'mm')
                else:btn(688,488,252,54,'Avvia revisione','revision')
        btn(509,570,406,56,'Pianifica produzione','department',1)
        text(1000,167,'REPARTO',25,gold)
        import prove
        i=a.part
        btn(1000,193,344,44,staff[0][2] or 'Assegna progettista','engineers',0)
        text(1000,263,f'Meccanici {staff[0][0]}   •   Personale al mese {money((staff[0][1]+staff[0][3])//12)}',17,width=344)
        key,points,used,upgrade=prove.development(a,i)
        text(1000,308,'EVOLUZIONE DA COLLAUDO',19,gold)
        text(1000,341,f'{points}/160  •  Disponibili {points-used}' if key else 'Nessun progetto conforme',19)
        if key and not due and not ready:
            modes=('Peso','A','B','Peso + A + B','Peso + A','A + B','Peso + B')
            btn(1000,365,344,44,'Priorità • '+modes[a.priority[i]-1],'priority')
            text(1000,439,f'Quota {round(a.quota[i]*100/109) or 100}%',17,width=111)
            d.rectangle(box(1122,433,220,12),fill='#17151c',outline='#aaa')
            d.rectangle(box(1122+2*a.quota[i],427,3,24),fill=gold)
            for pos in range(110):
                a.buttons.append((*box(1122+2*pos,421,2,36),('quota',pos)))
            if upgrade:
                axes,new_used,spent,old,new=upgrade
                duration,fee=production.design_quote(a,i,spent)
                text(1000,487,f'Peso progetto   {old} → {new} g',20,gold,width=344)
                text(1000,523,f'{spent} pt   •   {duration} giorni   •   {money(fee)}',19,width=344)
                if fee<=a.cash.balance:btn(1000,559,344,53,'Avvia evoluzione','develop')
                else:text(1000,589,'Fondi insufficienti',19,gold)
            else:
                reason='Servono 30 punti disponibili'
                if not days:reason='Assegna un progettista'
                elif a.dimensions[i]!=a.lots[production.latest(a,i).lotto]:reason='Verifica le misure del progetto'
                elif points-used>=30 or points==160:reason='Cambia priorità o quota'
                text(1000,503,reason,18,gold,width=345)
        elif key:text(1000,409,'Disegno in corso' if due else 'Nuova revisione da produrre',18,gold)
    else:
        for i,name in enumerate(('Vettura 1','Vettura 2','Muletto')):
            btn(76,150+i*80,316,61,name,'vehicle',i,a.vehicle==i)
        text(430,144,'COMPONENTE',18,gold)
        import prove
        scores=prove.parts(a,a.vehicle)
        text(637,144,'MONTATO / PESO',17,gold)
        text(803,144,'MAGAZZINO   /   CLIC PER SCORRERE',17,gold)
        for i,name in enumerate(PARTS):
            y=170+i*51
            text(430,y+21,name,20,width=200)
            uid=a.fitted[a.vehicle][i]
            mounted=f'#{uid:03d}  {prove.native.part_mass(i,scores[i])} g' if uid else 'Serie'
            text(637,y+21,mounted,18,gold if uid else 'white',width=145)
            unit=production.selected(a,i)
            if unit:
                spec=a.specs[unit.lotto]
                label=f'#{unit.id:03d}  '+(f'M{spec[0]}  Q{unit.qualita}  '+design_label(spec[3]) if spec else 'Origine ignota')
                btn(790,y,296,42,label,'cycle_unit',i)
                btn(1094,y,128,42,'Sostituisci' if uid else 'Monta','mount',unit.id,True)
            else:text(805,y+21,'Nessuna scorta',18)
            if uid:btn(1230,y,132,42,'Smonta','unmount',i)
        text(430,656,'Smontando un pezzo lo rimetti in magazzino e ripristini quello di serie.',18,gold)
        j=a.vehicle
        if j<2:
            idx=a.pair[j]
            skin.portrait(out,idx,box(84,440,108,108))
            text(84,593,a.drivers[idx],24,width=340)
        else:text(85,490,'Vettura di riserva',24,gold)
        btn(76,620,316,49,a.finance.staff[a.team][3][2] or 'Posto vacante','engineers',3)
    for i,name in enumerate(TABS):
        btn(47+i*227,712,220,57,name,'department',i,k==i)
    btn(1182,712,211,57,'Partenza','departure')
    if k==4:btn(72,386,316,42,'Note vettura','factory_note')
    return out
