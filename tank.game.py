import pygame, random, math, sys, json, os, time

pygame.init()
info = pygame.display.Info()
SW, SH = info.current_w, info.current_h
FPS = 60

try:
    SAVE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    SAVE_DIR = os.path.abspath(os.getcwd())

def get_slot_file(slot):
    return os.path.join(SAVE_DIR, f"tank_save_slot{slot}.json")

BLACK=(0,0,0); WHITE=(255,255,255); GREEN=(0,210,0); DGREEN=(0,140,0)
RED=(215,35,35); DRED=(140,0,0); ORANGE=(255,140,0); YELLOW=(255,220,0)
CYAN=(0,220,220); PURPLE=(180,60,220); MAGENTA=(220,60,180); GOLD=(255,200,0)
DARK=(18,18,18); BGCOL=(36,55,36); GCOL=(31,50,31); OBSCOL=(105,82,58); OBSBRD=(72,55,34)
SILVER=(192,192,192)

TANK_SZ=32; BOSS_SZ=54; BULLET_SZ=7
BOSS_LEVELS={3,6,9,12,15,18,21,24,27,30,33,36}

MAP_THEMES=[
    {"name":"Orman",    "bg":(36,55,36),    "grid":(31,50,31),    "obs":(105,82,58),  "obs_brd":(72,55,34),   "deco":"forest"},
    {"name":"Col",      "bg":(180,150,90),  "grid":(165,138,80),  "obs":(140,100,50), "obs_brd":(100,70,20),  "deco":"desert"},
    {"name":"Kutup",    "bg":(200,220,240), "grid":(185,205,225), "obs":(160,190,210),"obs_brd":(120,150,170),"deco":"snow"},
    {"name":"Volkan",   "bg":(60,20,10),    "grid":(75,30,15),    "obs":(90,40,20),   "obs_brd":(200,80,0),   "deco":"lava"},
    {"name":"Sehir",    "bg":(20,20,40),    "grid":(30,30,55),    "obs":(60,60,90),   "obs_brd":(100,100,160),"deco":"city"},
    {"name":"Bataklik", "bg":(45,60,30),    "grid":(38,52,24),    "obs":(70,80,40),   "obs_brd":(40,55,20),   "deco":"swamp"},
    {"name":"Uzay",     "bg":(5,5,20),      "grid":(10,10,35),    "obs":(40,40,80),   "obs_brd":(80,80,160),  "deco":"space"},
    {"name":"Cehennem", "bg":(80,10,10),    "grid":(100,15,15),   "obs":(130,30,20),  "obs_brd":(255,60,0),   "deco":"hell"},
    {"name":"Buz Magarasi","bg":(10,30,60), "grid":(15,40,80),    "obs":(30,60,120),  "obs_brd":(0,150,255),  "deco":"ice_cave"},
    {"name":"Zehirli Orman","bg":(20,50,20),"grid":(25,60,25),    "obs":(40,80,40),   "obs_brd":(0,255,80),   "deco":"toxic"},
]

def get_theme(level):
    return MAP_THEMES[(level-1)%len(MAP_THEMES)]

PERM_UPGRADES=[
    {"id":"p_maxhp",       "name":"Titan Zirhi",       "desc":"Maks can +1",                 "cost":300,  "max":10,"icon":"S"},
    {"id":"p_speed",       "name":"Turbo Motor",        "desc":"Hiz +0.8",                    "cost":250,  "max":8, "icon":"E"},
    {"id":"p_bspeed",      "name":"Roket Mermisi",      "desc":"Mermi hizi +3",               "cost":220,  "max":8, "icon":"R"},
    {"id":"p_cooldown",    "name":"Otomatik Atis",      "desc":"Atis gecikmesi -3",           "cost":280,  "max":8, "icon":"G"},
    {"id":"p_lifesteal",   "name":"Can Calici",         "desc":"Her oldurme +0.3 can",        "cost":400,  "max":5, "icon":"L"},
    {"id":"p_shield",      "name":"Enerji Kalkani",     "desc":"15sn 1 hasar engeller",       "cost":500,  "max":1, "icon":"K"},
    {"id":"p_magnet",      "name":"Miknatıs",           "desc":"Coinler otom cekilir",        "cost":350,  "max":1, "icon":"M"},
    {"id":"p_ricochet",    "name":"Zimba Mermi",        "desc":"Mermi duvarda secer",         "cost":600,  "max":1, "icon":"Z"},
    {"id":"p_spread",      "name":"Sarapnel",           "desc":"5 mermi birden",              "cost":700,  "max":1, "icon":"S"},
    {"id":"p_regen",       "name":"Nano Tamir",         "desc":"Her 8sn 0.5 can",            "cost":450,  "max":5, "icon":"N"},
    {"id":"p_armor",       "name":"Agir Zirh",          "desc":"Temas hasari -%13/sv",        "cost":480,  "max":5, "icon":"A"},
    {"id":"p_pierce",      "name":"Delici Mermi",       "desc":"Mermi 2 hedefe isabet",       "cost":650,  "max":1, "icon":"D"},
    {"id":"p_explosive",   "name":"Patlayici Mermi",    "desc":"Mermi 55px alan hasari",      "cost":800,  "max":1, "icon":"P"},
    {"id":"p_multishot",   "name":"Cok Atisli",         "desc":"+1 ekstra yon/sv",            "cost":550,  "max":4, "icon":"C"},
    {"id":"p_goldboost",   "name":"Altin Gozlu",        "desc":"Coin degeri +25pct/sv",       "cost":320,  "max":5, "icon":"G"},
    {"id":"p_reflect",     "name":"Enerji Yansitmasi",  "desc":"Hasar geri yansir 10pct",     "cost":580,  "max":3, "icon":"Y"},
    {"id":"p_dash",        "name":"Ani Hamle",          "desc":"Shift ile dash",              "cost":420,  "max":1, "icon":"H"},
    {"id":"p_aura",        "name":"Hasar Aurasi",       "desc":"Yakin dusm hasar/sn",         "cost":700,  "max":3, "icon":"U"},
    {"id":"p_critchance",  "name":"Kritik Atis",        "desc":"10pct/sv krit sansi x2 dmg",  "cost":480,  "max":5, "icon":"K"},
    {"id":"p_homing",      "name":"Isil Gudum",         "desc":"Mermi hedefe yaklasir",       "cost":900,  "max":1, "icon":"I"},
    {"id":"p_chain",       "name":"Zincir Atis",        "desc":"Isabet sonrasi zincir",       "cost":850,  "max":1, "icon":"Z"},
    {"id":"p_fortress",    "name":"Kale Modu",          "desc":"Duruyorken 30pct az hasar",   "cost":600,  "max":1, "icon":"F"},
    {"id":"p_berserker",   "name":"Berserker",          "desc":"Can azca hiz +0.5/sv",        "cost":700,  "max":3, "icon":"B"},
    {"id":"p_phantom",     "name":"Hayalet Adim",       "desc":"Engelden gecebilir",          "cost":1200, "max":1, "icon":"H"},
    {"id":"p_overclock",   "name":"Overclock",          "desc":"20sn 5sn 2x atis hizi",       "cost":950,  "max":1, "icon":"O"},
    {"id":"p_thorns",      "name":"Dikenli Zirh",       "desc":"Hasar alanda 20pct geri",     "cost":650,  "max":3, "icon":"D"},
    {"id":"p_timemaster",  "name":"Zaman Hakimi",       "desc":"Mermi 15pct daha hizli",      "cost":750,  "max":3, "icon":"T"},
    {"id":"p_ghostbullet", "name":"Hayalet Mermi",      "desc":"Mermi engelden gecer",        "cost":800,  "max":1, "icon":"H"},
    {"id":"p_supershield", "name":"Super Kalkan",       "desc":"Kalkan 2 hasar tutar",        "cost":900,  "max":1, "icon":"S"},
    {"id":"p_doubledmg",   "name":"Cift Hasar",         "desc":"Tum mermi hasari +1",         "cost":1100, "max":3, "icon":"C"},
    {"id":"p_coinmagnet2", "name":"Altin Hunisi",       "desc":"Coin cekme mesafesi x2",      "cost":400,  "max":2, "icon":"A"},
    {"id":"p_speedaura",   "name":"Hiz Aurasi",         "desc":"Oyuncu +1 hiz/sv",            "cost":500,  "max":3, "icon":"H"},
    {"id":"p_bulletwall",  "name":"Mermi Duvari",       "desc":"Her 30sn 1sn mermi blok",     "cost":850,  "max":1, "icon":"M"},
    {"id":"p_healshot",    "name":"Iyilestirici Atis",  "desc":"Her 10. isabet +0.5 can",     "cost":600,  "max":3, "icon":"I"},
    {"id":"p_shadowstep",  "name":"Golge Adimi",        "desc":"Hasar alininca 1sn supers",   "cost":1000, "max":1, "icon":"G"},
    {"id":"p_invincible_god","name":"YENILMEZ",
     "desc":"Tum yukseltmeler maxta acilir!",
     "cost":0,"max":1,"icon":"*","locked_until_all_max":True},
]

TEMP_UPGRADES=[
    {"id":"t_hp",          "name":"+1 Can",             "desc":"Aninda 1 can",                "cost":120,  "icon":"H"},
    {"id":"t_fullhp",      "name":"Tam Sifa",            "desc":"Canini tamamen doldur",       "cost":250,  "icon":"T"},
    {"id":"t_double",      "name":"Cift Atis",           "desc":"3 mermi birden",              "cost":300,  "icon":"C"},
    {"id":"t_nuke",        "name":"Nuke",                "desc":"Tum dusm 2 hasar",           "cost":400,  "icon":"N"},
    {"id":"t_freeze",      "name":"Dondurma",            "desc":"Dusmanlar 3sn donar",         "cost":350,  "icon":"D"},
    {"id":"t_speed",       "name":"Adren Rushu",         "desc":"30sn +3 hiz",                "cost":200,  "icon":"A"},
    {"id":"t_shield2",     "name":"Gecici Kalkan",       "desc":"10sn kalkan aktif",           "cost":300,  "icon":"K"},
    {"id":"t_megabul",     "name":"Mega Mermi",          "desc":"30sn dev mermi 3x hasar",    "cost":450,  "icon":"M"},
    {"id":"t_vampire",     "name":"Vampir Modu",         "desc":"20sn her isabet +0.5 can",   "cost":380,  "icon":"V"},
    {"id":"t_turret",      "name":"Oto Kule",            "desc":"15sn her 2sn otom atis",     "cost":420,  "icon":"O"},
    {"id":"t_invincible",  "name":"Dokunulmazlik",       "desc":"5sn tum hasara bagisik",      "cost":600,  "icon":"D"},
    {"id":"t_goldmagnet",  "name":"Altin Firtinasi",     "desc":"Tum coinler aninda toplanir", "cost":180,  "icon":"A"},
    {"id":"t_bomb",        "name":"Bomba Yagmuru",       "desc":"Rastgele 5 bomba",           "cost":350,  "icon":"B"},
    {"id":"t_clone",       "name":"Yanilsama",           "desc":"5sn ikiz mermi",              "cost":280,  "icon":"Y"},
    {"id":"t_blackhole",   "name":"Kara Delik",          "desc":"3sn tum dusm cekilir",       "cost":500,  "icon":"K"},
    {"id":"t_laser_beam",  "name":"Lazer Kirisi",        "desc":"Aninda 600px lazer",          "cost":450,  "icon":"L"},
    {"id":"t_time_slow",   "name":"Zaman Yavasla",       "desc":"4sn dusm 50pct yavaslar",    "cost":480,  "icon":"Z"},
    {"id":"t_orbital",     "name":"Orbital Top",         "desc":"10sn etrafinda 3 top",        "cost":520,  "icon":"O"},
    {"id":"t_emp",         "name":"EMP Darbesi",         "desc":"Mermi ve dusm durdurur",      "cost":400,  "icon":"E"},
    {"id":"t_decoy",       "name":"Sahte Tank",          "desc":"8sn dusm aldatan hedef",      "cost":350,  "icon":"S"},
    {"id":"t_rampage",     "name":"Rampage",             "desc":"8sn hiz x2 hasar x2",         "cost":650,  "icon":"R"},
    {"id":"t_repair_drone","name":"Tamir Dronu",         "desc":"5sn 0.5/sn can yeniler",      "cost":300,  "icon":"T"},
    {"id":"t_nuke_rain",   "name":"Nukleer Yagmur",      "desc":"10 bomba rastgele duser",     "cost":700,  "icon":"N"},
    {"id":"t_mirror_shot", "name":"Ayna Atis",           "desc":"10sn ters yonde de gider",   "cost":400,  "icon":"A"},
    {"id":"t_backstab",    "name":"Arkadan Vurus",       "desc":"10sn arkaya da atis",         "cost":320,  "icon":"A"},
    {"id":"t_coin_storm",  "name":"Coin Firtinasi",      "desc":"Aninda 500 bonus puan",       "cost":200,  "icon":"C"},
    {"id":"t_phoenix",     "name":"Feniks Kanatlari",    "desc":"Olunce 1 kez dirilis",        "cost":800,  "icon":"F"},
    {"id":"t_minefield",   "name":"Mayin Tarlasi",       "desc":"Etrafina 8 mayin birakir",    "cost":450,  "icon":"M"},
    {"id":"t_overdrive",   "name":"Overdrive",           "desc":"10sn her sey 2x hizli",       "cost":600,  "icon":"O"},
    {"id":"t_healwave",    "name":"Iyilesme Dalgasi",    "desc":"Aninda +2 can",               "cost":350,  "icon":"I"},
    {"id":"t_bulletstorm", "name":"Mermi Firtinasi",     "desc":"5sn 360 derece mermi",        "cost":550,  "icon":"M"},
    {"id":"t_powercore",   "name":"Guc Cekirdegi",       "desc":"20sn tum hasarlar +2",        "cost":500,  "icon":"G"},
    {"id":"t_goldrain",    "name":"Altin Yagmuru",       "desc":"20 coin aninda spawnar",      "cost":250,  "icon":"A"},
    {"id":"t_shockwave",   "name":"Sismik Dalga",        "desc":"Cevredeki tum dusm iter",     "cost":380,  "icon":"S"},
    {"id":"t_stealth",     "name":"Gorunmezlik",         "desc":"6sn dusmanlar seni gormez",   "cost":480,  "icon":"G"},
]

def is_god_unlocked(perm_levels, all_perm_upgrades):
    for upg in all_perm_upgrades:
        if upg["id"] == "p_invincible_god":
            continue
        if perm_levels.get(upg["id"], 0) < upg.get("max", 1):
            return False
    return True

