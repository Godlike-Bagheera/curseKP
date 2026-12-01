# -*- coding: utf-8 -*-
"""make_mockups.py — каркасные (wireframe) макеты экранов сканера REST API.
Серо-белая палитра: текст + серые блоки-заглушки, без фирменных цветов.
Запуск: python3 make_mockups.py  (рядом с репозиторием curseKP)
"""
import os
from PIL import Image, ImageDraw, ImageFont

def _font_path():
    try:
        import matplotlib
        p = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
        if os.path.exists(os.path.join(p, "DejaVuSans.ttf")):
            return p + "/DejaVuSans.ttf", p + "/DejaVuSans-Bold.ttf", p + "/DejaVuSansMono.ttf", p + "/DejaVuSansMono-Bold.ttf"
    except Exception:
        pass
    b = os.path.join(os.path.dirname(__file__), "mockup_fonts")
    return b+"/JBM-Regular.ttf", b+"/JBM-Bold.ttf", b+"/JBM-Regular.ttf", b+"/JBM-Bold.ttf"

FR, FB, FM, FMB = _font_path()
INK="#333333"; SUB="#666666"; MUT="#9A9A9A"; LINE="#C9C9C9"; LINED="#A6A6A6"
PANEL="#FAFAFA"; BLOCK="#E4E4E4"; BLOCK2="#D4D4D4"; WHITE="#FFFFFF"; HEAD="#EFEFEF"

