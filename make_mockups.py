
# -*- coding: utf-8 -*-
"""make_mockups.py — фирменные макеты экранов curseach (ЭЛТ-монитор, JetBrains Mono).
Шрифты JBM-*.ttf (mockup_fonts/) собраны из переменного JetBrains Mono проекта curseach.
Запуск: python make_mockups.py  -> mockup_{login,scanner,history,vulns,report}.png рядом."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import os
S = 1
BG=(5,5,5); FG=(0,255,65); DIM=(127,191,128); LINE=(31,95,31); PANEL=(10,31,10)
CRIT=(255,0,68); HIGH=(213,0,249); MED=(255,179,0); LOW=(0,255,65)
CYAN=(0,191,255); ERROR=(255,0,68); BLACK=(0,0,0); WHITE=(255,255,255)
_HERE=os.path.dirname(os.path.abspath(__file__))
FONTDIR=os.path.join(_HERE,"mockup_fonts"); OUT=_HERE
_fc={}
def F(weight,size):
    key=(weight,round(size*S))
    if key not in _fc:
        p=os.path.join(FONTDIR,f"JBM-{weight}.ttf")
        if not os.path.exists(p): p=os.path.join(FONTDIR,"JBM-Bold.ttf")
        _fc[key]=ImageFont.truetype(p,round(size*S))
    return _fc[key]
def tw(s,font,tracking=0):
    if not s: return 0
    return sum(font.getlength(c) for c in s)+tracking*S*(len(s)-1)
class Screen:
    def __init__(self,w=1600,h=1000,bg=BG):
        self.w,self.h=w,h
        self.base=Image.new("RGB",(w*S,h*S),bg); self.dr=ImageDraw.Draw(self.base)
        self.glow=Image.new("RGB",(w*S,h*S),(0,0,0)); self.gdr=ImageDraw.Draw(self.glow)
        self.warn=[]
    def rect(self,x,y,w,h,fill=None,outline=None,lw=2):
        self.dr.rectangle([x*S,y*S,(x+w)*S,(y+h)*S],fill=fill,outline=outline,width=max(1,round(lw*S)))
    def line(self,x1,y1,x2,y2,color,lw=2):
        self.dr.line([x1*S,y1*S,x2*S,y2*S],fill=color,width=max(1,round(lw*S)))
    def text(self,x,y,s,weight="SemiBold",size=17,color=FG,tracking=0,anchor="la",glow=0,maxw=None):
        f=F(weight,size); wpx=tw(s,f,tracking)
        if maxw is not None and wpx>maxw*S: self.warn.append(f"overflow {s[:28]!r} {wpx/S:.0f}>{maxw}")
        asc,desc=f.getmetrics(); hpx=asc+desc
        if anchor[0]=="m": x-=wpx/S/2
        elif anchor[0]=="r": x-=wpx/S
        if len(anchor)>1 and anchor[1]=="m": y-=hpx/S/2
        px,py=x*S,y*S
        if tracking:
            cx=px
            for ch in s:
                self.dr.text((cx,py),ch,font=f,fill=color)
                if glow: self.gdr.text((cx,py),ch,font=f,fill=color)
                cx+=f.getlength(ch)+tracking*S
        else:
            self.dr.text((px,py),s,font=f,fill=color)
            if glow: self.gdr.text((px,py),s,font=f,fill=color)
        return wpx/S
    def panel(self,x,y,w,h,label=None,outline=LINE,fill=None,labelcolor=FG):
        self.rect(x,y,w,h,fill=fill or (6,18,6),outline=outline,lw=2)
        if label: self.text(x+18,y+14,label,"Bold",16,labelcolor,tracking=3,glow=6)
    def button(self,x,y,w,h,label,color=FG,filled=False,size=15,tracking=3,glow=6):
        if filled:
            self.rect(x,y,w,h,fill=color,outline=color,lw=2)
            self.text(x+w/2,y+h/2,label,"Bold",size,BG,tracking,anchor="mm")
        else:
            self.rect(x,y,w,h,fill=(4,10,4),outline=color,lw=2)
            self.text(x+w/2,y+h/2,label,"Bold",size,color,tracking,anchor="mm",glow=glow)
    def finalize(self,scanlines=True,vignette=True):
        if self.glow.getbbox():
            g=self.glow.filter(ImageFilter.GaussianBlur(3.0*S))
            self.base=ImageChops.screen(self.base,g)
        if scanlines:
            ov=Image.new("RGBA",(self.w*S,self.h*S),(0,0,0,0)); od=ImageDraw.Draw(ov)
            for yy in range(0,self.h*S,3*S):
                od.line([(0,yy),(self.w*S,yy)],fill=(0,0,0,22),width=max(1,S))
            self.base=Image.alpha_composite(self.base.convert("RGBA"),ov).convert("RGB")
        if vignette:
            mask=Image.new("L",(self.w*S,self.h*S),0); md=ImageDraw.Draw(mask)
            md.ellipse([-self.w*S*0.25,-self.h*S*0.35,self.w*S*1.25,self.h*S*1.35],fill=255)
            mask=mask.filter(ImageFilter.GaussianBlur(60*S))
            dark=Image.new("RGB",(self.w*S,self.h*S),(0,0,0))
            self.base=Image.composite(self.base,dark,mask)
        return self.base.resize((self.w,self.h),Image.LANCZOS)
    def save(self,path,**kw):
        im=self.finalize(**kw); im.save(path)
        if self.warn: print("WARN",os.path.basename(path),self.warn[:10])
        print("saved",os.path.basename(path),im.size)
def header(sc,user="admin",active_btn=None):
    sc.text(40,30,"DEVSECOPS // СКАНЕР REST API","Bold",26,FG,tracking=4,glow=10)
    items=[("ПОЛЬЗОВАТЕЛЬ: "+user,FG,"badge"),("О ПРОЕКТЕ",CYAN,"btn"),("СПРАВОЧНИК УЯЗВИМОСТЕЙ",CYAN,"btn"),("ВЫЙТИ",ERROR,"btn")]
    widths=[]
    for label,col,kind in items:
        f=F("Bold",15); wpx=tw(label,f,2 if kind=="badge" else 3)/S
        widths.append(wpx+(32 if kind=="badge" else 40))
    total=sum(widths)+12*(len(items)-1); x=1560-total
    for (label,col,kind),bw in zip(items,widths):
        if kind=="badge":
            sc.rect(x,32,bw,40,fill=PANEL,outline=FG,lw=2); sc.text(x+bw/2,52,label,"Bold",15,FG,2,anchor="mm",glow=5)
        else:
            sc.button(x,32,bw,40,label,col,filled=(active_btn==label),size=15,tracking=3)
        x+=bw+12
    sc.line(40,92,1560,92,FG,3)
def tabs(sc,active="СКАНЕР"):
    y=112
    for i,name in enumerate(["СКАНЕР","ИСТОРИЯ"]):
        label=f"[ {name} ]"; f=F("Bold",17); wpx=tw(label,f,3)/S+52; x=40+i*(wpx+10)
        if name==active:
            sc.rect(x,y,wpx,46,fill=FG,outline=FG,lw=2); sc.text(x+wpx/2,y+23,label,"Bold",17,BG,3,anchor="mm")
        else:
            sc.rect(x,y,wpx,46,fill=(4,10,4),outline=LINE,lw=2); sc.text(x+wpx/2,y+23,label,"Bold",17,DIM,3,anchor="mm")
    sc.line(40,y+48,1560,y+48,LINE,2)
def button_row(sc,x,y,total_w,h,items,gap=12,pad=36,size=15,tracking=3):
    f=F("Bold",size); widths=[tw(l,f,tracking)/S+pad for l,_,_ in items]
    tot=sum(widths)+gap*(len(items)-1)
    if tot>total_w:
        k=(total_w-gap*(len(items)-1))/sum(widths); widths=[w*k for w in widths]
    cx=x
    for (label,col,filled),bw in zip(items,widths):
        sc.button(cx,y,bw,h,label,col,filled=filled,size=size,tracking=tracking); cx+=bw+gap
def checkbox(sc,x,y,size=20,checked=False):
    sc.rect(x,y,size,size,fill=FG if checked else BLACK,outline=FG,lw=2)
    if checked:
        sc.line(x+4,y+size/2,x+size*0.42,y+size-5,BG,3); sc.line(x+size*0.42,y+size-5,x+size-4,y+4,BG,3)

def login():
    sc=Screen(1600,1000); sc.rect(20,20,1560,960,outline=(10,40,10),lw=2)
    cx=800; pw=560; px=cx-pw/2; py=210; ph=560
    sc.rect(px,py,pw,ph,fill=(6,18,6),outline=FG,lw=2); sc.rect(px,py,pw,6,fill=FG)
    sc.text(cx,py+70,"DEVSECOPS // ВХОД","Bold",30,FG,tracking=5,anchor="ma",glow=12)
    sc.text(cx,py+120,"СКАНЕР REST API","Bold",20,DIM,tracking=6,anchor="ma",glow=4)
    sc.line(px+50,py+165,px+pw-50,py+165,LINE,2)
    fx=px+60; fw=pw-120
    sc.text(fx,py+205,"ЛОГИН","Bold",13,DIM,tracking=3)
    sc.rect(fx,py+230,fw,52,fill=BLACK,outline=FG,lw=2); sc.text(fx+16,py+256,"admin","Medium",18,FG,anchor="lm",glow=5)
    sc.text(fx,py+315,"ПАРОЛЬ","Bold",13,DIM,tracking=3)
    sc.rect(fx,py+340,fw,52,fill=BLACK,outline=LINE,lw=2); sc.text(fx+16,py+366,"••••••••","Medium",18,FG,anchor="lm",glow=5)
    sc.button(fx,py+425,fw,56,"ВОЙТИ",FG,filled=True,size=18,tracking=6)
    sc.text(cx,py+515,"GUEST / GUEST — только просмотр","Medium",14,DIM,tracking=1,anchor="ma")
    sc.text(cx,940,"ЭЛТ-ТЕРМИНАЛ · АВТОРИЗАЦИЯ · РОЛИ: ADMIN / GUEST","Medium",12,(40,90,40),tracking=3,anchor="ma")
    sc.save(os.path.join(OUT,"mockup_login.png"))
def scanner():
    sc=Screen(1600,1000); header(sc); tabs(sc,"СКАНЕР")
    sc.panel(40,176,1520,96,"> ЦЕЛЕВОЙ URL")
    sc.rect(58,224,1180,40,fill=BLACK,outline=FG,lw=2); sc.text(72,244,"http://127.0.0.1:8000","Medium",16,FG,anchor="lm",glow=4)
    sc.button(1250,224,140,40,"ЗАПУСТИТЬ",FG,filled=True,size=14,tracking=2)
    sc.button(1402,224,140,40,"ОСТАНОВИТЬ",ERROR,size=14,tracking=2)
    sc.panel(40,288,1520,96,"> РЕЖИМ СКАНИРОВАНИЯ"); mw=(1484-24)/3
    for i,(m,act) in enumerate([("БЫСТРЫЙ",False),("ПОЛНЫЙ",True),("СВОЙ",False)]):
        x=58+i*(mw+12)
        if act: sc.rect(x,336,mw,40,fill=PANEL,outline=FG,lw=2); sc.text(x+mw/2,356,m,"Bold",16,FG,3,anchor="mm",glow=7)
        else: sc.rect(x,336,mw,40,fill=(4,10,4),outline=LINE,lw=2); sc.text(x+mw/2,356,m,"Bold",16,DIM,3,anchor="mm")
    sc.panel(40,400,1520,176,"> АВТОРИЗАЦИЯ"); bw=(1484-12)/2
    for i,(title,col,login_v) in enumerate([("АККАУНТ 1 — ОСНОВНОЙ («АЛИСА»)",FG,"alice"),("АККАУНТ 2 — ЧУЖОЙ АККАУНТ («БОБ»)",MED,"bob")]):
        x=58+i*(bw+12); sc.rect(x,448,bw,116,fill=(4,12,4),outline=col,lw=2)
        sc.text(x+16,462,title,"Bold",13,col,2,glow=4); fw=(bw-32-16)/2
        for j,(lab,val) in enumerate([("ЛОГИН",login_v),("ПАРОЛЬ","••••••••")]):
            fx=x+16+j*(fw+16); sc.text(fx,492,lab,"Bold",11,DIM,2)
            sc.rect(fx,510,fw,38,fill=BLACK,outline=LINE,lw=2); sc.text(fx+12,529,val,"Medium",15,FG,anchor="lm",glow=3)
    stats=[("КРИТИЧНО","7",CRIT),("ВЫСОКО","8",HIGH),("СРЕДНЕ","17",MED),("НИЗКО","7",LOW),("ОЦЕНКА","0",CRIT),("СТАТУС","ЗАВЕРШЕНО",FG),("ЗАПРОСОВ","714/3000",CYAN)]
    sw=(1520-12*6)/7
    for i,(lab,val,col) in enumerate(stats):
        x=40+i*(sw+12); sc.rect(x,592,sw,92,fill=(6,18,6),outline=col,lw=2)
        sc.text(x+sw/2,606,lab,"Bold",12,DIM,2,anchor="ma")
        vsz=30 if len(val)<=3 else (18 if len(val)<=6 else 17)
        sc.text(x+sw/2,648,val,"Bold",vsz,col,1,anchor="mm",glow=8)
    sc.rect(40,700,1520,14,fill=PANEL,outline=LINE,lw=2); sc.rect(42,702,1516,10,fill=FG)
    sc.rect(40,730,1520,180,fill=BLACK,outline=LINE,lw=2)
    log=[("[14:31:02] > запуск сканирования: http://127.0.0.1:8000 (режим: полный)",DIM),
         ("[14:31:02] > OpenAPI: найдено 24 эндпоинта, 27 поверхностей атаки",DIM),
         ("[14:31:05] [!] КРИТИЧНО: SQL-инъекция — GET /api/users/{id} (param: id)",CRIT),
         ("[14:31:06] [!] КРИТИЧНО: IDOR (BOLA) — GET /api/orders/{id}",CRIT),
         ("[14:31:09] [WARN] СРЕДНЕ: отражённый XSS — GET /api/search?q=",MED),
         ("[14:31:12] > проверок выполнено: 34/34 · запросов: 714/3000",DIM),
         ("[14:31:12] [OK] сканирование завершено · найдено 39 уязвимостей · оценка 0/100",FG)]
    for i,(ln,col) in enumerate(log): sc.text(56,746+i*24,ln,"Medium",14,col,glow=4 if col!=DIM else 0)
    button_row(sc,40,928,1520,44,[("СФОРМИРОВАТЬ ОТЧЁТ (HTML / PDF)",FG,True),("ЭКСПОРТ JSON",CYAN,False),("ЭКСПОРТ CSV",CYAN,False),("ЭКСПОРТ EXCEL",CYAN,False)],size=14,tracking=2)
    sc.save(os.path.join(OUT,"mockup_scanner.png"))
def history():
    sc=Screen(1600,1000); header(sc); tabs(sc,"ИСТОРИЯ")
    sc.panel(40,176,1520,300,"> ДИНАМИКА УЯЗВИМОСТЕЙ"); lx=1010
    for lab,col in [("КРИТИЧНО",CRIT),("ВЫСОКО",HIGH),("СРЕДНЕ",MED),("НИЗКО",LOW)]:
        sc.rect(lx,192,14,14,fill=col); sc.text(lx+22,199,lab,"Bold",12,DIM,1,anchor="lm"); lx+=22+tw(lab,F("Bold",12),1)/S+28
    px,py,pw,ph=90,232,1420,200; sc.rect(px,py,pw,ph,fill=(3,8,3),outline=LINE,lw=1)
    for v in range(0,21,5):
        yy=py+ph-(v/20)*ph; sc.line(px,yy,px+pw,yy,(16,40,16),1); sc.text(px-12,yy,str(v),"Medium",12,DIM,anchor="rm")
    dates=["24.11","25.11","26.11","27.11","28.11","29.11","30.11","01.12"]
    series=[([2,3,3,5,4,6,7,7],CRIT),([1,2,4,3,5,6,8,8],HIGH),([4,6,5,9,10,12,15,17],MED),([1,2,3,4,5,6,7,7],LOW)]; n=len(dates)
    for i,d in enumerate(dates): sc.text(px+(i/(n-1))*pw,py+ph+10,d,"Medium",12,DIM,anchor="ma")
    for vals,col in series:
        pts=[(px+(i/(n-1))*pw,py+ph-(v/20)*ph) for i,v in enumerate(vals)]
        for a,b in zip(pts,pts[1:]): sc.line(a[0],a[1],b[0],b[1],col,3)
        for xx,yy in pts: sc.rect(xx-4,yy-4,8,8,fill=col)
    sc.panel(40,492,1520,372,"> ИСТОРИЯ СКАНИРОВАНИЙ")
    cols=[("",44),("ID",56),("ДАТА (МСК)",190),("ЦЕЛЬ",560),("CRIT",72),("HIGH",72),("MED",72),("LOW",72),("ДЕЙСТВИЯ",300)]
    x0=58; xs=[]; cx=x0
    for _,w in cols: xs.append(cx); cx+=w
    hy=540; sc.rect(x0,hy,1484,34,fill=PANEL,outline=LINE,lw=1)
    for (lab,w),xx in zip(cols,xs):
        if lab=="": checkbox(sc,xx+12,hy+8,18,False)
        else: sc.text(xx+10,hy+17,lab,"Bold",13,DIM,1,anchor="lm")
    rows=[("42","01.12.2026 14:31","http://127.0.0.1:8000",7,8,17,7,True),("41","30.11.2026 18:05","http://127.0.0.1:8000",6,6,12,6,False),
          ("40","29.11.2026 11:47","http://127.0.0.1:8000",4,5,10,5,False),("39","28.11.2026 09:12","http://127.0.0.1:8000",3,3,6,3,False)]
    ry=hy+34
    for r,(sid,date,target,c,h,m,l,chk) in enumerate(rows):
        yy=ry+r*70; sc.line(x0,yy,x0+1484,yy,LINE,1); checkbox(sc,xs[0]+12,yy+25,18,chk)
        sc.text(xs[1]+10,yy+35,"#"+sid,"Bold",14,FG,anchor="lm",glow=3); sc.text(xs[2]+10,yy+35,date,"Medium",13,FG,anchor="lm")
        sc.text(xs[3]+10,yy+35,target,"Medium",13,DIM,anchor="lm")
        for k,(val,col) in enumerate([(c,CRIT),(h,HIGH),(m,MED),(l,LOW)]): sc.text(xs[4+k]+36,yy+35,str(val),"Bold",16,col,anchor="mm",glow=5)
        ax=xs[8]+10; aw=136; ah=28
        for k,(lab,col) in enumerate([("ОТЧЁТ",FG),("ДИАГРАММА",CYAN),("ZIP",FG),("УДАЛИТЬ",ERROR)]):
            bx=ax+(k%2)*(aw+6); by=yy+6+(k//2)*(ah+4)
            sc.rect(bx,by,aw,ah,fill=(4,10,4),outline=col,lw=2); sc.text(bx+aw/2,by+ah/2,lab,"Bold",11,col,1,anchor="mm")
    sc.line(x0,ry+4*70,x0+1484,ry+4*70,LINE,1)
    button_row(sc,40,884,1520,44,[("ОЧИСТИТЬ ВСЮ ИСТОРИЮ",ERROR,False),("ЭКСПОРТ ИСТОРИИ (XLSX)",CYAN,False),("ОБНОВИТЬ",FG,False),("СРАВНИТЬ (0/2)",DIM,False)],size=14,tracking=2)
    sc.save(os.path.join(OUT,"mockup_history.png"))
def vulns():
    sc=Screen(1600,1000); header(sc,active_btn="СПРАВОЧНИК УЯЗВИМОСТЕЙ")
    sc.button(40,112,230,40,"< НАЗАД К СКАНЕРУ",CYAN,size=13,tracking=2)
    sc.text(300,132,"СПРАВОЧНИК УЯЗВИМОСТЕЙ","Bold",22,FG,tracking=3,anchor="lm",glow=8)
    sc.rect(40,172,1520,48,fill=BLACK,outline=CYAN,lw=2); sc.text(58,196,">","Bold",18,CYAN,anchor="lm",glow=5)
    sc.text(84,196,"ПОИСК: название, CWE, OWASP…  (йцукен <-> qwerty)","Medium",15,DIM,anchor="lm")
    cards=[("SQL Injection","SQL-инъекция","CRITICAL",CRIT,"CWE-89","OWASP API1:2023",True),
           ("Broken Object Level Authorization","IDOR / BOLA — доступ к чужим объектам","CRITICAL",CRIT,"CWE-639","OWASP API1:2023",True),
           ("Sensitive Data Exposure","Утечка чувствительных данных","HIGH",HIGH,"CWE-200","OWASP API3:2023",True),
           ("Reflected Cross-Site Scripting","Отражённый XSS","MEDIUM",MED,"CWE-79","OWASP API8:2023",True),
           ("Open CORS Policy","Открытая политика CORS","MEDIUM",MED,"CWE-942","OWASP API8:2023",False),
           ("Missing Rate Limiting","Отсутствие ограничения запросов","LOW",LOW,"CWE-770","OWASP API4:2023",False)]
    cw=(1520-20)/2; ch=222
    for i,(en,ru,lv,col,cwe,owasp,quick) in enumerate(cards):
        x=40+(i%2)*(cw+20); y=240+(i//2)*(ch+18)
        sc.rect(x,y,cw,ch,fill=(6,18,6),outline=col,lw=2); sc.rect(x,y,5,ch,fill=col)
        bf=F("Bold",12); bw=tw(lv,bf,2)/S+24
        sc.rect(x+cw-bw-16,y+16,bw,26,fill=col); sc.text(x+cw-bw/2-16,y+29,lv,"Bold",12,BG,2,anchor="mm")
        sc.text(x+22,y+22,en,"Bold",19,col,glow=7,maxw=cw-bw-50); sc.text(x+22,y+58,ru,"Medium",15,FG,glow=3,maxw=cw-44)
        sc.line(x+22,y+92,x+cw-22,y+92,LINE,1)
        sc.text(x+22,y+108,"Что это: простыми словами о риске и способе эксплуатации.","Medium",12,DIM,maxw=cw-44)
        sc.text(x+22,y+130,"Как закрыть: рекомендация по устранению уязвимости.","Medium",12,DIM,maxw=cw-44)
        cx=x+22; cy=y+166
        for chip,ccol in [(cwe,CYAN),(owasp,CYAN)]:
            cf=F("Bold",12); cw2=tw(chip,cf,1)/S+20
            sc.rect(cx,cy,cw2,26,fill=(4,10,14),outline=ccol,lw=1); sc.text(cx+cw2/2,cy+13,chip,"Bold",12,ccol,1,anchor="mm"); cx+=cw2+10
        if quick:
            chip="» БЫСТРЫЙ РЕЖИМ"; cf=F("Bold",11); cw2=tw(chip,cf,1)/S+18
            sc.rect(cx,cy,cw2,26,fill=(20,16,0),outline=MED,lw=1); sc.text(cx+cw2/2,cy+13,chip,"Bold",11,MED,1,anchor="mm")
    sc.save(os.path.join(OUT,"mockup_vulns.png"))
def report():
    sc=Screen(1600,1000,bg=(232,234,237))
    INK=(26,26,26); SUB=(102,102,102); MUT=(120,120,120); BD=(200,202,205)
    sc.rect(254,46,1100,918,fill=(210,212,215)); sc.rect(250,40,1100,918,fill=WHITE,outline=(225,227,230),lw=1)
    px=300; pw=1000
    sc.text(px,86,"Отчёт об аудите безопасности API","Bold",22,(17,17,17))
    sc.text(px,120,"DEVSECOPS SECURITY ASSESSMENT","SemiBold",12,SUB,tracking=2)
    sc.text(px+pw,86,"Документ № 20261201-01","Medium",12,(85,85,85),anchor="ra")
    sc.text(px+pw,108,"Дата формирования (МСК): 01.12.2026, 14:32:07","Medium",12,(85,85,85),anchor="ra")
    sc.line(px,146,px+pw,146,INK,2)
    meta=[("Целевой ресурс","http://127.0.0.1:8000"),("Режим сканирования","Полный (34 проверки)"),("Дата и время (МСК)","01.12.2026, 14:31:02 (UTC+3)"),("Покрытие","эндпоинтов 24, поверхностей 27, запросов 714 / бюджет 3000")]
    my=166; rh=34; lw_=240
    for i,(k,v) in enumerate(meta):
        yy=my+i*rh; sc.rect(px,yy,pw,rh,outline=BD,lw=1); sc.rect(px,yy,lw_,rh,fill=(245,246,248),outline=BD,lw=1)
        sc.text(px+12,yy+rh/2,k,"SemiBold",12,INK,anchor="lm"); sc.text(px+lw_+12,yy+rh/2,v,"Medium",12,(40,40,40),anchor="lm")
    sy=my+4*rh+24; sc.text(px,sy,"Сводка результатов","Bold",15,INK)
    boxes=[("Оценка","0",CRIT),("Критично","7",CRIT),("Высоко","8",HIGH),("Средне","17",(200,140,0)),("Низко","7",(0,150,60))]
    bw=(pw-4*14)/5; by=sy+28
    for i,(lab,val,col) in enumerate(boxes):
        x=px+i*(bw+14); sc.rect(x,by,bw,86,fill=(250,251,252),outline=BD,lw=1); sc.rect(x,by,bw,4,fill=col)
        sc.text(x+bw/2,by+30,val,"Bold",30,col,anchor="ma"); sc.text(x+bw/2,by+66,lab,"SemiBold",12,SUB,anchor="ma")
    fy=by+86+26; sc.text(px,fy,"Найденные уязвимости","Bold",15,INK)
    cols=[("Уровень",110),("Тип",210),("Эндпоинт",210),("Описание",250),("Рекомендация",220)]
    ty=fy+26; cx=px; xs=[]
    for _,w in cols: xs.append(cx); cx+=w
    sc.rect(px,ty,pw,30,fill=(240,241,243),outline=BD,lw=1)
    for (lab,w),xx in zip(cols,xs): sc.text(xx+8,ty+15,lab,"Bold",11,INK,anchor="lm")
    findings=[("CRITICAL",CRIT,"SQL Injection","GET /api/users/{id}","Инъекция в параметр id","Параметризовать запросы"),
              ("CRITICAL",CRIT,"IDOR / BOLA","GET /api/orders/{id}","Доступ к чужому заказу","Проверять владельца объекта"),
              ("HIGH",HIGH,"Data Exposure","GET /api/debug","Утечка стека и конфигов","Отключить debug-эндпоинт"),
              ("MEDIUM",(200,140,0),"Reflected XSS","GET /api/search","XSS в параметре q","Экранировать вывод, CSP"),
              ("LOW",(0,150,60),"No Rate Limit","POST /login","Нет лимита попыток","Ввести rate-limit / 429")]
    ry=ty+30; rh2=52
    for r,(lv,col,typ,ep,desc,rec) in enumerate(findings):
        yy=ry+r*rh2; sc.rect(px,yy,pw,rh2,outline=BD,lw=1)
        for xx,(_,w) in zip(xs,cols): sc.line(xx,yy,xx,yy+rh2,BD,1)
        bf=F("Bold",10); bw2=tw(lv,bf,1)/S+14
        sc.rect(xs[0]+8,yy+rh2/2-11,bw2,22,fill=col); sc.text(xs[0]+8+bw2/2,yy+rh2/2,lv,"Bold",10,WHITE,1,anchor="mm")
        sc.text(xs[1]+8,yy+rh2/2,typ,"SemiBold",11,INK,anchor="lm",maxw=200); sc.text(xs[2]+8,yy+rh2/2,ep,"Medium",10,(60,60,60),anchor="lm",maxw=200)
        sc.text(xs[3]+8,yy+rh2/2,desc,"Medium",10,(60,60,60),anchor="lm",maxw=240); sc.text(xs[4]+8,yy+rh2/2,rec,"Medium",10,(60,60,60),anchor="lm",maxw=210)
    sc.text(px,ry+5*rh2+22,"Сформировано DevSecOps DAST-сканером REST API · 01.12.2026 14:32 МСК · документ № 20261201-01 · стр. 1/1","Medium",10,MUT)
    sc.save(os.path.join(OUT,"mockup_report.png"),scanlines=False,vignette=False)
if __name__=="__main__":
    login(); scanner(); history(); vulns(); report()