def load_save(slot):
    path=get_slot_file(slot)
    if os.path.exists(path):
        try:
            with open(path,"r") as f: return json.load(f)
        except: pass
    return {"perm_levels":{},"total_score":0,"games_played":0,"level":1,"score":0,"slot":slot}

def write_save(data,slot):
    try:
        with open(get_slot_file(slot),"w") as f: json.dump(data,f)
    except: pass

def delete_save(slot):
    p=get_slot_file(slot)
    if os.path.exists(p):
        try: os.remove(p)
        except: pass

def slot_exists(slot): return os.path.exists(get_slot_file(slot))

def load_slot_preview(slot):
    if not slot_exists(slot): return None
    d=load_save(slot)
    return {"level":d.get("level",1),"score":d.get("score",0),
            "total_score":d.get("total_score",0),
            "perm_count":sum(d.get("perm_levels",{}).values())}

class SlotSelectScreen:
    NUM_SLOTS=3
    def __init__(self,screen,font,small,big):
        self.screen=screen; self.font=font; self.small=small; self.big=big
        self.confirm_delete=None; self.hovered_slot=None; self.hovered_del=None

    def _slot_rect(self,i):
        total_w=3*250+2*24; sx=(SW-total_w)//2; sy=SH//2-90
        return pygame.Rect(sx+i*274,sy,250,200)

    def _del_rect(self,i):
        r=self._slot_rect(i)
        return pygame.Rect(r.right-32,r.top+6,26,26)

    def run(self):
        clock=pygame.time.Clock()
        while True:
            mx,my=pygame.mouse.get_pos()
            self.hovered_slot=None; self.hovered_del=None
            for i in range(self.NUM_SLOTS):
                if self._slot_rect(i).collidepoint(mx,my): self.hovered_slot=i
                if slot_exists(i+1) and self._del_rect(i).collidepoint(mx,my): self.hovered_del=i
            self._draw(mx,my); clock.tick(FPS)
            for ev in pygame.event.get():
                if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
                if ev.type==pygame.KEYDOWN:
                    if ev.key==pygame.K_ESCAPE: pygame.quit(); sys.exit()
                    if self.confirm_delete is not None:
                        if ev.key==pygame.K_y: delete_save(self.confirm_delete); self.confirm_delete=None
                        elif ev.key==pygame.K_n: self.confirm_delete=None
                if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
                    if self.confirm_delete is not None:
                        yr=pygame.Rect(SW//2-110,SH//2+20,90,36)
                        nr=pygame.Rect(SW//2+20,SH//2+20,90,36)
                        if yr.collidepoint(mx,my): delete_save(self.confirm_delete); self.confirm_delete=None
                        elif nr.collidepoint(mx,my): self.confirm_delete=None
                        continue
                    ok=False
                    for i in range(self.NUM_SLOTS):
                        if slot_exists(i+1) and self._del_rect(i).collidepoint(mx,my):
                            self.confirm_delete=i+1; ok=True; break
                    if ok: continue
                    for i in range(self.NUM_SLOTS):
                        if self._slot_rect(i).collidepoint(mx,my): return i+1

    def _draw(self,mx,my):
        self.screen.fill((8,12,22))
        t=self.big.render("TANK OYUNU v6",True,GOLD)
        self.screen.blit(t,t.get_rect(centerx=SW//2,y=SH//8))
        sub=self.font.render("Kayit Slotu Sec",True,CYAN)
        self.screen.blit(sub,sub.get_rect(centerx=SW//2,y=SH//8+80))
        hint=self.small.render("ESC: Cikis",True,(100,100,100))
        self.screen.blit(hint,hint.get_rect(centerx=SW//2,y=SH//8+110))
        for i in range(self.NUM_SLOTS):
            slot=i+1; rect=self._slot_rect(i); prev=load_slot_preview(slot); exists=prev is not None
            hover=(self.hovered_slot==i and self.confirm_delete is None)
            bg=(20,40,60) if (exists and hover) else (14,28,44) if exists else (28,28,40) if hover else (18,18,30)
            border=CYAN if (exists and hover) else (50,90,130) if exists else (80,80,120) if hover else (45,45,70)
            pygame.draw.rect(self.screen,bg,rect,border_radius=12)
            pygame.draw.rect(self.screen,border,rect,2,border_radius=12)
            self.screen.blit(self.font.render(f"SLOT  {slot}",True,GOLD),(rect.x+12,rect.y+12))
            if exists:
                for li,line in enumerate([f"Seviye : {prev['level']}",f"Skor   : {prev['score']:,}",
                                          f"Toplam : {prev['total_score']:,}",f"Perm.  : {prev['perm_count']} yukseltme"]):
                    self.screen.blit(self.small.render(line,True,WHITE),(rect.x+14,rect.y+52+li*26))
                if hover:
                    ct=self.small.render("Devam Et",True,GREEN)
                    self.screen.blit(ct,ct.get_rect(centerx=rect.centerx,y=rect.bottom-26))
                dr=self._del_rect(i)
                pygame.draw.rect(self.screen,RED if self.hovered_del==i else (160,40,40),dr,border_radius=5)
                xt=self.small.render("X",True,WHITE)
                self.screen.blit(xt,xt.get_rect(center=dr.center))
            else:
                nt=self.font.render("[ Bos ]",True,(100,100,140))
                self.screen.blit(nt,nt.get_rect(center=(rect.centerx,rect.centery-10)))
                if hover:
                    nt2=self.small.render("Yeni Oyun",True,GREEN)
                    self.screen.blit(nt2,nt2.get_rect(centerx=rect.centerx,y=rect.bottom-26))
        if self.confirm_delete is not None:
            ov=pygame.Surface((SW,SH),pygame.SRCALPHA); ov.fill((0,0,0,160)); self.screen.blit(ov,(0,0))
            box=pygame.Rect(SW//2-160,SH//2-60,320,130)
            pygame.draw.rect(self.screen,(30,10,10),box,border_radius=12)
            pygame.draw.rect(self.screen,RED,box,2,border_radius=12)
            t1=self.font.render(f"Slot {self.confirm_delete} silinsin mi?",True,WHITE)
            self.screen.blit(t1,t1.get_rect(centerx=SW//2,y=SH//2-48))
            t2=self.small.render("Bu islemi geri alamazsiniz!",True,ORANGE)
            self.screen.blit(t2,t2.get_rect(centerx=SW//2,y=SH//2-18))
            yr=pygame.Rect(SW//2-110,SH//2+20,90,36); nr=pygame.Rect(SW//2+20,SH//2+20,90,36)
            pygame.draw.rect(self.screen,RED if yr.collidepoint(mx,my) else DRED,yr,border_radius=8)
            self.screen.blit(self.font.render("EVET",True,WHITE),self.font.render("EVET",True,WHITE).get_rect(center=yr.center))
            pygame.draw.rect(self.screen,(50,130,50) if nr.collidepoint(mx,my) else (30,90,30),nr,border_radius=8)
            self.screen.blit(self.font.render("HAYIR",True,WHITE),self.font.render("HAYIR",True,WHITE).get_rect(center=nr.center))
        pygame.draw.circle(self.screen,WHITE,(mx,my),6,2)
        pygame.display.flip()

class MapDecoration:
    def __init__(self,theme):
        self.theme=theme; self.items=[]; self._generate()
    def _generate(self):
        deco=self.theme["deco"]; rng=random.Random(self.theme["name"])
        if deco=="forest":
            for _ in range(20):
                x=rng.randint(0,SW-1); y=rng.randint(0,SH-1); r=rng.randint(8,20)
                self.items.append(("circle",(0,rng.randint(80,150),0),x,y,r))
        elif deco=="desert":
            for _ in range(14):
                x=rng.randint(0,SW-1); y=rng.randint(0,SH-1)
                self.items.append(("cactus",(60,130,40),x,y,rng.randint(12,25)))
        elif deco=="snow":
            for _ in range(25):
                x=rng.randint(0,SW-1); y=rng.randint(0,SH-1); r=rng.randint(4,14)
                self.items.append(("circle",(240,248,255),x,y,r))
        elif deco=="lava":
            for _ in range(12):
                x=rng.randint(0,SW-1); y=rng.randint(0,SH-1); r=rng.randint(14,32)
                self.items.append(("circle",(rng.randint(180,255),rng.randint(40,100),0),x,y,r))
        elif deco=="city":
            for _ in range(10):
                x=rng.randint(0,SW-80); y=rng.randint(0,SH-80)
                w=rng.randint(20,55); h=rng.randint(30,75)
                self.items.append(("rect",(35,35,65),x,y,w,h))
        elif deco=="swamp":
            for _ in range(16):
                x=rng.randint(0,SW-1); y=rng.randint(0,SH-1)
                rx=rng.randint(16,38); ry=rng.randint(8,20)
                self.items.append(("ellipse",(30,80,40),x,y,rx,ry))
        elif deco=="space":
            for _ in range(50):
                x=rng.randint(0,SW-1); y=rng.randint(0,SH-1); r=rng.randint(1,5)
                self.items.append(("circle",WHITE,x,y,r))
        elif deco=="hell":
            for _ in range(18):
                x=rng.randint(0,SW-1); y=rng.randint(0,SH-1); r=rng.randint(10,28)
                self.items.append(("circle",(rng.randint(200,255),rng.randint(0,60),0),x,y,r))
        elif deco=="ice_cave":
            for _ in range(20):
                x=rng.randint(0,SW-1); y=rng.randint(0,SH-1); r=rng.randint(8,22)
                self.items.append(("circle",(rng.randint(100,180),rng.randint(180,255),255),x,y,r))
        elif deco=="toxic":
            for _ in range(18):
                x=rng.randint(0,SW-1); y=rng.randint(0,SH-1); r=rng.randint(10,24)
                self.items.append(("circle",(0,rng.randint(180,255),rng.randint(0,80)),x,y,r))
    def draw(self,surf):
        for item in self.items:
            kind=item[0]; col=item[1]
            if kind=="circle": pygame.draw.circle(surf,col,(item[2],item[3]),item[4])
            elif kind=="rect": pygame.draw.rect(surf,col,(item[2],item[3],item[4],item[5]))
            elif kind=="ellipse":
                rx,ry=item[4],item[5]
                pygame.draw.ellipse(surf,col,(item[2]-rx,item[3]-ry,rx*2,ry*2))
            elif kind=="cactus":
                x,y,h=item[2],item[3],item[4]; col2=item[1]
                pygame.draw.rect(surf,col2,(x-3,y-h,6,h))
                pygame.draw.rect(surf,col2,(x-10,y-h+4,8,4))
                pygame.draw.rect(surf,col2,(x+2,y-h+8,8,4))

def generate_obstacles(level):
    rng=random.Random(level*137+42)
    count=4+min(level//2,14)
    obs=[]
    for _ in range(count):
        w=rng.randint(40,110); h=rng.randint(40,110)
        x=rng.randint(140,SW-w-30); y=rng.randint(30,SH-h-30)
        obs.append((x,y,w,h))
    return obs

class Obstacle(pygame.sprite.Sprite):
    def __init__(self,x,y,w=60,h=60,theme=None):
        super().__init__()
        oc=theme["obs"] if theme else OBSCOL
        ob=theme["obs_brd"] if theme else OBSBRD
        self.image=pygame.Surface((w,h)); self.image.fill(oc)
        pygame.draw.rect(self.image,ob,(0,0,w,h),3)
        self.rect=self.image.get_rect(topleft=(x,y))

class Coin(pygame.sprite.Sprite):
    def __init__(self,x,y,value=50):
        super().__init__()
        self.image=pygame.Surface((12,12),pygame.SRCALPHA)
        pygame.draw.circle(self.image,GOLD,(6,6),6)
        pygame.draw.circle(self.image,YELLOW,(6,6),4)
        self.rect=self.image.get_rect(center=(x,y))
        self.value=value; self.life=300
    def update(self):
        self.life-=1
        if self.life<=0: self.kill()

class Mine(pygame.sprite.Sprite):
    def __init__(self,x,y,owner="player"):
        super().__init__()
        self.image=pygame.Surface((14,14),pygame.SRCALPHA)
        col=RED if owner=="player" else ORANGE
        pygame.draw.circle(self.image,col,(7,7),7)
        pygame.draw.circle(self.image,(0,0,0),(7,7),3)
        self.rect=self.image.get_rect(center=(x,y))
        self.owner=owner; self.life=FPS*15; self.armed=FPS
    def update(self):
        self.life-=1; self.armed=max(self.armed-1,0)
        if self.life<=0: self.kill()

class GodBullet(pygame.sprite.Sprite):
    MAX_GEN=3
    def __init__(self,x,y,angle_deg,speed=15,generation=0,size_mult=1.0):
        super().__init__()
        self.generation=generation; self.size_mult=max(size_mult,0.35)
        sz=max(int(30*self.size_mult),10); self.sz=sz
        self.image=pygame.Surface((sz,sz),pygame.SRCALPHA)
        hue=(generation*80+pygame.time.get_ticks()//10)%360
        col=pygame.Color(0); col.hsva=(hue,100,100,100)
        pygame.draw.circle(self.image,col,(sz//2,sz//2),sz//2)
        pygame.draw.circle(self.image,WHITE,(sz//2,sz//2),sz//4,2)
        self.rect=self.image.get_rect(center=(x,y))
        rad=math.radians(angle_deg)
        self.vx=math.sin(rad)*speed; self.vy=-math.cos(rad)*speed
        self.fx=float(x); self.fy=float(y)
        self.damage=max(6-generation,2); self.speed=speed
        self.children_spawned=False
    def update(self,obstacles=None,spawn_cb=None):
        self.fx+=self.vx; self.fy+=self.vy
        self.rect.center=(int(self.fx),int(self.fy))
        bounced=False
        if self.fx<=self.sz//2:    self.vx=abs(self.vx);  bounced=True
        if self.fx>=SW-self.sz//2: self.vx=-abs(self.vx); bounced=True
        if self.fy<=self.sz//2:    self.vy=abs(self.vy);  bounced=True
        if self.fy>=SH-self.sz//2: self.vy=-abs(self.vy); bounced=True
        if obstacles:
            for obs in pygame.sprite.spritecollide(self,obstacles,False):
                dx=abs(self.rect.centerx-obs.rect.centerx)/max(obs.rect.width,1)
                dy=abs(self.rect.centery-obs.rect.centery)/max(obs.rect.height,1)
                if dx>dy: self.vx=-self.vx
                else:     self.vy=-self.vy
                bounced=True
        if bounced and not self.children_spawned and self.generation<self.MAX_GEN:
            self.children_spawned=True
            if spawn_cb:
                cur_a=math.degrees(math.atan2(self.vx,-self.vy))
                for da in(70,-70):
                    spawn_cb(int(self.fx),int(self.fy),cur_a+da,self.speed*0.88,self.generation+1,self.size_mult*0.72)

class Bullet(pygame.sprite.Sprite):
    def __init__(self,x,y,angle_deg,color=YELLOW,speed=12,damage=1,
                 ricochet=False,piercing=False,explosive=False,mega=False,ghost=False):
        super().__init__()
        sz=BULLET_SZ*(2 if mega else 1)
        self.image=pygame.Surface((sz,sz),pygame.SRCALPHA)
        pygame.draw.circle(self.image,color,(sz//2,sz//2),sz//2)
        self.rect=self.image.get_rect(center=(x,y))
        rad=math.radians(angle_deg)
        self.vx=math.sin(rad)*speed; self.vy=-math.cos(rad)*speed
        self.fx=float(x); self.fy=float(y)
        self.damage=damage; self.ricochet=ricochet; self.bounces=2
        self.piercing=piercing; self.explosive=explosive; self.mega=mega
        self.ghost=ghost; self.pierce_hits=0
    def update(self,obstacles=None):
        self.fx+=self.vx; self.fy+=self.vy
        self.rect.center=(int(self.fx),int(self.fy))
        if self.ricochet and self.bounces>0:
            if self.fx<=0 or self.fx>=SW: self.vx=-self.vx; self.bounces-=1
            if self.fy<=0 or self.fy>=SH: self.vy=-self.vy; self.bounces-=1
        else:
            if not pygame.Rect(0,0,SW,SH).colliderect(self.rect): self.kill(); return
        if obstacles and not self.ghost:
            for obs in pygame.sprite.spritecollide(self,obstacles,False):
                if self.ricochet and self.bounces>0:
                    dx=abs(self.rect.centerx-obs.rect.centerx)/max(obs.rect.width,1)
                    dy=abs(self.rect.centery-obs.rect.centery)/max(obs.rect.height,1)
                    if dx>dy: self.vx=-self.vx
                    else:     self.vy=-self.vy
                    self.bounces-=1
                else: self.kill(); return

def draw_tank_surface(body_col,turret_col,barrel_col,sz=TANK_SZ,barrels=1):
    surf=pygame.Surface((sz,sz),pygame.SRCALPHA); hw=sz//2
    dark=tuple(max(c-45,0) for c in body_col)
    pygame.draw.rect(surf,body_col,(4,2,sz-8,sz-4),border_radius=5)
    pygame.draw.rect(surf,dark,(0,2,5,sz-4))
    pygame.draw.rect(surf,dark,(sz-5,2,5,sz-4))
    pygame.draw.circle(surf,turret_col,(hw,hw),sz//5+2)
    bw,bh=4,sz//2-2
    if barrels==1: pygame.draw.rect(surf,barrel_col,(hw-bw//2,0,bw,bh))
    else:
        pygame.draw.rect(surf,barrel_col,(hw-bw-2,0,bw,bh))
        pygame.draw.rect(surf,barrel_col,(hw+2,0,bw,bh))
    return surf

def rot_surface(base,angle,center):
    img=pygame.transform.rotate(base,-angle); rect=img.get_rect(center=center); return img,rect

def angle_to(fx,fy,tx,ty):
    return math.degrees(math.atan2(tx-fx,-(ty-fy)))

class PlayerTank(pygame.sprite.Sprite):
    def __init__(self,x,y,save_data):
        super().__init__()
        pl=save_data.get("perm_levels",{})
        self.speed=4+pl.get("p_speed",0)*0.8
        self.max_health=3+pl.get("p_maxhp",0)
        self.health=float(self.max_health)
        self.shoot_delay=20-pl.get("p_cooldown",0)*3
        self.bullet_speed=12+pl.get("p_bspeed",0)*3
        self.lifesteal=pl.get("p_lifesteal",0)*0.3
        self.has_shield=pl.get("p_shield",0)>0
        self.has_magnet=pl.get("p_magnet",0)>0
        self.ricochet=pl.get("p_ricochet",0)>0
        self.spread=pl.get("p_spread",0)>0
        self.regen_rate=pl.get("p_regen",0)*0.5
        self.armor_pct=pl.get("p_armor",0)*0.13
        self.piercing=pl.get("p_pierce",0)>0
        self.explosive=pl.get("p_explosive",0)>0
        self.extra_shots=pl.get("p_multishot",0)
        self.gold_boost=1.0+pl.get("p_goldboost",0)*0.25
        self.reflect_pct=pl.get("p_reflect",0)*0.10
        self.has_dash=pl.get("p_dash",0)>0
        self.aura_dmg=pl.get("p_aura",0)*0.5
        self.crit_chance=pl.get("p_critchance",0)*0.10
        self.homing=pl.get("p_homing",0)>0
        self.chain=pl.get("p_chain",0)>0
        self.fortress=pl.get("p_fortress",0)>0
        self.berserker=pl.get("p_berserker",0)
        self.phantom=pl.get("p_phantom",0)>0
        self.overclock=pl.get("p_overclock",0)>0
        self.thorns=pl.get("p_thorns",0)*0.07
        self.timemaster=pl.get("p_timemaster",0)*0.15
        self.ghost_bullet=pl.get("p_ghostbullet",0)>0
        self.supershield=pl.get("p_supershield",0)>0
        self.supershield_hp=2 if self.supershield else 0
        self.doubledmg=pl.get("p_doubledmg",0)
        self.coinmagnet2=pl.get("p_coinmagnet2",0)
        self.speedaura=pl.get("p_speedaura",0)
        self.bulletwall=pl.get("p_bulletwall",0)>0
        self.bulletwall_cd=0; self.bulletwall_active=0
        self.healshot=pl.get("p_healshot",0); self.healshot_cnt=0
        self.shadowstep=pl.get("p_shadowstep",0)>0; self.shadowstep_cd=0
        self.god_mode=pl.get("p_invincible_god",0)>0
        self.double_bullet=False; self.freeze_timer=0; self.speed_boost=0
        self.shield_cd=0; self.shield_active=False; self.regen_timer=0
        self.angle=0; self.shoot_cd=0
        self.bullets=pygame.sprite.Group()
        self.god_bullets=pygame.sprite.Group()
        self.god_shoot_cd=0
        self.dash_cd=0; self.dash_dur=0; self.dash_vx=0; self.dash_vy=0
        self.mega_timer=0; self.vampire_timer=0
        self.turret_timer=0; self.turret_cd=0
        self.invincible_timer=0; self.clone_timer=0
        self.overclock_timer=0; self.overclock_cd=0
        self.blackhole_timer=0; self.time_slow_timer=0
        self.orbital_timer=0; self.orbital_angle=0
        self.orbital_bullets=pygame.sprite.Group()
        self.rampage_timer=0; self.mirror_timer=0; self.backstab_timer=0
        self.repair_drone_timer=0; self.decoy_pos=None; self.decoy_timer=0
        self.phoenix=False; self.overdrive_timer=0
        self.bulletstorm_timer=0; self.bulletstorm_cd=0
        self.powercore_timer=0; self.stealth_timer=0
        self.shockwave_pending=False
        self.moving=False; self.aura_timer=0
        self._build_image()
        self.rect=self._base.get_rect(center=(x,y))
        self.fx,self.fy=float(x),float(y)

    def _build_image(self):
        barrels=2 if (self.double_bullet or self.spread or self.god_mode) else 1
        col=GOLD if self.god_mode else GREEN
        tc=(200,180,0) if self.god_mode else DGREEN
        bc=(150,130,0) if self.god_mode else (0,100,0)
        self._base=draw_tank_surface(col,tc,bc,TANK_SZ,barrels)
        self.image=self._base.copy()

    def _rotate(self):
        self.image,self.rect=rot_surface(self._base,self.angle,(int(self.fx),int(self.fy)))

    def _move(self,obstacles):
        keys=pygame.key.get_pressed()
        spd=self.speed+(3 if self.speed_boost>0 else 0)+(self.speedaura*1.0)
        if self.rampage_timer>0: spd*=2
        if self.overdrive_timer>0: spd*=2
        if self.berserker>0:
            ratio=self.health/max(self.max_health,1)
            spd+=self.berserker*0.5*(1-ratio)
        if self.dash_dur>0:
            self.fx+=self.dash_vx; self.fy+=self.dash_vy; self.dash_dur-=1
            self.rect.center=(int(self.fx),int(self.fy))
            self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
            self.fx,self.fy=float(self.rect.centerx),float(self.rect.centery); return
        dx=dy=0
        if keys[pygame.K_w] or keys[pygame.K_UP]:   dy=-spd
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy=spd
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx=-spd
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx=spd
        if dx and dy: dx*=0.707; dy*=0.707
        self.moving=(dx!=0 or dy!=0)
        if self.has_dash and self.dash_cd<=0 and keys[pygame.K_LSHIFT] and (dx or dy):
            dist=math.hypot(dx,dy)
            self.dash_vx=(dx/dist)*22; self.dash_vy=(dy/dist)*22
            self.dash_dur=8; self.dash_cd=FPS*3
        self.fx+=dx; self.rect.centerx=int(self.fx)
        self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
        if not self.phantom:
            for o in pygame.sprite.spritecollide(self,obstacles,False):
                if dx>0: self.rect.right=o.rect.left
                elif dx<0: self.rect.left=o.rect.right
        self.fx=float(self.rect.centerx)
        self.fy+=dy; self.rect.centery=int(self.fy)
        self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
        if not self.phantom:
            for o in pygame.sprite.spritecollide(self,obstacles,False):
                if dy>0: self.rect.bottom=o.rect.top
                elif dy<0: self.rect.top=o.rect.bottom
        self.fy=float(self.rect.centery)

    def update(self,obstacles,mouse_pos):
        self.angle=angle_to(self.fx,self.fy,*mouse_pos)
        self._rotate(); self._move(obstacles)
        for attr in ['shoot_cd','speed_boost','freeze_timer','dash_cd','mega_timer',
                     'vampire_timer','invincible_timer','clone_timer','blackhole_timer',
                     'time_slow_timer','orbital_timer','rampage_timer','mirror_timer',
                     'backstab_timer','repair_drone_timer','decoy_timer','overdrive_timer',
                     'bulletstorm_timer','powercore_timer','stealth_timer','shadowstep_cd']:
            v=getattr(self,attr,0)
            if v>0: setattr(self,attr,v-1)
        if self.turret_timer>0:
            self.turret_timer-=1; self.turret_cd-=1
            if self.turret_cd<=0:
                self.turret_cd=FPS*2
                self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,ORANGE,self.bullet_speed))
        if self.bulletstorm_timer>0:
            self.bulletstorm_cd-=1
            if self.bulletstorm_cd<=0:
                self.bulletstorm_cd=4
                for i in range(12):
                    self.bullets.add(Bullet(int(self.fx),int(self.fy),i*30,CYAN,self.bullet_speed,1,False,False,False,False,self.ghost_bullet))
        if self.overclock:
            self.overclock_cd+=1
            if self.overclock_cd>=FPS*20: self.overclock_cd=0; self.overclock_timer=FPS*5
            if self.overclock_timer>0: self.overclock_timer-=1
        if self.repair_drone_timer>0:
            self.health=min(self.health+0.05,self.max_health)
        if self.orbital_timer>0:
            self.orbital_angle=(self.orbital_angle+3)%360
            self.orbital_bullets.empty()
            for i in range(3):
                a=math.radians(self.orbital_angle+i*120)
                ox=int(self.fx+math.cos(a)*60); oy=int(self.fy+math.sin(a)*60)
                b=Bullet(ox,oy,self.orbital_angle+i*120,CYAN,0,1)
                b.rect.center=(ox,oy); b.vx=0; b.vy=0
                self.orbital_bullets.add(b)
        else: self.orbital_bullets.empty()
        if self.has_shield and not self.shield_active:
            self.shield_cd+=1
            if self.shield_cd>=FPS*15: self.shield_active=True; self.shield_cd=0
        if self.bulletwall:
            self.bulletwall_cd+=1
            if self.bulletwall_cd>=FPS*30: self.bulletwall_cd=0; self.bulletwall_active=FPS
            if self.bulletwall_active>0: self.bulletwall_active-=1
        if self.regen_rate>0:
            self.regen_timer+=1
            if self.regen_timer>=FPS*8: self.regen_timer=0; self.health=min(self.health+self.regen_rate,self.max_health)
        if self.god_mode:
            self.god_shoot_cd-=1
            if self.god_shoot_cd<=0: self.god_shoot_cd=3; self._god_shoot()
        self.bullets.update(obstacles)
        self.god_bullets.update(obstacles,self._spawn_god_bullet)

    def _spawn_god_bullet(self,x,y,angle,speed,gen,sm):
        if gen<=GodBullet.MAX_GEN: self.god_bullets.add(GodBullet(x,y,angle,speed,gen,sm))

    def _god_shoot(self):
        for i in range(12):
            self.god_bullets.add(GodBullet(int(self.fx),int(self.fy),self.angle+i*30,15,0,1.0))

    def shoot(self):
        if self.shoot_cd>0: return
        delay=self.shoot_delay
        if self.overclock_timer>0: delay=max(delay//2,2)
        if self.rampage_timer>0:   delay=max(delay//2,2)
        if self.overdrive_timer>0: delay=max(delay//3,2)
        self.shoot_cd=max(delay,3)
        cx,cy=int(self.fx),int(self.fy)
        ric=self.ricochet; pie=self.piercing; exp=self.explosive
        mega=self.mega_timer>0; ghost=self.ghost_bullet
        dmg=(3 if mega else 1)+self.doubledmg
        if self.powercore_timer>0: dmg+=2
        if self.rampage_timer>0:   dmg*=2
        if self.overdrive_timer>0: dmg*=2
        if self.crit_chance>0 and random.random()<self.crit_chance: dmg*=2
        spd=self.bullet_speed*(1+self.timemaster)
        col=(255,80,0) if mega else YELLOW
        def mk(a): return Bullet(cx,cy,a,col,spd,dmg,ric,pie,exp,mega,ghost)
        angles=[self.angle]+[self.angle+i*15*s for i in range(1,self.extra_shots+1) for s in(1,-1)]
        shots=[]
        if self.spread:
            for da in(-20,-10,0,10,20):
                for a in angles: shots.append(mk(a+da))
        elif self.double_bullet:
            for da in(-10,0,10):
                for a in angles: shots.append(mk(a+da))
        else:
            for a in angles: shots.append(mk(a))
        if self.mirror_timer>0:
            for a in angles: shots.append(mk(a+180))
        if self.backstab_timer>0:
            for da in(-15,0,15): shots.append(mk(self.angle+180+da))
        if self.clone_timer>0:
            for a in angles: shots.append(mk(a+180))
        for b in shots: self.bullets.add(b)
        if self.healshot>0:
            self.healshot_cnt+=1
            if self.healshot_cnt>=10:
                self.healshot_cnt=0; self.health=min(self.health+0.5*self.healshot,self.max_health)

    def take_damage(self,amt=1):
        if self.invincible_timer>0 or self.god_mode or self.stealth_timer>0: return False
        if self.bulletwall_active>0: return False
        if self.has_shield and self.shield_active:
            if self.supershield:
                self.supershield_hp-=1
                if self.supershield_hp<=0: self.shield_active=False; self.supershield_hp=2
            else: self.shield_active=False
            return False
        if self.shadowstep and self.shadowstep_cd<=0:
            self.shadowstep_cd=FPS*5; self.invincible_timer=FPS; return False
        real=amt*(1.0-min(self.armor_pct,0.8))
        if self.fortress and not self.moving: real*=0.7
        self.health-=real
        return self.health<=0

    def on_kill(self):
        if self.lifesteal>0: self.health=min(self.health+self.lifesteal,self.max_health)
        if self.vampire_timer>0: self.health=min(self.health+0.5,self.max_health)

class EnemyBase(pygame.sprite.Sprite):
    COLOR=(215,35,35); TCOLOR=(140,0,0); BCOL=(110,0,0); SZ=TANK_SZ
    def __init__(self,x,y,player,speed=2.0,shoot_rate=0.012,hp=1):
        super().__init__()
        self._base=draw_tank_surface(self.COLOR,self.TCOLOR,self.BCOL,self.SZ)
        self.image=self._base.copy(); self.rect=self._base.get_rect(center=(x,y))
        self.fx,self.fy=float(x),float(y)
        self.player=player; self.speed=speed; self._orig_spd=speed; self.shoot_rate=shoot_rate
        self.hp=self.max_hp=hp; self.angle=0
        self.bullets=pygame.sprite.Group(); self.frozen=0
    def _rotate(self): self.image,self.rect=rot_surface(self._base,self.angle,(int(self.fx),int(self.fy)))
    def _move_to_player(self,obstacles):
        dx=self.player.fx-self.fx; dy=self.player.fy-self.fy; dist=math.hypot(dx,dy)
        self.angle=angle_to(self.fx,self.fy,self.player.fx,self.player.fy); self._rotate()
        if dist>1:
            nx,ny=dx/dist,dy/dist
            self.fx+=nx*self.speed; self.rect.centerx=int(self.fx)
            self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
            for o in pygame.sprite.spritecollide(self,obstacles,False):
                if nx>0: self.rect.right=o.rect.left
                else: self.rect.left=o.rect.right
            self.fx=float(self.rect.centerx)
            self.fy+=ny*self.speed; self.rect.centery=int(self.fy)
            self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
            for o in pygame.sprite.spritecollide(self,obstacles,False):
                if ny>0: self.rect.bottom=o.rect.top
                else: self.rect.top=o.rect.bottom
            self.fy=float(self.rect.centery)
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self._move_to_player(obstacles)
        if random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,RED,7))
        self.bullets.update(obstacles)

class EnemyTank(EnemyBase): pass

class HeavyTank(EnemyBase):
    COLOR=(160,60,0); TCOLOR=(200,90,0); BCOL=(100,40,0); SZ=TANK_SZ+8
    def __init__(self,x,y,player,speed=1.2,shoot_rate=0.008,hp=4):
        super().__init__(x,y,player,speed,shoot_rate,hp)
        self._base=draw_tank_surface(self.COLOR,self.TCOLOR,self.BCOL,self.SZ,2)
        self.image=self._base.copy(); self.rect=self._base.get_rect(center=(x,y))
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self._move_to_player(obstacles)
        if random.random()<self.shoot_rate:
            for da in(-12,12): self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle+da,ORANGE,6,2))
        self.bullets.update(obstacles)

class StealthTank(EnemyBase):
    COLOR=(80,0,120); TCOLOR=(120,0,180); BCOL=(50,0,80)
    def __init__(self,x,y,player,speed=3.5,shoot_rate=0.014,hp=2):
        super().__init__(x,y,player,speed,shoot_rate,hp)
        self._base_vis=draw_tank_surface(self.COLOR,self.TCOLOR,self.BCOL)
        self._base_inv=draw_tank_surface(self.COLOR,self.TCOLOR,self.BCOL)
        self._base_inv.set_alpha(55); self.visible=True; self.stimer=0; self.speriod=FPS*4
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self.stimer+=1
        if self.stimer>=self.speriod: self.stimer=0; self.visible=not self.visible
        self._move_to_player(obstacles)
        base=self._base_vis if self.visible else self._base_inv
        self.image,self.rect=rot_surface(base,self.angle,(int(self.fx),int(self.fy)))
        if self.visible and random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,PURPLE,9,1))
        self.bullets.update(obstacles)

class SuicideDrone(EnemyBase):
    def __init__(self,x,y,player,speed=5.0,shoot_rate=0,hp=1):
        super().__init__(x,y,player,speed,shoot_rate,hp)
        sz=20; self._base=pygame.Surface((sz,sz),pygame.SRCALPHA)
        pygame.draw.polygon(self._base,(220,50,50),[(sz//2,0),(sz,sz),(sz//2,sz*3//4),(0,sz)])
        self.image=self._base.copy(); self.rect=self._base.get_rect(center=(x,y))
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; return
        self._move_to_player(obstacles)

class TurretEnemy(EnemyBase):
    COLOR=(80,80,80); TCOLOR=(120,120,120); BCOL=(50,50,50)
    def __init__(self,x,y,player,speed=0,shoot_rate=0.04,hp=3):
        super().__init__(x,y,player,0,shoot_rate,hp)
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self.angle=angle_to(self.fx,self.fy,self.player.fx,self.player.fy); self._rotate()
        if random.random()<self.shoot_rate:
            for da in(-8,0,8): self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle+da,(180,180,0),10,1))
        self.bullets.update(obstacles)

class SplitterTank(EnemyBase):
    COLOR=(0,150,100); TCOLOR=(0,200,140); BCOL=(0,100,70)
    def __init__(self,x,y,player,speed=2.2,shoot_rate=0.010,hp=5,is_child=False):
        super().__init__(x,y,player,speed,shoot_rate,1 if is_child else hp)
        self.is_child=is_child; self.children=[]
        sz=18 if is_child else TANK_SZ
        self._base=draw_tank_surface(self.COLOR,self.TCOLOR,self.BCOL,sz)
        self.image=self._base.copy(); self.rect=self._base.get_rect(center=(x,y))
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self._move_to_player(obstacles)
        if random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,(0,220,140),8,1))
        self.bullets.update(obstacles)
    def on_death(self):
        if not self.is_child:
            for da in(-90,90):
                self.children.append(SplitterTank(int(self.fx)+random.randint(-15,15),
                    int(self.fy)+random.randint(-15,15),self.player,self.speed*1.3,self.shoot_rate*1.5,1,True))

class ShieldedEnemy(EnemyBase):
    COLOR=(0,80,160); TCOLOR=(0,120,220); BCOL=(0,60,120)
    def __init__(self,x,y,player,speed=1.8,shoot_rate=0.010,hp=3):
        super().__init__(x,y,player,speed,shoot_rate,hp); self.shield_hp=3
    def take_hit(self):
        if self.shield_hp>0: self.shield_hp-=1; return False
        self.hp-=1; return self.hp<=0
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self._move_to_player(obstacles)
        if random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,CYAN,8,1))
        self.bullets.update(obstacles)

class RegeneratorEnemy(EnemyBase):
    COLOR=(0,160,80); TCOLOR=(0,220,100); BCOL=(0,100,50)
    def __init__(self,x,y,player,speed=1.6,shoot_rate=0.009,hp=6):
        super().__init__(x,y,player,speed,shoot_rate,hp); self.regen_timer=0
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self.regen_timer+=1
        if self.regen_timer>=FPS*3: self.regen_timer=0; self.hp=min(self.hp+1,self.max_hp)
        self._move_to_player(obstacles)
        if random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,(0,220,100),8,1))
        self.bullets.update(obstacles)

class BomberEnemy(EnemyBase):
    COLOR=(180,100,0); TCOLOR=(220,140,0); BCOL=(130,70,0)
    def __init__(self,x,y,player,speed=1.9,shoot_rate=0.006,hp=3):
        super().__init__(x,y,player,speed,shoot_rate,hp); self.bomb_cd=FPS*4
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self._move_to_player(obstacles)
        self.bomb_cd-=1
        if self.bomb_cd<=0:
            self.bomb_cd=FPS*4
            for a in range(0,360,60): self.bullets.add(Bullet(int(self.fx),int(self.fy),a,ORANGE,8,2))
        if random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,RED,7,1))
        self.bullets.update(obstacles)

class TeleportEnemy(EnemyBase):
    COLOR=(100,0,180); TCOLOR=(150,0,255); BCOL=(70,0,130)
    def __init__(self,x,y,player,speed=2.5,shoot_rate=0.012,hp=3):
        super().__init__(x,y,player,speed,shoot_rate,hp); self.tp_cd=FPS*4
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self.tp_cd-=1
        if self.tp_cd<=0:
            self.tp_cd=FPS*4; ang=random.uniform(0,360); r=random.randint(120,200)
            rad=math.radians(ang)
            self.fx=max(30,min(SW-30,self.player.fx+math.cos(rad)*r))
            self.fy=max(30,min(SH-30,self.player.fy+math.sin(rad)*r))
            self.rect.center=(int(self.fx),int(self.fy))
        self._move_to_player(obstacles)
        if random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,PURPLE,9,1))
        self.bullets.update(obstacles)

class MirrorEnemy(EnemyBase):
    COLOR=(180,180,220); TCOLOR=(220,220,255); BCOL=(130,130,180)
    def __init__(self,x,y,player,speed=2.0,shoot_rate=0.008,hp=4):
        super().__init__(x,y,player,speed,shoot_rate,hp)
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self._move_to_player(obstacles)
        if random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,(200,200,255),9,1))
        self.bullets.update(obstacles)

class SwarmEnemy(EnemyBase):
    COLOR=(255,80,0); TCOLOR=(255,120,0); BCOL=(200,50,0)
    def __init__(self,x,y,player,speed=5.0,shoot_rate=0.005,hp=1):
        super().__init__(x,y,player,speed,shoot_rate,hp)
        self._base=draw_tank_surface(self.COLOR,self.TCOLOR,self.BCOL,20)
        self.image=self._base.copy(); self.rect=self._base.get_rect(center=(x,y))
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self._move_to_player(obstacles)
        if random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,(255,100,0),11,1))
        self.bullets.update(obstacles)

class ArmoredEnemy(EnemyBase):
    COLOR=(60,60,100); TCOLOR=(90,90,150); BCOL=(40,40,80)
    def __init__(self,x,y,player,speed=1.5,shoot_rate=0.010,hp=8):
        super().__init__(x,y,player,speed,shoot_rate,hp)
    def take_hit(self,dmg):
        self.hp-=max(1,dmg//2); return self.hp<=0
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self._move_to_player(obstacles)
        if random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,SILVER,8,2))
        self.bullets.update(obstacles)

class HealerEnemy(EnemyBase):
    COLOR=(0,200,120); TCOLOR=(0,255,150); BCOL=(0,140,80)
    def __init__(self,x,y,player,speed=1.3,shoot_rate=0.006,hp=5):
        super().__init__(x,y,player,speed,shoot_rate,hp); self.heal_timer=0; self.heal_range=120
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self.heal_timer+=1
        self._move_to_player(obstacles)
        if random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,(0,220,120),7,1))
        self.bullets.update(obstacles)
    def heal_nearby(self,all_enemies):
        if self.heal_timer>=FPS*3:
            self.heal_timer=0
            for e in all_enemies:
                if e is not self and math.hypot(e.fx-self.fx,e.fy-self.fy)<self.heal_range:
                    e.hp=min(e.hp+1,e.max_hp)

class GhostEnemy(EnemyBase):
    COLOR=(200,200,240); TCOLOR=(230,230,255); BCOL=(160,160,200)
    def __init__(self,x,y,player,speed=3.0,shoot_rate=0.012,hp=2):
        super().__init__(x,y,player,speed,shoot_rate,hp)
        self.inv_timer=0; self.inv_period=FPS*3
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self.inv_timer=(self.inv_timer+1)%self.inv_period
        is_inv=self.inv_timer>self.inv_period//2
        self._base.set_alpha(40 if is_inv else 200)
        dx=self.player.fx-self.fx; dy=self.player.fy-self.fy; dist=math.hypot(dx,dy)
        self.angle=angle_to(self.fx,self.fy,self.player.fx,self.player.fy); self._rotate()
        if dist>1:
            nx,ny=dx/dist,dy/dist
            self.fx+=nx*self.speed; self.fy+=ny*self.speed
            self.rect.center=(int(self.fx),int(self.fy))
            self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
            self.fx,self.fy=float(self.rect.centerx),float(self.rect.centery)
        if not is_inv and random.random()<self.shoot_rate:
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,(200,200,255),9,1))
        self.bullets.update(obstacles)

def make_enemies(level,player):
    enemies=[]; base_count=2+level; spd=1.8+level*0.22; sr=0.007+level*0.003; hp=1+level//3
    for _ in range(base_count):
        ex=random.randint(SW-240,SW-60); ey=random.randint(50,SH-50); r=random.random()
        if   level>=16 and r<0.10: enemies.append(HealerEnemy(ex,ey,player,spd*0.8,sr,hp+2))
        elif level>=15 and r<0.18: enemies.append(ArmoredEnemy(ex,ey,player,spd*0.7,sr,hp+5))
        elif level>=14 and r<0.26: enemies.append(SwarmEnemy(ex,ey,player,5.0+level*0.1,sr*0.5,1))
        elif level>=13 and r<0.33: enemies.append(GhostEnemy(ex,ey,player,spd*1.1,sr,hp+1))
        elif level>=12 and r<0.40: enemies.append(MirrorEnemy(ex,ey,player,spd,sr,hp+2))
        elif level>=11 and r<0.47: enemies.append(TeleportEnemy(ex,ey,player,spd,sr,hp+1))
        elif level>=10 and r<0.54: enemies.append(BomberEnemy(ex,ey,player,spd*0.9,sr,hp+1))
        elif level>=9  and r<0.60: enemies.append(SplitterTank(ex,ey,player,spd,sr,hp+2))
        elif level>=8  and r<0.66: enemies.append(TurretEnemy(ex,ey,player,0,0.03+level*0.002,hp))
        elif level>=7  and r<0.72: enemies.append(RegeneratorEnemy(ex,ey,player,spd*0.9,sr,hp+3))
        elif level>=6  and r<0.78: enemies.append(SuicideDrone(ex,ey,player,4.0+level*0.2))
        elif level>=5  and r<0.84: enemies.append(ShieldedEnemy(ex,ey,player,spd,sr,hp+1))
        elif level>=4  and r<0.88: enemies.append(StealthTank(ex,ey,player,spd*1.2,sr,hp))
        elif level>=3  and r<0.93: enemies.append(HeavyTank(ex,ey,player,spd*0.7,sr*0.8,hp+2))
        else:                       enemies.append(EnemyTank(ex,ey,player,spd,sr,hp))
    return enemies

class BaseBoss(pygame.sprite.Sprite):
    NAME="BOSS"; COLOR=PURPLE; TCOLOR=MAGENTA; BCOL=(80,0,120); SZ=BOSS_SZ
    def __init__(self,x,y,player,level):
        super().__init__()
        scale=1+level*0.08
        self.hp=self.max_hp=int((15+level*5)*scale)
        self.speed=min(1.2+level*0.15,4.5)
        self.shoot_rate=min(0.03+level*0.005,0.12)
        self.player=player; self.angle=0
        self.bullets=pygame.sprite.Group(); self.frozen=0
        self.fx,self.fy=float(x),float(y)
        self._base=draw_tank_surface(self.COLOR,self.TCOLOR,self.BCOL,self.SZ)
        self.image,self.rect=rot_surface(self._base,0,(x,y))
        self._phase2=False; self._phase3=False
    def _rotate(self): self.image,self.rect=rot_surface(self._base,self.angle,(int(self.fx),int(self.fy)))
    def _move_towards(self,obstacles):
        dx=self.player.fx-self.fx; dy=self.player.fy-self.fy; dist=math.hypot(dx,dy)
        self.angle=angle_to(self.fx,self.fy,self.player.fx,self.player.fy); self._rotate()
        if dist>2:
            nx,ny=dx/dist,dy/dist
            self.fx+=nx*self.speed; self.rect.centerx=int(self.fx)
            self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
            for o in pygame.sprite.spritecollide(self,obstacles,False):
                if nx>0: self.rect.right=o.rect.left
                else: self.rect.left=o.rect.right
            self.fx=float(self.rect.centerx)
            self.fy+=ny*self.speed; self.rect.centery=int(self.fy)
            self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
            for o in pygame.sprite.spritecollide(self,obstacles,False):
                if ny>0: self.rect.bottom=o.rect.top
                else: self.rect.top=o.rect.bottom
            self.fy=float(self.rect.centery)
    def check_phases(self):
        if not self._phase2 and self.hp<self.max_hp*0.6:
            self._phase2=True; self.shoot_rate=min(self.shoot_rate*2,0.25); self.speed=min(self.speed*1.4,6)
        if not self._phase3 and self.hp<self.max_hp*0.25:
            self._phase3=True; self.shoot_rate=min(self.shoot_rate*1.5,0.35); self.speed=min(self.speed*1.2,7)
    def update(self,obstacles):
        if self.frozen>0: self.frozen-=1; self.bullets.update(obstacles); return
        self.check_phases(); self._ai(obstacles); self.bullets.update(obstacles)
    def _ai(self,obstacles):
        self._move_towards(obstacles)
        if random.random()<self.shoot_rate: self._shoot_pattern()
    def _shoot_pattern(self):
        self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,self.COLOR,8,2))