class WF:
    def __init__(self, w=1600, h=1000, bg=WHITE):
        self.W, self.H = w, h
        self.im = Image.new("RGB", (w, h), bg)
        self.d = ImageDraw.Draw(self.im)
        self._fc = {}
    def f(self, s, bold=False, mono=False):
        k=(s,bold,mono)
        if k not in self._fc:
            path = (FMB if bold else FM) if mono else (FB if bold else FR)
            self._fc[k]=ImageFont.truetype(path, s)
        return self._fc[k]
    def t(self, x, y, s, size=22, color=INK, bold=False, mono=False, anchor="la"):
        self.d.text((x,y), s, font=self.f(size,bold,mono), fill=color, anchor=anchor)
    def tw(self, s, size=22, bold=False, mono=False):
        return self.f(size,bold,mono).getbbox(s)[2]
    def box(self, x, y, w, h, fill=None, outline=LINE, width=2, r=8, dash=False):
        if dash:
            self.d.rounded_rectangle((x,y,x+w,y+h), radius=r, fill=fill, outline=None)
            # пунктирная рамка
            step=10
            for xx in range(int(x)+r, int(x+w)-r, step*2):
                self.d.line((xx,y,xx+step,y), fill=outline, width=width)
                self.d.line((xx,y+h,xx+step,y+h), fill=outline, width=width)
            for yy in range(int(y)+r, int(y+h)-r, step*2):
                self.d.line((x,yy,x,yy+step), fill=outline, width=width)
                self.d.line((x+w,yy,x+w,yy+step), fill=outline, width=width)
        else:
            self.d.rounded_rectangle((x,y,x+w,y+h), radius=r, fill=fill, outline=outline, width=width)
    def bar(self, x, y, w, h=14, fill=BLOCK, r=4):
        self.d.rounded_rectangle((x,y,x+w,y+h), radius=r, fill=fill)
    def label(self, x, y, s):
        self.t(x, y, ">", 24, MUT, bold=True); self.t(x+26, y, s, 24, INK, bold=True)
    def inp(self, x, y, w, h, txt, mono=True, ph=False):
        self.box(x,y,w,h, fill=WHITE, outline=LINED, width=2, r=6)
        self.t(x+14, y+h//2, txt, 21, MUT if ph else SUB, mono=mono, anchor="lm")
    def btn(self, x, y, txt, h=46, primary=False, size=20, pad=22):
        w = self.tw(txt,size,bold=True)+pad*2
        self.box(x,y,w,h, fill=BLOCK2 if primary else WHITE, outline=LINED if primary else LINE, width=2, r=6)
        self.t(x+w//2, y+h//2, txt, size, INK if primary else SUB, bold=True, anchor="mm")
        return w
    def chk(self, x, y, checked=False, s=22):
        self.box(x,y,s,s, fill=WHITE, outline=LINED, width=2, r=3)
        if checked:
            self.d.line((x+4,y+s//2,x+s//2-1,y+s-5), fill=SUB, width=3)
            self.d.line((x+s//2-1,y+s-5,x+s-4,y+4), fill=SUB, width=3)
    def header(self):
        self.t(40, 34, "DEVSECOPS // СКАНЕР REST API", 34, INK, bold=True)
        bx=self.W-330
        self.box(bx, 40, 290, 42, fill=PANEL, outline=LINE, width=2, r=6)
        self.t(bx+16, 61, "ПОЛЬЗОВАТЕЛЬ: admin", 19, SUB, anchor="lm")
        x=self.W-40
        for s in ["ВЫЙТИ","СПРАВОЧНИК УЯЗВИМОСТЕЙ","О ПРОЕКТЕ"]:
            w=self.tw(s,19,bold=True); x-=w
            self.t(x, 100, s, 19, SUB if s!="ВЫЙТИ" else INK, bold=True)
            x-=36
        self.d.line((40,132,self.W-40,132), fill=LINE, width=2)
    def tabs(self, active="СКАНЕР"):
        x=40; y=152
        for s in ["СКАНЕР","ИСТОРИЯ"]:
            w=self.tw(s,22,bold=True)+44
            if s==active:
                self.box(x,y,w,48, fill=WHITE, outline=INK, width=3, r=6)
                self.t(x+w//2,y+24,s,22,INK,bold=True,anchor="mm")
            else:
                self.box(x,y,w,48, fill=PANEL, outline=LINE, width=2, r=6)
                self.t(x+w//2,y+24,s,22,MUT,bold=True,anchor="mm")
            x+=w+16
        self.d.line((40,214,self.W-40,214), fill=LINE, width=2)
    def save(self, name):
        self.im.save(os.path.join(os.path.dirname(__file__), name))
        print("  ", name, self.im.size)

def login():
    d=WF()
    d.t(800, 120, "DEVSECOPS // ВХОД", 40, INK, bold=True, anchor="mm")
    d.t(800, 168, "СКАНЕР REST API", 24, SUB, anchor="mm")
    px,py,pw,ph=490,220,620,560
    d.box(px,py,pw,ph, fill=PANEL, outline=LINE, width=2, r=12)
    d.t(px+50,py+48,"ЛОГИН",20,SUB,bold=True)
    d.inp(px+50,py+80,pw-100,50,"admin")
    d.t(px+50,py+168,"ПАРОЛЬ",20,SUB,bold=True)
    d.inp(px+50,py+200,pw-100,50,"••••••••")
    bw=240; bx=px+(pw-bw)//2
    d.box(bx,py+300,bw,56, fill=BLOCK2, outline=LINED, width=2, r=8)
    d.t(bx+bw//2,py+328,"ВОЙТИ",22,INK,bold=True,anchor="mm")
    d.d.line((px+50,py+400,px+pw-50,py+400), fill=LINE, width=2)
    d.t(px+pw//2,py+430,"GUEST / GUEST — только просмотр",19,MUT,anchor="mm")
    d.bar(px+170,py+470,280,12,fill=BLOCK)
    d.bar(px+210,py+494,200,12,fill=BLOCK)
    d.save("mockup_login.png")

def scanner():
    d=WF(); d.header(); d.tabs("СКАНЕР")
    x=40; w=660; y=240
    d.label(x,y,"ЦЕЛЕВОЙ URL"); y+=34
    d.inp(x,y,w,48,"http://127.0.0.1:8000"); y+=64
    bw=d.btn(x,y,"ЗАПУСТИТЬ",primary=True); d.btn(x+bw+16,y,"ОСТАНОВИТЬ"); y+=78
    d.label(x,y,"РЕЖИМ СКАНИРОВАНИЯ"); y+=34
    mx=x
    for s,act in [("БЫСТРЫЙ",False),("ПОЛНЫЙ",True),("СВОЙ",False)]:
        ww=d.tw(s,19,bold=True)+36
        d.box(mx,y,ww,42, fill=BLOCK2 if act else WHITE, outline=LINED if act else LINE, width=2, r=6)
        d.t(mx+ww//2,y+21,s,19,INK if act else MUT,bold=True,anchor="mm"); mx+=ww+12
    y+=66
    d.label(x,y,"ПРОВЕРКИ (ВЫБОРОЧНЫЙ РЕЖИМ)"); y+=34
    d.box(x,y,w,132, fill=PANEL, outline=LINE, width=2, r=8)
    rows=[("SQL-инъекция",True),("IDOR / BOLA",True),("Заголовки безопасности",False)]
    ry=y+14
    for name,ck in rows:
        d.chk(x+16,ry,ck); d.t(x+50,ry+11,name,19,SUB,anchor="lm")
        d.bar(x+330,ry+4,240 if ck else 300,12); ry+=36
    y+=156
    d.label(x,y,"АВТОРИЗАЦИЯ"); y+=34
    for title,tag,dash in [("АККАУНТ 1 — ОСНОВНОЙ («АЛИСА»)",None,False),
                           ("АККАУНТ 2 — ЧУЖОЙ АККАУНТ («БОБ»)","чужой",True)]:
        d.box(x,y,w,104, fill=PANEL, outline=LINED if dash else LINE, width=2, r=8, dash=dash)
        d.t(x+16,y+12,title,19,INK,bold=True)
        d.t(x+16,y+48,"ЛОГИН:",17,SUB,bold=True); d.t(x+110,y+48,"alice" if not dash else "bob",17,SUB,mono=True)
        d.t(x+16,y+74,"ПАРОЛЬ:",17,SUB,bold=True); d.t(x+110,y+74,"••••••••",17,SUB,mono=True)
        if tag:
            tw=d.tw(tag,15,bold=True)+20
            d.box(x+w-tw-14,y+12,tw,26, fill=BLOCK, outline=None, r=4)
            d.t(x+w-tw//2-14,y+25,tag,15,SUB,bold=True,anchor="mm")
        y+=120
    rx=740; rw=820; y=240
    cnt=[("КРИТИЧНО","0"),("ВЫСОКО","0"),("СРЕДНЕ","0"),("НИЗКО","0"),("ОЦЕНКА","100"),("СТАТУС","IDLE"),("ЗАПРОСОВ","0/3000")]
    cw=(rw-6*10)//7; cx=rx
    for lab,val in cnt:
        d.box(cx,y,cw,80, fill=PANEL, outline=LINE, width=2, r=6)
        d.t(cx+cw//2,y+22,lab,14,SUB,bold=True,anchor="mm")
        d.t(cx+cw//2,y+54,val,22,INK,bold=True,mono=True,anchor="mm"); cx+=cw+10
    y+=104
    d.label(rx,y,"ПРОГРЕСС"); d.t(rx+rw,y+4,"45%",19,SUB,mono=True,anchor="ra"); y+=32
    d.box(rx,y,rw,18, fill=HEAD, outline=LINE, width=2, r=6)
    d.d.rounded_rectangle((rx,y,rx+int(rw*0.45),y+18), radius=6, fill=BLOCK2)
    y+=42
    th=430
    d.box(rx,y,rw,th, fill=WHITE, outline=LINE, width=2, r=8)
    d.d.rounded_rectangle((rx,y,rx+rw,y+36), radius=8, fill=HEAD)
    d.d.rectangle((rx,y+18,rx+rw,y+36), fill=HEAD)
    d.t(rx+14,y+18,"ЖУРНАЛ СКАНИРОВАНИЯ",16,SUB,bold=True,anchor="lm")
    logs=["[12:04:01] > Цель: http://127.0.0.1:8000",
          "[12:04:01] > Загрузка OpenAPI-спецификации...",
          "[12:04:02] > Найдено эндпоинтов: 24, поверхностей: 27",
          "[12:04:02] > Проверки: SQLi, XSS, BOLA, заголовки...",
          "[12:04:03] [HIGH] /api/users/{id}: SQL-инъекция",
          "[12:04:04] [CRITICAL] /api/orders: IDOR (BOLA)",
          "[12:04:05] > Прогресс: 45% (1345/3000 запросов)",
          "[12:04:06] [MEDIUM] Отсутствует X-Frame-Options"]
    ly=y+52
    for s in logs:
        d.t(rx+14,ly,s,17,SUB,mono=True); ly+=30
    d.bar(rx+14,ly+6,520,12); d.bar(rx+14,ly+28,420,12); d.bar(rx+14,ly+50,560,12)
    y+=th+22
    bx=rx
    for s in ["СФОРМИРОВАТЬ ОТЧЁТ (HTML/PDF)","ЭКСПОРТ JSON","ЭКСПОРТ CSV","ЭКСПОРТ EXCEL"]:
        bw=d.btn(bx,y,s,h=44,size=16,pad=14); bx+=bw+10
    d.save("mockup_scanner.png")

def history():
    d=WF(); d.header(); d.tabs("ИСТОРИЯ")
    x=40; w=1520; y=240
    d.label(x,y,"ДИНАМИКА УЯЗВИМОСТЕЙ"); y+=34
    ch=230
    d.box(x,y,w,ch, fill=PANEL, outline=LINE, width=2, r=8)
    ax,ay=x+56,y+24; aw,ah=w-120,ch-64
    d.d.line((ax,ay,ax,ay+ah), fill=LINED, width=2)
    d.d.line((ax,ay+ah,ax+aw,ay+ah), fill=LINED, width=2)
    for i in range(1,4):
        yy=ay+ah*i//4
        d.d.line((ax,yy,ax+aw,yy), fill=LINE, width=1)
    import math
    series=[("#4A4A4A",0,[]),("#7A7A7A",14,[12,6]),("#A8A8A8",30,[4,6]),("#C8C8C8",46,[2,8])]
    for col,off,dash in series:
        pts=[]
        for i in range(13):
            px=ax+10+i*(aw-20)//12
            py=ay+ah-18-off-int(38*math.sin(i/2.1+off))- (i%3)*7
            pts.append((px,py))
        for i in range(len(pts)-1):
            if dash:
                x1,y1=pts[i]; x2,y2=pts[i+1]
                seg=math.hypot(x2-x1,y2-y1); n=max(1,int(seg//(dash[0]+dash[1])))
                for k in range(n+1):
                    t1=min(1.0,(k*(dash[0]+dash[1]))/seg); t2=min(1.0,(k*(dash[0]+dash[1])+dash[0])/seg)
                    d.d.line((x1+(x2-x1)*t1,y1+(y2-y1)*t1,x1+(x2-x1)*t2,y1+(y2-y1)*t2), fill=col, width=3)
            else:
                d.d.line((pts[i],pts[i+1]), fill=col, width=3)
    lx=x+w-330
    for lab,col in [("CRIT","#4A4A4A"),("HIGH","#7A7A7A"),("MED","#A8A8A8"),("LOW","#C8C8C8")]:
        d.d.line((lx,y+18,lx+34,y+18), fill=col, width=4)
        d.t(lx+42,y+18,lab,16,SUB,bold=True,anchor="lm"); lx+=74
    y+=ch+26
    d.label(x,y,"ИСТОРИЯ СКАНИРОВАНИЙ"); y+=34
    cols=[("",44),("ID",64),("ДАТА (МСК)",190),("ЦЕЛЬ",330),("CRIT",70),("HIGH",70),("MED",70),("LOW",70),("ДЕЙСТВИЯ",330)]
    th=44+3*76
    d.box(x,y,w,th, fill=WHITE, outline=LINE, width=2, r=8)
    d.d.rounded_rectangle((x,y,x+w,y+44), radius=8, fill=HEAD)
    d.d.rectangle((x,y+22,x+w,y+44), fill=HEAD)
    cx=x+16
    for lab,cw in cols:
        if lab: d.t(cx,y+22,lab,17,SUB,bold=True,anchor="lm")
        cx+=cw
    rows=[(True,"14","02.12.2026 12:04","http://127.0.0.1:8000","2","5","8","4"),
          (False,"13","02.12.2026 10:15","http://127.0.0.1:8000","0","1","3","2"),
          (False,"12","01.12.2026 18:30","http://api.test.local","1","4","5","3")]
    ry=y+44
    for row in rows:
        cx=x+16
        d.chk(cx+4,ry+26,row[0]); cx+=cols[0][1]
        for i in range(1,8):
            d.t(cx,ry+38,row[i],18,SUB,mono=(i in (1,2,4,5,6,7)),anchor="lm"); cx+=cols[i][1]
        bx,by=cx,ry+10
        for k,s in enumerate(["ОТЧЁТ","ДИАГРАММА","ZIP","УДАЛИТЬ"]):
            bw=150 if s=="ДИАГРАММА" else 100
            d.box(bx,by,bw,26, fill=WHITE, outline=LINED if s=="УДАЛИТЬ" else LINE, width=2, r=4)
            d.t(bx+bw//2,by+13,s,14,SUB,bold=True,anchor="mm")
            if k%2==0: bx+=bw+8
            else: bx-= (150+8) if s=="УДАЛИТЬ" else (bw+8); by+=30
            if k==0: bx=cx+108
            if k==2: bx=cx
        ry+=76
        if ry<y+th: d.d.line((x+12,ry,x+w-12,ry), fill=LINE, width=1)
    y+=th+24
    bx=x
    for s,pr in [("ОЧИСТИТЬ ВСЮ ИСТОРИЮ",False),("ЭКСПОРТ ИСТОРИИ (XLSX)",False),("ОБНОВИТЬ",True),("СРАВНИТЬ (0/2)",False)]:
        bw=d.btn(bx,y,s,h=46,size=18,primary=pr); bx+=bw+16
    d.save("mockup_history.png")

def vulns():
    d=WF(); d.header()
    d.t(40,158,"СПРАВОЧНИК УЯЗВИМОСТЕЙ",28,INK,bold=True)
    d.d.line((40,200,1560,200), fill=LINE, width=2)
    y=224
    d.box(40,y,1520,52, fill=WHITE, outline=LINED, width=2, r=8)
    d.d.ellipse((60,y+14,84,y+38), outline=MUT, width=3)
    d.d.line((82,y+36,94,y+48), fill=MUT, width=3)
    d.t(108,y+26,"Поиск по названию, CWE или описанию...",20,MUT,anchor="lm")
    y+=84
    cards=[("SQL Injection","SQL-инъекция","CRITICAL","CWE-89 · OWASP A03:2021"),
           ("Broken Object Level Authorization","IDOR / BOLA","CRITICAL","CWE-639 · OWASP API1:2023"),
           ("Cross-Site Scripting (XSS)","Межсайтовый скриптинг","MEDIUM","CWE-79 · OWASP A07:2021"),
           ("Security Misconfiguration","Небезопасная конфигурация","MEDIUM","CWE-16 · OWASP A05:2021"),
           ("Sensitive Data Exposure","Утечка данных","HIGH","CWE-200 · OWASP A02:2021"),
           ("Rate Limiting","Ограничение запросов","LOW","CWE-770 · OWASP API4:2023")]
    cw,chh=740,150
    for i,(en,ru,lv,tags) in enumerate(cards):
        cx=40+(i%2)*(cw+40); cy=y+(i//2)*(chh+24)
        d.box(cx,cy,cw,chh, fill=PANEL, outline=LINE, width=2, r=10)
        d.t(cx+20,cy+16,en,22,INK,bold=True)
        d.t(cx+20,cy+50,ru,19,SUB)
        bw=d.tw(lv,15,bold=True)+24
        d.box(cx+cw-bw-18,cy+16,bw,28, fill=BLOCK, outline=LINED, width=1, r=4)
        d.t(cx+cw-bw//2-18,cy+30,lv,15,INK,bold=True,anchor="mm")
        d.bar(cx+20,cy+86,420,12); d.bar(cx+20,cy+106,340,12)
        d.t(cx+20,cy+128,tags,16,MUT,mono=True)
    d.save("mockup_vulns.png")

def report():
    d=WF(bg="#F0F0F0")
    px,py,pw,ph=225,50,1150,900
    d.d.rectangle((px+6,py+6,px+pw+6,py+ph+6), fill="#DDDDDD")
    d.d.rectangle((px,py,px+pw,py+ph), fill=WHITE, outline=LINE, width=2)
    d.t(px+pw//2,py+44,"ОТЧЁТ ОБ АУДИТЕ БЕЗОПАСНОСТИ API",26,INK,bold=True,anchor="mm")
    d.t(px+pw//2,py+76,"Сканер REST API · DevSecOps",17,MUT,anchor="mm")
    mx,my=px+50,py+110; mw=pw-100
    d.box(mx,my,mw,96, fill=WHITE, outline=LINED, width=2, r=0)
    d.d.line((mx,my+48,mx+mw,my+48), fill=LINED, width=1)
    d.d.line((mx+mw//2,my,mx+mw//2,my+96), fill=LINED, width=1)
    meta=[("Цель:","http://127.0.0.1:8000"),("Режим:","Полный (34 проверки)"),
          ("Дата (МСК):","02.12.2026 12:04"),("Покрытие:","24 эндпоинта · 27 поверхностей")]
    for i,(k,v) in enumerate(meta):
        cx=mx+(i%2)*(mw//2)+14; cy=my+(i//2)*48+24
        d.t(cx,cy,k,17,SUB,bold=True,anchor="lm"); d.t(cx+110,cy,v,17,INK,mono=True,anchor="lm")
    sy=my+126
    d.t(mx,sy,"Сводка",20,INK,bold=True); sy+=32
    summ=[("Оценка","0/100"),("Критично","2"),("Высоко","5"),("Средне","8"),("Низко","4")]
    sw=(mw-4*14)//5; sx=mx
    for lab,val in summ:
        d.box(sx,sy,sw,78, fill=PANEL, outline=LINE, width=2, r=6)
        d.t(sx+sw//2,sy+22,lab,16,SUB,bold=True,anchor="mm")
        d.t(sx+sw//2,sy+52,val,24,INK,bold=True,mono=True,anchor="mm"); sx+=sw+14
    ty=sy+110
    d.t(mx,ty,"Найденные уязвимости",20,INK,bold=True); ty+=32
    cols=[("Уровень",130),("Тип",210),("Эндпоинт",240),("Описание",250),("Рекомендация",220)]
    d.box(mx,ty,mw,40, fill=HEAD, outline=LINED, width=2, r=0)
    cx=mx
    for lab,cw in cols:
        d.t(cx+10,ty+20,lab,16,INK,bold=True,anchor="lm"); cx+=cw
    rows=[("CRITICAL","IDOR (BOLA)","/api/orders/{id}","Доступ к чужим заказам","Проверять владельца объекта"),
          ("CRITICAL","SQL Injection","/api/users/{id}","Инъекция в параметр id","Параметризованные запросы"),
          ("HIGH","Data Exposure","/api/config","Секреты в ответе API","Редактировать секреты"),
          ("MEDIUM","Missing X-Frame","/*","Нет защиты от clickjacking","X-Frame-Options: DENY")]
    ry=ty+40
    for row in rows:
        cx=mx
        for i,val in enumerate(row):
            d.d.rectangle((cx,ry,cx+cols[i][1],ry+52), outline=LINE, width=1)
            d.t(cx+10,ry+26,val,15,INK if i==0 else SUB,bold=(i==0),mono=(i==2),anchor="lm")
            cx+=cols[i][1]
        ry+=52
    d.t(mx,ry+24,"Сформировано автоматически · сканер безопасности REST API · время указано в МСК (UTC+3)",14,MUT)
    d.t(px+pw-50,py+ph-30,"Стр. 1",14,MUT,anchor="rm")
    d.save("mockup_report.png")

if __name__ == "__main__":
    print("Каркасные макеты (серо-белые):")
    login(); scanner(); history(); vulns(); report()