class TankerBoss(BaseBoss):
    NAME="TANKER"; COLOR=(180,60,0); TCOLOR=(220,90,0); BCOL=(120,40,0)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((25+level*7)*(1+level*0.06)); self.speed=max(self.speed*0.6,0.8)
    def _shoot_pattern(self):
        step=30 if self._phase2 else 45
        for a in range(0,360,step): self.bullets.add(Bullet(int(self.fx),int(self.fy),a,ORANGE,6,1))

class SniperBoss(BaseBoss):
    NAME="SNIPER"; COLOR=(40,100,200); TCOLOR=(60,140,255); BCOL=(20,60,140)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((10+level*3)*(1+level*0.05))
        self.speed=min(self.speed*1.5,5.5); self.shoot_rate=min(self.shoot_rate*1.8,0.15); self.stimer=0
    def _ai(self,obstacles):
        dx=self.player.fx-self.fx; dy=self.player.fy-self.fy; dist=math.hypot(dx,dy)
        self.angle=angle_to(self.fx,self.fy,self.player.fx,self.player.fy); self._rotate()
        td=220
        if dist>td+20: nx,ny=dx/dist,dy/dist; ms=self.speed
        elif dist<td-20: nx,ny=-dx/dist,-dy/dist; ms=self.speed
        else:
            self.stimer+=1; perp=self.angle+90+(180 if (self.stimer//90)%2 else 0)
            rad=math.radians(perp); nx,ny=math.sin(rad),-math.cos(rad); ms=self.speed*0.7
        self.fx+=nx*ms; self.fy+=ny*ms; self.rect.center=(int(self.fx),int(self.fy))
        self.rect.clamp_ip(pygame.Rect(0,0,SW,SH)); self.fx,self.fy=float(self.rect.centerx),float(self.rect.centery)
        if random.random()<self.shoot_rate: self._shoot_pattern()
    def _shoot_pattern(self):
        cnt=5 if self._phase2 else 3
        for da in range(-(cnt//2)*5,(cnt//2+1)*5,5):
            self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle+da,CYAN,14,1))

class CrazyBoss(BaseBoss):
    NAME="CILGIN"; COLOR=(160,0,160); TCOLOR=(220,60,220); BCOL=(100,0,100)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level); self.spin=0; self.spin_speed=4+level*0.5
        self.shoot_rate=min(self.shoot_rate*1.3,0.18)
    def _ai(self,obstacles):
        self.spin=(self.spin+self.spin_speed)%360; self._move_towards(obstacles)
        if random.random()<self.shoot_rate: self._shoot_pattern()
    def _shoot_pattern(self):
        cnt=8 if self._phase2 else 6
        for i in range(cnt): self.bullets.add(Bullet(int(self.fx),int(self.fy),self.spin+i*(360//cnt),PURPLE,7,1))

class MegaBoss(BaseBoss):
    NAME="MEGA BOSS"; COLOR=(80,0,0); TCOLOR=GOLD; BCOL=(50,0,50); SZ=64
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((50+level*10)*(1+level*0.05))
        self.spin=0; self.phase=0; self.ptimer=0
    def _ai(self,obstacles):
        self.ptimer+=1
        if self.ptimer>FPS*5: self.phase=(self.phase+1)%3; self.ptimer=0
        self.spin=(self.spin+3)%360; self._move_towards(obstacles)
        if random.random()<self.shoot_rate:
            if self.phase==0:
                for a in range(0,360,45): self.bullets.add(Bullet(int(self.fx),int(self.fy),a,ORANGE,6,2))
            elif self.phase==1:
                for da in(-5,0,5): self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle+da,CYAN,14,2))
            else:
                for i in range(6): self.bullets.add(Bullet(int(self.fx),int(self.fy),self.spin+i*60,PURPLE,8,2))

class GhostBoss(BaseBoss):
    NAME="HAYALET"; COLOR=(200,200,255); TCOLOR=WHITE; BCOL=(120,120,200)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((12+level*4)*(1+level*0.06)); self.speed=min(self.speed*1.8,6.5)
        self.itimer=0; self.iperiod=FPS*3
    def _ai(self,obstacles):
        self.itimer=(self.itimer+1)%self.iperiod; is_inv=self.itimer>self.iperiod//2
        self._base.set_alpha(40 if is_inv else 255); self._move_towards(obstacles)
        if not is_inv and random.random()<self.shoot_rate: self._shoot_pattern()
    def _shoot_pattern(self):
        for da in range(0,360,30): self.bullets.add(Bullet(int(self.fx),int(self.fy),da,(200,200,255),9,1))

class SpiderBoss(BaseBoss):
    NAME="ORUMCEK"; COLOR=(80,40,0); TCOLOR=(140,80,0); BCOL=(50,20,0)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((20+level*6)*(1+level*0.07)); self.spawn_timer=0; self.spawn_interval=FPS*5; self.children=[]
    def _ai(self,obstacles):
        self._move_towards(obstacles); self.spawn_timer+=1
        if self.spawn_timer>=self.spawn_interval:
            self.spawn_timer=0
            for _ in range(2 if not self._phase2 else 4):
                self.children.append(EnemyTank(int(self.fx)+random.randint(-40,40),int(self.fy)+random.randint(-40,40),self.player,2.0,0.010,1))
        if random.random()<self.shoot_rate: self._shoot_pattern()
    def _shoot_pattern(self):
        for a in range(0,360,60): self.bullets.add(Bullet(int(self.fx),int(self.fy),a,(140,80,0),7,1))

class LaserBoss(BaseBoss):
    NAME="LAZER"; COLOR=(0,200,255); TCOLOR=(0,240,255); BCOL=(0,100,180)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((18+level*5)*(1+level*0.06)); self.lcd=0; self.lint=FPS*4
    def _ai(self,obstacles):
        self._move_towards(obstacles); self.lcd+=1
        if self.lcd>=self.lint:
            self.lcd=0; step=20 if self._phase2 else 30
            for a in range(0,360,step): self.bullets.add(Bullet(int(self.fx),int(self.fy),a,(0,220,255),14,2))
        elif random.random()<self.shoot_rate*0.5: self._shoot_pattern()
    def _shoot_pattern(self):
        self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle,(0,200,255),11,2))

class VampireBoss(BaseBoss):
    NAME="VAMPIR"; COLOR=(120,0,60); TCOLOR=(200,0,100); BCOL=(80,0,40)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level); self.hp=self.max_hp=int((22+level*5)*(1+level*0.06))
    def _shoot_pattern(self):
        for da in(-15,0,15): self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle+da,(200,0,80),9,2))
    def on_deal_damage(self): self.hp=min(self.hp+1,self.max_hp)

class MirrorBoss(BaseBoss):
    NAME="AYNA"; COLOR=(160,160,200); TCOLOR=(220,220,255); BCOL=(100,100,160)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level); self.hp=self.max_hp=int((16+level*5)*(1+level*0.06))
    def _ai(self,obstacles):
        tx=SW-self.player.fx; ty=self.player.fy; dx=tx-self.fx; dy=ty-self.fy; dist=math.hypot(dx,dy)
        if dist>2:
            self.fx+=(dx/dist)*self.speed; self.fy+=(dy/dist)*self.speed
            self.rect.center=(int(self.fx),int(self.fy)); self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
            self.fx,self.fy=float(self.rect.centerx),float(self.rect.centery)
        self.angle=angle_to(self.fx,self.fy,self.player.fx,self.player.fy); self._rotate()
        if random.random()<self.shoot_rate: self._shoot_pattern()
    def _shoot_pattern(self):
        for da in(-10,0,10): self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle+da,(200,200,255),10,2))

class NecromancerBoss(BaseBoss):
    NAME="NEKROMANCER"; COLOR=(80,0,100); TCOLOR=(140,0,180); BCOL=(50,0,70)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((18+level*5)*(1+level*0.06)); self.rcd=FPS*8; self.rtimer=0; self.children=[]
    def _ai(self,obstacles):
        self._move_towards(obstacles); self.rtimer+=1
        if self.rtimer>=self.rcd:
            self.rtimer=0
            for _ in range(2): self.children.append(EnemyTank(int(self.fx)+random.randint(-60,60),int(self.fy)+random.randint(-60,60),self.player,2.2,0.012,2))
        if random.random()<self.shoot_rate: self._shoot_pattern()
    def _shoot_pattern(self):
        for da in range(0,360,45): self.bullets.add(Bullet(int(self.fx),int(self.fy),da,(140,0,180),8,1))

class TitanBoss(BaseBoss):
    NAME="TITAN"; COLOR=(60,60,60); TCOLOR=(100,100,100); BCOL=(40,40,40); SZ=72
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((80+level*12)*(1+level*0.05)); self.speed=max(self.speed*0.5,0.6)
        self.scd=FPS*6; self.stimer=0
    def _ai(self,obstacles):
        self._move_towards(obstacles); self.stimer+=1
        if self.stimer>=self.scd:
            self.stimer=0
            for a in range(0,360,20): self.bullets.add(Bullet(int(self.fx),int(self.fy),a,SILVER,10,3))
        elif random.random()<self.shoot_rate:
            for a in range(0,360,90): self.bullets.add(Bullet(int(self.fx),int(self.fy),a,ORANGE,8,2))

class QuantumBoss(BaseBoss):
    NAME="KUANTUM"; COLOR=(0,180,180); TCOLOR=(0,255,255); BCOL=(0,100,100)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((20+level*5)*(1+level*0.06)); self.tcd=FPS*2; self.ttimer=0
    def _ai(self,obstacles):
        self.ttimer+=1
        if self.ttimer>=self.tcd:
            self.ttimer=0; self.fx=float(random.randint(100,SW-100)); self.fy=float(random.randint(100,SH-100))
            self.rect.center=(int(self.fx),int(self.fy))
        self.angle=angle_to(self.fx,self.fy,self.player.fx,self.player.fy); self._rotate()
        if random.random()<self.shoot_rate: self._shoot_pattern()
    def _shoot_pattern(self):
        for da in(-20,0,20): self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle+da,CYAN,12,2))

class DragonBoss(BaseBoss):
    NAME="EJDERHA"; COLOR=(200,50,0); TCOLOR=(255,100,0); BCOL=(150,30,0); SZ=64
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((35+level*8)*(1+level*0.06)); self.breath_timer=0
    def _ai(self,obstacles):
        self._move_towards(obstacles); self.breath_timer+=1
        if self.breath_timer%3==0:
            for da in range(-30,31,10):
                self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle+da,(255,80,0),10,1))
        if random.random()<self.shoot_rate*0.3:
            for a in range(0,360,60): self.bullets.add(Bullet(int(self.fx),int(self.fy),a,ORANGE,8,2))

class PsychoBoss(BaseBoss):
    NAME="PSIKO"; COLOR=(200,0,200); TCOLOR=(255,0,255); BCOL=(140,0,140)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((22+level*5)*(1+level*0.06)); self.rand_dir=0; self.dcd=FPS
    def _ai(self,obstacles):
        self.dcd-=1
        if self.dcd<=0: self.dcd=FPS; self.rand_dir=random.uniform(0,360)
        rad=math.radians(self.rand_dir)
        self.fx+=math.sin(rad)*self.speed*1.5; self.fy-=math.cos(rad)*self.speed*1.5
        self.rect.center=(int(self.fx),int(self.fy)); self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
        self.fx,self.fy=float(self.rect.centerx),float(self.rect.centery)
        self.angle=angle_to(self.fx,self.fy,self.player.fx,self.player.fy); self._rotate()
        if random.random()<self.shoot_rate*1.5: self._shoot_pattern()
    def _shoot_pattern(self):
        for _ in range(3):
            a=random.uniform(0,360); self.bullets.add(Bullet(int(self.fx),int(self.fy),a,MAGENTA,random.randint(6,14),1))

class CrystalBoss(BaseBoss):
    NAME="KRISTAL"; COLOR=(100,200,255); TCOLOR=(150,230,255); BCOL=(60,140,200)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((28+level*6)*(1+level*0.06))
    def on_damage(self):
        for a in range(0,360,45): self.bullets.add(Bullet(int(self.fx),int(self.fy),a,(100,200,255),8,1))
    def _shoot_pattern(self):
        for da in(-15,0,15): self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle+da,(100,200,255),10,2))

class ShadowBoss(BaseBoss):
    NAME="GOLGE"; COLOR=(30,30,50); TCOLOR=(60,60,90); BCOL=(20,20,40)
    def __init__(self,x,y,player,level):
        super().__init__(x,y,player,level)
        self.hp=self.max_hp=int((20+level*5)*(1+level*0.06)); self.history=[]; self.delay=FPS*2
    def _ai(self,obstacles):
        self.history.append((self.player.fx,self.player.fy))
        if len(self.history)>self.delay:
            tx,ty=self.history.pop(0); dx=tx-self.fx; dy=ty-self.fy; dist=math.hypot(dx,dy)
            if dist>2:
                self.fx+=(dx/dist)*self.speed*1.5; self.fy+=(dy/dist)*self.speed*1.5
                self.rect.center=(int(self.fx),int(self.fy)); self.rect.clamp_ip(pygame.Rect(0,0,SW,SH))
                self.fx,self.fy=float(self.rect.centerx),float(self.rect.centery)
        self.angle=angle_to(self.fx,self.fy,self.player.fx,self.player.fy); self._rotate()
        if random.random()<self.shoot_rate: self._shoot_pattern()
    def _shoot_pattern(self):
        for da in(-5,0,5): self.bullets.add(Bullet(int(self.fx),int(self.fy),self.angle+da,(80,80,120),11,2))

BOSS_POOL=[TankerBoss,SniperBoss,CrazyBoss,GhostBoss,SpiderBoss,LaserBoss,
           VampireBoss,MirrorBoss,NecromancerBoss,TitanBoss,QuantumBoss,
           DragonBoss,PsychoBoss,CrystalBoss,ShadowBoss]

def make_boss(level,player):
    if level>=30: return MegaBoss(SW-100,SH//2,player,level)
    idx=(level//3-1)%len(BOSS_POOL)
    return BOSS_POOL[idx](SW-100,SH//2,player,level)

class HealthBar:
    def __init__(self,x,y,w,h,max_hp,label="CAN"):
        self.x,self.y,self.w,self.h=x,y,w,h; self.max_hp=max_hp; self.hp=float(max_hp); self.label=label
    def draw(self,surf,font):
        ratio=max(self.hp/self.max_hp,0)
        col=GREEN if ratio>0.5 else YELLOW if ratio>0.25 else RED
        pygame.draw.rect(surf,DARK,(self.x,self.y,self.w,self.h))
        pygame.draw.rect(surf,col,(self.x,self.y,int(self.w*ratio),self.h))
        pygame.draw.rect(surf,WHITE,(self.x,self.y,self.w,self.h),2)
        surf.blit(font.render(f"{self.label} {max(int(self.hp),0)}/{int(self.max_hp)}",True,WHITE),(self.x+2,self.y+self.h+3))

class Shop:
    def __init__(self,screen,font,small):
        self.screen=screen; self.font=font; self.small=small
        self.cw,self.ch=200,105; self.tab=0; self.scroll=0

    def _layout(self,items,cols=5):
        mg=8; total_w=cols*self.cw+(cols-1)*mg; sx=(SW-total_w)//2
        sy=int(SH*0.29)+self.scroll
        return [(sx+(i%cols)*(self.cw+mg),sy+(i//cols)*(self.ch+mg)) for i in range(len(items))]

    def run(self,score,player,save_data,is_boss_level=False):
        clock=pygame.time.Clock(); bought=set(); perm_lv=save_data.get("perm_levels",{})
        self.scroll=0
        while True:
            self.screen.fill((10,15,28))
            t1=self.font.render("*** M A R K E T ***",True,GOLD)
            self.screen.blit(t1,t1.get_rect(centerx=SW//2,y=int(SH*0.03)))
            t2=self.font.render(f"Puanin: {score:,}",True,CYAN)
            self.screen.blit(t2,t2.get_rect(centerx=SW//2,y=int(SH*0.08)))
            if is_boss_level:
                bw=self.font.render("!! BOSS SEVIYESI !!",True,RED)
                self.screen.blit(bw,bw.get_rect(centerx=SW//2,y=int(SH*0.13)))
            god_unlocked=is_god_unlocked(perm_lv,PERM_UPGRADES)
            if perm_lv.get("p_invincible_god",0)>0:
                gt=self.font.render("** YENILMEZ AKTIF **",True,GOLD)
                self.screen.blit(gt,gt.get_rect(centerx=SW//2,y=int(SH*0.18)))
            elif god_unlocked:
                gt=self.small.render("Tum yukseltmeler max! YENILMEZ acildi!",True,GREEN)
                self.screen.blit(gt,gt.get_rect(centerx=SW//2,y=int(SH*0.18)))
            else:
                remaining=sum(1 for u in PERM_UPGRADES if u["id"]!="p_invincible_god" and perm_lv.get(u["id"],0)<u.get("max",1))
                gt=self.small.render(f"YENILMEZ icin {remaining} yukseltme daha gerekli",True,(180,140,0))
                self.screen.blit(gt,gt.get_rect(centerx=SW//2,y=int(SH*0.18)))
            for ti,lbl in enumerate(["Kalici Yukseltmeler","Bu Oyun Icin"]):
                tx=SW//2-220+ti*230; col=CYAN if self.tab==ti else (80,80,100)
                pygame.draw.rect(self.screen,col,(tx,int(SH*0.23),220,28),border_radius=6)
                self.screen.blit(self.small.render(lbl,True,BLACK if self.tab==ti else WHITE),
                                 self.small.render(lbl,True,BLACK if self.tab==ti else WHITE).get_rect(center=(tx+110,int(SH*0.23)+14)))
            self.screen.blit(self.small.render("Tiklayarak satin al | ENTER/ESC devam | Tekerlek: kaydir",True,(120,120,120)),
                             self.small.render("Tiklayarak satin al | ENTER/ESC devam | Tekerlek: kaydir",True,(120,120,120)).get_rect(centerx=SW//2,y=SH-24))
            items=PERM_UPGRADES if self.tab==0 else TEMP_UPGRADES
            positions=self._layout(items,cols=5)
            mx,my=pygame.mouse.get_pos()
            for i,item in enumerate(items):
                x,y=positions[i]; rect=pygame.Rect(x,y,self.cw,self.ch)
                if y+self.ch<55 or y>SH-28: continue
                hover=rect.collidepoint(mx,my); iid=item["id"]
                is_god=iid=="p_invincible_god"
                locked=is_god and not god_unlocked
                if self.tab==0:
                    lv=perm_lv.get(iid,0); mx_=item.get("max",99)
                    sold=lv>=mx_; cost=item["cost"]*(lv+1) if not is_god else 0; lvl_txt=f"Sv {lv}/{mx_}"
                else:
                    lv=0; sold=iid in bought; cost=item["cost"]; lvl_txt=""
                affordable=score>=cost or (is_god and god_unlocked)
                if locked: bg=(20,15,5)
                elif sold: bg=(18,48,18) if not is_god else (60,50,0)
                elif hover: bg=(38,52,80) if not is_god else (70,60,10)
                else: bg=(20,30,50) if not is_god else (35,28,5)
                pygame.draw.rect(self.screen,bg,rect,border_radius=9)
                border=(180,140,0) if is_god else CYAN if (hover and not sold and not locked) else (GREEN if sold else (55,60,80))
                if locked: border=(80,60,20)
                pygame.draw.rect(self.screen,border,rect,2,border_radius=9)
                ic=item.get("icon","*"); nc=GOLD if is_god else (WHITE if not sold else GREEN)
                nc=(80,60,20) if locked else nc
                self.screen.blit(self.small.render(f"[{ic}] {item['name']}",True,nc),(x+5,y+7))
                dc=(220,200,100) if is_god else (160,160,160); dc=(80,60,20) if locked else dc
                self.screen.blit(self.small.render(item["desc"],True,dc),(x+5,y+30))
                if locked:
                    self.screen.blit(self.small.render("Tum yukseltmeleri maxla!",True,(180,140,0)),(x+5,y+82))
                elif sold:
                    self.screen.blit(self.small.render("MAX / ALINDI",True,GREEN if not is_god else GOLD),(x+5,y+82))
                else:
                    if lvl_txt: self.screen.blit(self.small.render(lvl_txt,True,CYAN),(x+5,y+68))
                    cost_str="UCRETSIZ!" if is_god else f"{cost:,} puan"
                    cc=(GOLD if is_god else YELLOW) if affordable else RED
                    self.screen.blit(self.small.render(cost_str,True,cc),(x+5,y+84))
            pygame.draw.circle(self.screen,WHITE,(mx,my),6,2)
            pygame.display.flip(); clock.tick(FPS)
            for ev in pygame.event.get():
                if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
                if ev.type==pygame.KEYDOWN and ev.key in(pygame.K_RETURN,pygame.K_ESCAPE): return score
                if ev.type==pygame.MOUSEWHEEL: self.scroll=min(0,self.scroll+ev.y*35)
                if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
                    for ti in range(2):
                        tx=SW//2-220+ti*230
                        if pygame.Rect(tx,int(SH*0.23),220,28).collidepoint(mx,my): self.tab=ti; self.scroll=0
                    items=PERM_UPGRADES if self.tab==0 else TEMP_UPGRADES
                    positions=self._layout(items,cols=5)
                    for i,item in enumerate(items):
                        ix,iy=positions[i]
                        if not pygame.Rect(ix,iy,self.cw,self.ch).collidepoint(mx,my): continue
                        iid=item["id"]
                        if self.tab==0:
                            is_god=iid=="p_invincible_god"
                            if is_god and not is_god_unlocked(perm_lv,PERM_UPGRADES): continue
                            lv=perm_lv.get(iid,0); mx_=item.get("max",99)
                            if lv>=mx_: continue
                            cost=0 if is_god else item["cost"]*(lv+1)
                            if score>=cost or is_god:
                                score-=cost; perm_lv[iid]=lv+1; save_data["perm_levels"]=perm_lv
                                self._apply_perm(iid,lv+1,player)
                        else:
                            if iid in bought: continue
                            cost=item["cost"]
                            if score>=cost: score-=cost; bought.add(iid); self._apply_temp(iid,player)

    def _apply_perm(self,iid,lv,p):
        m={
            "p_maxhp":     lambda:(setattr(p,"max_health",p.max_health+1),setattr(p,"health",p.health+1)),
            "p_speed":     lambda:setattr(p,"speed",min(p.speed+0.8,14)),
            "p_bspeed":    lambda:setattr(p,"bullet_speed",min(p.bullet_speed+3,32)),
            "p_cooldown":  lambda:setattr(p,"shoot_delay",max(p.shoot_delay-3,2)),
            "p_lifesteal": lambda:setattr(p,"lifesteal",lv*0.3),
            "p_shield":    lambda:(setattr(p,"has_shield",True),setattr(p,"shield_active",True)),
            "p_magnet":    lambda:setattr(p,"has_magnet",True),
            "p_ricochet":  lambda:setattr(p,"ricochet",True),
            "p_spread":    lambda:(setattr(p,"spread",True),p._build_image()),
            "p_regen":     lambda:setattr(p,"regen_rate",lv*0.5),
            "p_armor":     lambda:setattr(p,"armor_pct",lv*0.13),
            "p_pierce":    lambda:setattr(p,"piercing",True),
            "p_explosive": lambda:setattr(p,"explosive",True),
            "p_multishot": lambda:setattr(p,"extra_shots",lv),
            "p_goldboost": lambda:setattr(p,"gold_boost",1.0+lv*0.25),
            "p_reflect":   lambda:setattr(p,"reflect_pct",lv*0.10),
            "p_dash":      lambda:setattr(p,"has_dash",True),
            "p_aura":      lambda:setattr(p,"aura_dmg",lv*0.5),
            "p_critchance":lambda:setattr(p,"crit_chance",lv*0.10),
            "p_homing":    lambda:setattr(p,"homing",True),
            "p_chain":     lambda:setattr(p,"chain",True),
            "p_fortress":  lambda:setattr(p,"fortress",True),
            "p_berserker": lambda:setattr(p,"berserker",lv),
            "p_phantom":   lambda:setattr(p,"phantom",True),
            "p_overclock": lambda:setattr(p,"overclock",True),
            "p_thorns":    lambda:setattr(p,"thorns",lv*0.07),
            "p_timemaster":lambda:setattr(p,"timemaster",lv*0.15),
            "p_ghostbullet":lambda:setattr(p,"ghost_bullet",True),
            "p_supershield":lambda:(setattr(p,"supershield",True),setattr(p,"supershield_hp",2)),
            "p_doubledmg": lambda:setattr(p,"doubledmg",lv),
            "p_coinmagnet2":lambda:setattr(p,"coinmagnet2",lv),
            "p_speedaura": lambda:setattr(p,"speedaura",lv),
            "p_bulletwall":lambda:setattr(p,"bulletwall",True),
            "p_healshot":  lambda:setattr(p,"healshot",lv),
            "p_shadowstep":lambda:setattr(p,"shadowstep",True),
            "p_invincible_god":lambda:(setattr(p,"god_mode",True),p._build_image()),
        }
        if iid in m: m[iid]()

    def _apply_temp(self,iid,p):
        m={
            "t_hp":          lambda:setattr(p,"health",min(p.health+1,p.max_health)),
            "t_fullhp":      lambda:setattr(p,"health",float(p.max_health)),
            "t_double":      lambda:(setattr(p,"double_bullet",True),p._build_image()),
            "t_nuke":        lambda:setattr(p,"_nuke",True),
            "t_freeze":      lambda:setattr(p,"_freeze",True),
            "t_speed":       lambda:setattr(p,"speed_boost",FPS*30),
            "t_shield2":     lambda:(setattr(p,"shield_active",True),setattr(p,"has_shield",True)),
            "t_megabul":     lambda:setattr(p,"mega_timer",FPS*30),
            "t_vampire":     lambda:setattr(p,"vampire_timer",FPS*20),
            "t_turret":      lambda:(setattr(p,"turret_timer",FPS*15),setattr(p,"turret_cd",FPS*2)),
            "t_invincible":  lambda:setattr(p,"invincible_timer",FPS*5),
            "t_goldmagnet":  lambda:setattr(p,"_goldmagnet",True),
            "t_bomb":        lambda:setattr(p,"_bomb",True),
            "t_clone":       lambda:setattr(p,"clone_timer",FPS*5),
            "t_blackhole":   lambda:setattr(p,"blackhole_timer",FPS*3),
            "t_laser_beam":  lambda:setattr(p,"_laser_beam",True),
            "t_time_slow":   lambda:setattr(p,"time_slow_timer",FPS*4),
            "t_orbital":     lambda:setattr(p,"orbital_timer",FPS*10),
            "t_emp":         lambda:setattr(p,"_emp",True),
            "t_decoy":       lambda:(setattr(p,"decoy_pos",(random.randint(200,SW-200),random.randint(100,SH-100))),setattr(p,"decoy_timer",FPS*8)),
            "t_rampage":     lambda:setattr(p,"rampage_timer",FPS*8),
            "t_repair_drone":lambda:setattr(p,"repair_drone_timer",FPS*5),
            "t_nuke_rain":   lambda:setattr(p,"_nuke_rain",True),
            "t_mirror_shot": lambda:setattr(p,"mirror_timer",FPS*10),
            "t_backstab":    lambda:setattr(p,"backstab_timer",FPS*10),
            "t_coin_storm":  lambda:setattr(p,"_coin_storm",True),
            "t_phoenix":     lambda:setattr(p,"phoenix",True),
            "t_minefield":   lambda:setattr(p,"_minefield",True),
            "t_overdrive":   lambda:setattr(p,"overdrive_timer",FPS*10),
            "t_healwave":    lambda:setattr(p,"_healwave",True),
            "t_bulletstorm": lambda:(setattr(p,"bulletstorm_timer",FPS*5),setattr(p,"bulletstorm_cd",4)),
            "t_powercore":   lambda:setattr(p,"powercore_timer",FPS*20),
            "t_goldrain":    lambda:setattr(p,"_goldrain",True),
            "t_shockwave":   lambda:setattr(p,"shockwave_pending",True),
            "t_stealth":     lambda:setattr(p,"stealth_timer",FPS*6),
        }
        if iid in m: m[iid]()

class Game:
    def __init__(self):
        pygame.init(); pygame.mouse.set_visible(False)
        self.screen=pygame.display.set_mode((SW,SH),pygame.FULLSCREEN)
        pygame.display.set_caption("Tank Oyunu v6")
        self.clock=pygame.time.Clock()
        self.font=pygame.font.SysFont(None,34); self.small=pygame.font.SysFont(None,21)
        self.big=pygame.font.SysFont(None,72)
        self.shop=Shop(self.screen,self.font,self.small)
        self.slot_screen=SlotSelectScreen(self.screen,self.font,self.small,self.big)
        self.active_slot=self.slot_screen.run()
        self.save=load_save(self.active_slot)
        self._init_game()

    def _init_game(self):
        self.level=self.save.get("level",1); self.score=self.save.get("score",0)
        self.state="playing"; self.coins=pygame.sprite.Group(); self.mines=pygame.sprite.Group()
        self.player=PlayerTank(100,SH//2,self.save)
        self.theme=get_theme(self.level); self.deco=MapDecoration(self.theme)
        self._load_level()

    def _save_progress(self):
        self.save["level"]=self.level; self.save["score"]=self.score
        write_save(self.save,self.active_slot)

    def _load_level(self):
        self.enemies=pygame.sprite.Group(); self.bosses=pygame.sprite.Group()
        self.obstacles=pygame.sprite.Group(); self.player.bullets.empty()
        self.player.god_bullets.empty(); self.mines.empty()
        self.theme=get_theme(self.level); self.deco=MapDecoration(self.theme)
        for o in generate_obstacles(self.level): self.obstacles.add(Obstacle(*o,theme=self.theme))
        is_boss=self.level in BOSS_LEVELS
        if is_boss:
            self.bosses.add(make_boss(self.level,self.player))
            for _ in range(self.level//3):
                self.enemies.add(EnemyTank(random.randint(SW-240,SW-60),random.randint(50,SH-50),self.player,1.5+self.level*0.2,0.01,1))
        else:
            for e in make_enemies(self.level,self.player): self.enemies.add(e)
        self.player.rect.center=(100,SH//2); self.player.fx,self.player.fy=100.0,float(SH//2)
        self.health_bar=HealthBar(10,10,180,16,self.player.max_health)
        self.explosions=[]; self.aura_timer=0; self.crystal_boss_last_hp={}

    def run(self):
        while True:
            if   self.state=="playing":  self._playing()
            elif self.state=="shop":     self._open_shop()
            elif self.state=="gameover": self._gameover_screen()
            elif self.state=="win":      self._win_screen()

    def _playing(self):
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type==pygame.KEYDOWN:
                if ev.key==pygame.K_ESCAPE:
                    self._save_progress()
                    self.active_slot=self.slot_screen.run()
                    self.save=load_save(self.active_slot); self._init_game(); return
                if ev.key==pygame.K_F11: pygame.display.toggle_fullscreen()
            if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1: self.player.shoot()

        mp=pygame.mouse.get_pos(); self.player.update(self.obstacles,mp)

        if getattr(self.player,"_nuke",False):
            self.player._nuke=False
            for e in list(self.enemies): e.hp-=2; e.kill() if e.hp<=0 else None
            for b in list(self.bosses): b.hp-=2
        if getattr(self.player,"_freeze",False):
            self.player._freeze=False
            for e in self.enemies: e.frozen=FPS*3
            for b in self.bosses: b.frozen=FPS*3
        if getattr(self.player,"_goldmagnet",False):
            self.player._goldmagnet=False
            for c in list(self.coins): self.score+=int(c.value*self.player.gold_boost); c.kill()
        if getattr(self.player,"_bomb",False):
            self.player._bomb=False
            for _ in range(5):
                bx=random.randint(80,SW-80); by=random.randint(80,SH-80)
                self.explosions.append([bx,by,0,30])
                for e in list(self.enemies):
                    if math.hypot(e.fx-bx,e.fy-by)<80: e.hp-=3; e.kill() if e.hp<=0 else None
                for b in list(self.bosses):
                    if math.hypot(b.fx-bx,b.fy-by)<80: b.hp-=3
        if getattr(self.player,"_laser_beam",False):
            self.player._laser_beam=False
            for e in list(self.enemies):
                if abs(e.fy-self.player.fy)<35: e.hp-=5; e.kill() if e.hp<=0 else None
            for b in list(self.bosses):
                if abs(b.fy-self.player.fy)<35: b.hp-=5
        if getattr(self.player,"_emp",False):
            self.player._emp=False
            for e in self.enemies: e.frozen=FPS*4; e.bullets.empty()
            for b in self.bosses: b.frozen=FPS*4; b.bullets.empty()
        if getattr(self.player,"_nuke_rain",False):
            self.player._nuke_rain=False
            for _ in range(10):
                bx=random.randint(60,SW-60); by=random.randint(60,SH-60)
                self.explosions.append([bx,by,0,30])
                for e in list(self.enemies):
                    if math.hypot(e.fx-bx,e.fy-by)<70: e.hp-=4; e.kill() if e.hp<=0 else None
                for b in list(self.bosses):
                    if math.hypot(b.fx-bx,b.fy-by)<70: b.hp-=4
        if getattr(self.player,"_coin_storm",False):
            self.player._coin_storm=False; self.score+=500
        if getattr(self.player,"_goldrain",False):
            self.player._goldrain=False
            for _ in range(20):
                self.coins.add(Coin(random.randint(50,SW-50),random.randint(50,SH-50),random.randint(30,80)))
        if getattr(self.player,"_minefield",False):
            self.player._minefield=False
            for i in range(8):
                a=math.radians(i*45); r=60
                self.mines.add(Mine(int(self.player.fx+math.cos(a)*r),int(self.player.fy+math.sin(a)*r),"player"))
        if getattr(self.player,"_healwave",False):
            self.player._healwave=False; self.player.health=min(self.player.health+2,self.player.max_health)
        if self.player.shockwave_pending:
            self.player.shockwave_pending=False
            for e in list(self.enemies):
                dx=e.fx-self.player.fx; dy=e.fy-self.player.fy; dist=math.hypot(dx,dy)
                if dist<200 and dist>1: e.fx+=dx/dist*80; e.fy+=dy/dist*80; e.rect.center=(int(e.fx),int(e.fy))

        if self.player.blackhole_timer>0:
            for e in list(self.enemies):
                dx=self.player.fx-e.fx; dy=self.player.fy-e.fy; dist=math.hypot(dx,dy)
                if dist>1: e.fx+=dx/dist*5; e.fy+=dy/dist*5; e.rect.center=(int(e.fx),int(e.fy))
            for b in list(self.bosses):
                dx=self.player.fx-b.fx; dy=self.player.fy-b.fy; dist=math.hypot(dx,dy)
                if dist>1: b.fx+=dx/dist*3; b.fy+=dy/dist*3; b.rect.center=(int(b.fx),int(b.fy))

        if self.player.time_slow_timer>0:
            for e in self.enemies:
                if not hasattr(e,'_orig_spd'): e._orig_spd=e.speed
                e.speed=max(e._orig_spd*0.4,0.2)
        else:
            for e in self.enemies:
                if hasattr(e,'_orig_spd'): e.speed=e._orig_spd

        if self.player.aura_dmg>0:
            self.aura_timer+=1
            if self.aura_timer>=FPS:
                self.aura_timer=0
                for e in list(self.enemies):
                    if math.hypot(e.fx-self.player.fx,e.fy-self.player.fy)<80:
                        e.hp-=self.player.aura_dmg
                        if e.hp<=0: e.kill(); self.score+=100*self.level; self.player.on_kill()

        magnet_range=250*(1+self.player.coinmagnet2*0.5) if self.player.has_magnet else (self.player.coinmagnet2*80)
        if magnet_range>0:
            for c in list(self.coins):
                dx=self.player.fx-c.rect.centerx; dy=self.player.fy-c.rect.centery; dist=math.hypot(dx,dy)
                if dist<magnet_range and dist>1: c.rect.x+=int(dx/dist*7); c.rect.y+=int(dy/dist*7)

        for e in list(self.enemies):
            if isinstance(e,HealerEnemy): e.heal_nearby(list(self.enemies))

        for b in list(self.bosses):
            if hasattr(b,'children') and b.children:
                for c in b.children: self.enemies.add(c)
                b.children.clear()

        for b in list(self.bosses):
            if isinstance(b,CrystalBoss):
                prev=self.crystal_boss_last_hp.get(id(b),b.hp)
                if b.hp<prev: b.on_damage()
                self.crystal_boss_last_hp[id(b)]=b.hp

        for e in list(self.enemies): e.update(self.obstacles)
        for b in list(self.bosses): b.update(self.obstacles)
        self.coins.update(); self.mines.update()

        for e in list(self.enemies):
            if e.hp<=0 and hasattr(e,'on_death'):
                e.on_death()
                for c in e.children: self.enemies.add(c)
                e.children.clear()

        for e in list(self.enemies):
            if isinstance(e,SuicideDrone):
                if math.hypot(e.fx-self.player.fx,e.fy-self.player.fy)<TANK_SZ:
                    self.explosions.append([int(e.fx),int(e.fy),0,22])
                    dead=self.player.take_damage(2); self.health_bar.hp=self.player.health; e.kill()
                    if dead:
                        if self.player.phoenix: self.player.phoenix=False; self.player.health=self.player.max_health
                        else: self.state="gameover"; return

        for m in list(self.mines):
            if m.armed<=0 and m.owner=="player":
                for e in list(self.enemies):
                    if math.hypot(e.fx-m.rect.centerx,e.fy-m.rect.centery)<35:
                        e.hp-=3; e.kill() if e.hp<=0 else None
                        self.explosions.append([m.rect.centerx,m.rect.centery,0,18]); m.kill(); break
                for b in list(self.bosses):
                    if math.hypot(b.fx-m.rect.centerx,b.fy-m.rect.centery)<35:
                        b.hp-=3; self.explosions.append([m.rect.centerx,m.rect.centery,0,18]); m.kill(); break

        self.explosions=[[x,y,r+5,t-1] for x,y,r,t in self.explosions if t>0]

        for c in pygame.sprite.spritecollide(self.player,self.coins,True):
            self.score+=int(c.value*self.player.gold_boost)

        self._check_hits()

        if len(self.enemies)==0 and len(self.bosses)==0:
            self.score+=300*self.level+(500*self.level if self.level in BOSS_LEVELS else 0)
            self.save["total_score"]=self.save.get("total_score",0)+self.score
            self.state="shop"; return

        self._draw_playing(mp); self.clock.tick(FPS)

    def _check_hits(self):
        for e in list(self.enemies):
            hits=pygame.sprite.spritecollide(e,self.player.bullets,not self.player.piercing)
            for bul in hits:
                if isinstance(e,ShieldedEnemy):
                    killed=e.take_hit()
                    if killed: e.kill(); self.score+=100*self.level; self.player.on_kill(); self.coins.add(Coin(int(e.fx),int(e.fy),30))
                    if bul.explosive: self.explosions.append([int(bul.fx),int(bul.fy),0,18])
                    if self.player.piercing: bul.pierce_hits+=1; bul.kill() if bul.pierce_hits>=2 else None
                    continue
                if isinstance(e,ArmoredEnemy):
                    killed=e.take_hit(bul.damage)
                    if killed: e.kill(); self.score+=120*self.level; self.player.on_kill(); self.coins.add(Coin(int(e.fx),int(e.fy),40))
                    if bul.explosive: self.explosions.append([int(bul.fx),int(bul.fy),0,18])
                    if self.player.piercing: bul.pierce_hits+=1; bul.kill() if bul.pierce_hits>=2 else None
                    continue
                e.hp-=bul.damage
                if bul.explosive:
                    self.explosions.append([int(bul.fx),int(bul.fy),0,18])
                    for e2 in list(self.enemies):
                        if math.hypot(e2.fx-bul.fx,e2.fy-bul.fy)<55 and e2 is not e: e2.hp-=1
                if e.hp<=0:
                    self.player.on_kill(); e.kill(); self.score+=100*self.level
                    for _ in range(random.randint(1,3)): self.coins.add(Coin(int(e.fx),int(e.fy),30))
                if self.player.piercing: bul.pierce_hits+=1; bul.kill() if bul.pierce_hits>=2 else None
                if self.player.thorns>0 and random.random()<self.player.thorns: e.hp-=1

        for e in list(self.enemies):
            for gb in pygame.sprite.spritecollide(e,self.player.god_bullets,False):
                e.hp-=gb.damage
                if e.hp<=0:
                    self.player.on_kill(); e.kill(); self.score+=150*self.level
                    for _ in range(random.randint(2,4)): self.coins.add(Coin(int(e.fx),int(e.fy),50))

        for b in list(self.bosses):
            hits=pygame.sprite.spritecollide(b,self.player.bullets,not self.player.piercing)
            for bul in hits:
                b.hp-=bul.damage
                if bul.explosive: self.explosions.append([int(bul.fx),int(bul.fy),0,18])
                if isinstance(b,VampireBoss): b.on_deal_damage()
                if b.hp<=0:
                    b.kill(); self.score+=500*self.level
                    for _ in range(6): self.coins.add(Coin(int(b.fx)+random.randint(-30,30),int(b.fy)+random.randint(-30,30),80))
                    self.player.on_kill()
                if self.player.piercing: bul.pierce_hits+=1; bul.kill() if bul.pierce_hits>=2 else None

        for b in list(self.bosses):
            for gb in pygame.sprite.spritecollide(b,self.player.god_bullets,False):
                b.hp-=gb.damage
                if isinstance(b,VampireBoss): b.on_deal_damage()
                if b.hp<=0:
                    b.kill(); self.score+=800*self.level
                    for _ in range(8): self.coins.add(Coin(int(b.fx)+random.randint(-40,40),int(b.fy)+random.randint(-40,40),100))
                    self.player.on_kill()

        for e in list(self.enemies)+list(self.bosses):
            hits=pygame.sprite.spritecollide(self.player,e.bullets,True)
            if hits:
                for _ in hits:
                    if self.player.reflect_pct>0 and random.random()<self.player.reflect_pct:
                        self.player.bullets.add(Bullet(int(self.player.fx),int(self.player.fy),self.player.angle,YELLOW,10,1)); continue
                dead=self.player.take_damage(len(hits)); self.health_bar.hp=self.player.health
                if dead:
                    if self.player.phoenix: self.player.phoenix=False; self.player.health=self.player.max_health
                    else: self.state="gameover"; return

        if pygame.sprite.spritecollide(self.player,self.enemies,False) or pygame.sprite.spritecollide(self.player,self.bosses,False):
            dead=self.player.take_damage(0.03); self.health_bar.hp=self.player.health
            if dead:
                if self.player.phoenix: self.player.phoenix=False; self.player.health=self.player.max_health
                else: self.state="gameover"

    def _draw_playing(self,mp):
        bg=self.theme["bg"]; gc=self.theme["grid"]
        self.screen.fill(bg); self.deco.draw(self.screen)
        for gx in range(0,SW,40): pygame.draw.line(self.screen,gc,(gx,0),(gx,SH))
        for gy in range(0,SH,40): pygame.draw.line(self.screen,gc,(0,gy),(SW,gy))
        self.obstacles.draw(self.screen); self.coins.draw(self.screen); self.mines.draw(self.screen)
        self.player.bullets.draw(self.screen); self.player.god_bullets.draw(self.screen)

        if self.player.god_mode:
            t2=pygame.time.get_ticks(); r=int(TANK_SZ*1.6+math.sin(t2/140)*7)
            hue=(t2//8)%360; gc2=pygame.Color(0); gc2.hsva=(hue,100,100,100)
            pygame.draw.circle(self.screen,gc2,(int(self.player.fx),int(self.player.fy)),r,3)

        self.screen.blit(self.player.image,self.player.rect)

        if self.player.stealth_timer>0:
            s=pygame.Surface((TANK_SZ*2,TANK_SZ*2),pygame.SRCALPHA)
            pygame.draw.circle(s,(0,200,255,50),(TANK_SZ,TANK_SZ),TANK_SZ)
            self.screen.blit(s,(int(self.player.fx)-TANK_SZ,int(self.player.fy)-TANK_SZ))
        if self.player.has_shield and self.player.shield_active:
            pygame.draw.circle(self.screen,CYAN,(int(self.player.fx),int(self.player.fy)),TANK_SZ+4,2)
        if self.player.invincible_timer>0:
            pygame.draw.circle(self.screen,GOLD,(int(self.player.fx),int(self.player.fy)),TANK_SZ+8,3)
        if self.player.bulletwall_active>0:
            pygame.draw.circle(self.screen,WHITE,(int(self.player.fx),int(self.player.fy)),TANK_SZ+12,4)
        if self.player.aura_dmg>0:
            as2=pygame.Surface((160,160),pygame.SRCALPHA)
            pygame.draw.circle(as2,(255,215,0,25),(80,80),80); self.screen.blit(as2,(int(self.player.fx)-80,int(self.player.fy)-80))
        if self.player.decoy_timer>0 and self.player.decoy_pos:
            pygame.draw.circle(self.screen,(150,150,0),self.player.decoy_pos,TANK_SZ//2,2)
            self.screen.blit(self.small.render("SAHTE",True,YELLOW),(self.player.decoy_pos[0]-20,self.player.decoy_pos[1]-20))
        self.player.orbital_bullets.draw(self.screen)

        for e in self.enemies:
            e.bullets.draw(self.screen); self.screen.blit(e.image,e.rect)
            bw=TANK_SZ; bx=e.rect.left; by=e.rect.top-9
            pygame.draw.rect(self.screen,DARK,(bx,by,bw,5)); pygame.draw.rect(self.screen,RED,(bx,by,bw,5))
            ratio=e.hp/e.max_hp if e.max_hp>0 else 0
            pygame.draw.rect(self.screen,GREEN,(bx,by,int(bw*ratio),5))
            if isinstance(e,ShieldedEnemy) and e.shield_hp>0:
                pygame.draw.circle(self.screen,CYAN,(int(e.fx),int(e.fy)),TANK_SZ+2,2)
            if isinstance(e,HealerEnemy):
                pygame.draw.circle(self.screen,GREEN,(int(e.fx),int(e.fy)),int(e.heal_range),1)

        for b in self.bosses:
            b.bullets.draw(self.screen); self.screen.blit(b.image,b.rect)
            bw=340; bh=22; bx=(SW-bw)//2; by=SH-60
            pygame.draw.rect(self.screen,DARK,(bx,by,bw,bh))
            ratio=b.hp/b.max_hp if b.max_hp>0 else 0
            col2=PURPLE if ratio>0.5 else ORANGE if ratio>0.25 else RED
            pygame.draw.rect(self.screen,col2,(bx,by,int(bw*ratio),bh))
            pygame.draw.rect(self.screen,WHITE,(bx,by,bw,bh),2)
            bt=self.small.render(f"BOSS [{b.NAME}]  {b.hp}/{b.max_hp}",True,WHITE)
            self.screen.blit(bt,bt.get_rect(centerx=SW//2,y=by+bh+3))
            if b._phase2:
                ph_txt="!! PHASE 3 !!" if b._phase3 else "!! PHASE 2 !!"
                p2=self.small.render(ph_txt,True,RED)
                self.screen.blit(p2,p2.get_rect(centerx=SW//2,y=by-20))

        for ex,ey,er,et in self.explosions:
            if er>0: pygame.draw.circle(self.screen,(255,max(80,200-er*5),0),(ex,ey),min(er,90),4)

        self.health_bar.hp=self.player.health; self.health_bar.draw(self.screen,self.small)
        if self.player.has_shield and not self.player.shield_active:
            pct=self.player.shield_cd/(FPS*15)
            pygame.draw.rect(self.screen,(40,40,80),(10,40,75,6))
            pygame.draw.rect(self.screen,CYAN,(10,40,int(75*pct),6))
            self.screen.blit(self.small.render("Kalkan",True,CYAN),(10,48))

        tt=self.small.render(f"[ {self.theme['name']} ]",True,(200,200,180))
        self.screen.blit(tt,tt.get_rect(centerx=SW//2,y=4))
        if self.level in BOSS_LEVELS:
            bw2=self.small.render("!! BOSS SEVIYESI !!",True,RED)
            self.screen.blit(bw2,bw2.get_rect(centerx=SW//2,y=20))
        if self.player.god_mode:
            t3=pygame.time.get_ticks(); hue2=(t3//8)%360; gc3=pygame.Color(0); gc3.hsva=(hue2,100,100,100)
            gt=self.font.render("** YENILMEZ **",True,gc3)
            self.screen.blit(gt,gt.get_rect(centerx=SW//2,y=38))

        hud=[f"Sv: {self.level}",f"Skor: {self.score:,}",f"Dusman: {len(self.enemies)}",
             f"Boss: {len(self.bosses)}",f"[Slot {self.active_slot}]"]
        for i,h in enumerate(hud): self.screen.blit(self.small.render(h,True,WHITE),(SW-175,10+i*22))

        buffs=[]
        bmap={"mega_timer":"MEGA","vampire_timer":"VAMPIR","turret_timer":"KULE",
              "invincible_timer":"DOKUNULMAZ","clone_timer":"CLONE","speed_boost":"HIZLI",
              "rampage_timer":"RAMPAGE","orbital_timer":"ORBITAL","mirror_timer":"AYNA",
              "backstab_timer":"BACKSTAB","blackhole_timer":"KARA DELIK","time_slow_timer":"YAVAS",
              "overclock_timer":"OVERCLOCK","overdrive_timer":"OVERDRIVE","bulletstorm_timer":"FIRTINA",
              "powercore_timer":"GUCLU","stealth_timer":"GIZLI","repair_drone_timer":"TAMIR"}
        for attr,name in bmap.items():
            v=getattr(self.player,attr,0)
            if v>0: buffs.append(f"{name} {v//FPS}s")
        if self.player.phoenix: buffs.append("FENIKS")
        for bi,btxt in enumerate(buffs):
            self.screen.blit(self.small.render(btxt,True,GOLD),(10,SH-50-bi*18))

        tip=self.small.render("WASD:Hareket | SolTik:Ates | Shift:Dash | ESC:Menu | F11:TamEkran",True,(120,120,120))
        self.screen.blit(tip,(10,SH-18))
        mx,my=mp
        col_c=GOLD if self.player.god_mode else WHITE
        pygame.draw.circle(self.screen,col_c,(mx,my),11,2)
        pygame.draw.line(self.screen,col_c,(mx-16,my),(mx-5,my),2)
        pygame.draw.line(self.screen,col_c,(mx+5,my),(mx+16,my),2)
        pygame.draw.line(self.screen,col_c,(mx,my-16),(mx,my-5),2)
        pygame.draw.line(self.screen,col_c,(mx,my+5),(mx,my+16),2)
        pygame.display.flip()

    def _open_shop(self):
        is_boss=self.level in BOSS_LEVELS
        self.score=self.shop.run(self.score,self.player,self.save,is_boss)
        self.save["games_played"]=self.save.get("games_played",0)
        self.level+=1; self._save_progress(); self._load_level(); self.state="playing"

    def _gameover_screen(self):
        self.save["total_score"]=self.save.get("total_score",0)+self.score
        self.save["level"]=1; self.save["score"]=0; write_save(self.save,self.active_slot)
        clock=pygame.time.Clock()
        while True:
            self.screen.fill((8,8,12))
            t1=self.big.render("GAME OVER",True,RED)
            self.screen.blit(t1,t1.get_rect(centerx=SW//2,y=SH//2-160))
            t2=self.font.render(f"Skor: {self.score:,}   |   Seviye: {self.level}",True,YELLOW)
            self.screen.blit(t2,t2.get_rect(centerx=SW//2,y=SH//2-60))
            t3=self.font.render(f"Toplam Skor: {self.save['total_score']:,}",True,CYAN)
            self.screen.blit(t3,t3.get_rect(centerx=SW//2,y=SH//2-20))
            t4=self.small.render("R: Yeniden   M: Slot Menusu   ESC: Cikis",True,WHITE)
            self.screen.blit(t4,t4.get_rect(centerx=SW//2,y=SH//2+50))
            pygame.display.flip(); clock.tick(FPS)
            for ev in pygame.event.get():
                if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
                if ev.type==pygame.KEYDOWN:
                    if ev.key==pygame.K_r: self.save=load_save(self.active_slot); self._init_game(); return
                    if ev.key==pygame.K_m:
                        self.active_slot=self.slot_screen.run(); self.save=load_save(self.active_slot); self._init_game(); return
                    if ev.key==pygame.K_ESCAPE: pygame.quit(); sys.exit()

    def _win_screen(self):
        self._save_progress(); clock=pygame.time.Clock()
        while True:
            self.screen.fill((0,20,0))
            t1=self.big.render("KAZANDIN!",True,GOLD)
            self.screen.blit(t1,t1.get_rect(centerx=SW//2,y=SH//2-100))
            t2=self.font.render("M: Slot Menusu   Herhangi tus: Yeniden",True,WHITE)
            self.screen.blit(t2,t2.get_rect(centerx=SW//2,y=SH//2+20))
            pygame.display.flip(); clock.tick(FPS)
            for ev in pygame.event.get():
                if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
                if ev.type==pygame.KEYDOWN:
                    if ev.key==pygame.K_m:
                        self.active_slot=self.slot_screen.run(); self.save=load_save(self.active_slot)
                    self._init_game(); return

if __name__=="__main__":
    Game().run()