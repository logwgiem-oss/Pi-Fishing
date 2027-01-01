#!/usr/bin/env python3
"""Pi Fishing — native Pygame edition for Raspberry Pi OS."""
import json, random, time, traceback
from pathlib import Path
import pygame

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
SAVE_FILE = Path.home() / ".local" / "share" / "pi-fishing" / "saves.json"
pygame.init()
pygame.display.set_caption("Pi Fishing")
info = pygame.display.Info()
# Open a normal window with margins rather than taking over the display.
# On small touchscreens, keep the window inside the reported screen bounds.
desktop_w = info.current_w if info.current_w and info.current_w > 0 else 640
desktop_h = info.current_h if info.current_h and info.current_h > 0 else 400
# Keep the game compact on small touchscreens; never exceed this size.
W = min(480, max(320, desktop_w - 60))
H = min(320, max(240, desktop_h - 80))
try:
    screen = pygame.display.set_mode((W, H))
except pygame.error:
    W, H = 400, 260
    screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
FONT = pygame.font.Font(None, max(22, min(34, W // 28)))
SMALL = pygame.font.Font(None, max(18, min(26, W // 36)))
BIG = pygame.font.Font(None, max(42, min(72, W // 13)))
WHITE=(250,247,224); NAVY=(15,43,58); PANEL=(25,64,78); GOLD=(247,194,83); GREEN=(73,181,113); DARK=(9,29,41)
def load(name):
    try:
        im=pygame.image.load(ASSETS/name).convert_alpha()
        return im
    except (pygame.error, FileNotFoundError):
        return None
def fit(im, size):
    if im is None: return None
    return pygame.transform.smoothscale(im, (max(1,int(size[0])), max(1,int(size[1]))))
IMAGES={n:load(n) for n in [
 "logo.png","scenery_cabin_shore.png","scenery_lighthouse.png","fishing_scene_01.png","fishing_scene_02.png","fishing_scene_03.png","fishing_scene_04.png","fishing_scene_05.png","fishing_scene_06.png","ui_bottom_menu.png","ui_location_panel.png","ui_player_panel.png","ui_catch_panel.png","player_idle_01.png",
 "player_idle_02.png","player_idle_03.png","player_cast.png","player_reel.png","player_walk_01.png","player_walk_02.png","player_walk_03.png","boat_rowboat.png","boat_motorboat_red.png","bobber_red.png",
 "boat_motorboat_blue.png","boat_explorer.png","rod_beginner.png","tackle_box.png",
 "landing_net.png","bait_jar.png","bobber_red_white.png","fish_blue.png",
 "fish_perch_orange.png","fish_trout.png","fish_pike.png","fish_golden_carp.png",
 "fish_marlin.png","fish_tilapia.png","fish_bass_green.png","fish_catfish.png",
 "fish_salmon.png","fish_koi.png","fish_gray_fish.png"]}
FISH=[
 ("Minnow",5,28,"fish_blue.png"),("Perch",9,22,"fish_perch_orange.png"),
 ("Trout",15,17,"fish_trout.png"),("Pike",24,9,"fish_pike.png"),
 ("Golden Carp",35,2.5,"fish_golden_carp.png"),("Moonfish",70,.5,"fish_marlin.png"),
 ("Bluegill",8,9,"fish_tilapia.png"),("Bass",18,7,"fish_bass_green.png"),
 ("Catfish",21,5,"fish_catfish.png"),("Salmon",28,4,"fish_salmon.png"),
 ("Koi",42,1.5,"fish_koi.png"),("Sturgeon",55,.5,"fish_gray_fish.png")]
BOATS=[("Shore fishing",0,0),("Rowboat",40,1),("Motorboat",140,2),("Explorer",350,3)]
PLACES=[("Willow Shore",0,["Minnow","Perch","Trout","Bluegill"]),
 ("Reed Cove",1,["Minnow","Perch","Trout","Pike","Bass","Catfish"]),
 ("Open Lake",2,["Perch","Trout","Pike","Golden Carp","Salmon","Sturgeon"]),
 ("Moonlit Bay",3,["Trout","Golden Carp","Moonfish","Koi","Sturgeon"])]
def read_saves():
    try:
        data = json.loads(SAVE_FILE.read_text())
        if not isinstance(data, dict):
            return {}
        # Ignore damaged or incomplete save entries instead of crashing the menu.
        clean = {}
        for key, value in data.items():
            if not isinstance(value, dict):
                continue
            boat = value.get("boat", 0)
            location = value.get("location", 0)
            coins = value.get("coins", 0)
            fish = value.get("fish", [])
            if not isinstance(boat, int) or not 0 <= boat < len(BOATS):
                boat = 0
            if not isinstance(location, int) or not 0 <= location < len(PLACES):
                location = 0
            if not isinstance(coins, (int, float)) or isinstance(coins, bool):
                coins = 0
            if not isinstance(fish, list):
                fish = []
            clean[str(key)] = {
                "name": value.get("name") if isinstance(value.get("name"), str) else "Fishing Trip",
                "coins": coins,
                "fish": [item for item in fish if isinstance(item, str)],
                "boat": boat,
                "location": location,
                "updated": value.get("updated", 0) if isinstance(value.get("updated", 0), (int, float)) else 0
            }
        return clean
    except (OSError, ValueError, TypeError):
        return {}
def write_saves():
    SAVE_FILE.parent.mkdir(parents=True,exist_ok=True)
    SAVE_FILE.write_text(json.dumps(saves,indent=2))
saves=read_saves()
state=None
scene="menu"
status="Welcome to Pi Fishing!"
bite_at=0
bite=False
anim="idle"
modal=None
hitboxes=[]
def txt(s,x,y,font=FONT,color=WHITE,center=False):
    surf=font.render(str(s),True,color); r=surf.get_rect()
    if center:r.center=(int(x),int(y))
    else:r.topleft=(int(x),int(y))
    screen.blit(surf,r)
def panel(rect,fill=PANEL,border=(77,133,143),radius=14):
    # Pygame drawing APIs expect integer pixel rectangles. Many layout
    # calculations below use percentages, so convert them consistently.
    r = pygame.Rect(*(int(round(v)) for v in rect))
    pygame.draw.rect(screen,fill,r)
    pygame.draw.rect(screen,border,r,3)
def button(label,rect,action,enabled=True):
    r=pygame.Rect(*(int(round(v)) for v in rect)); col=GREEN if enabled else (90,105,105)
    pygame.draw.rect(screen,col,r)
    pygame.draw.rect(screen,(31,91,72) if enabled else (60,75,75),r,3)
    txt(label,r.centerx,r.centery,FONT,NAVY,True)
    hitboxes.append((r,action,enabled))
def draw_image(name,rect):
    im=IMAGES.get(name)
    if im:
        x, y, w, h = (int(round(v)) for v in rect)
        screen.blit(fit(im,(w,h)),(x,y))
def start_game(name="My Fishing Trip"):
    global state,scene,status
    sid=str(int(time.time()*1000))
    state={"name":name,"coins":0,"fish":[],"boat":0,"location":0,"updated":time.time()}
    saves[sid]=state.copy(); state["id"]=sid
    try:
        write_saves()
    except OSError as exc:
        status = "Save unavailable: " + str(exc)
    scene="game";status="Welcome, "+name+"! Cast your line to catch your first fish."
def save():
    if state:
        state["updated"]=time.time(); saves[state["id"]]=state.copy()
        try:
            write_saves()
        except OSError as exc:
            globals()["status"] = "Could not save: " + str(exc)
def cast():
    global bite_at,bite,anim,status
    if not state:return
    bite=False;bite_at=time.time()+random.uniform(2.2,6);anim="cast";status="Line in the water... wait for a bite!"
def reel():
    global bite,anim,status
    if not bite: status="No bite yet — wait for the bobber to move!";return
    allowed=PLACES[state["location"]][2]
    pool=[f for f in FISH if f[0] in allowed]
    caught=random.choices(pool,weights=[f[2] for f in pool])[0]
    state["fish"].append(caught[0]);state["coins"]+=caught[1]
    bite=False;anim="reel";status=f"Great catch: {caught[0]}! +{caught[1]} coins."
    save()
def draw_menu():
    screen.fill(NAVY)
    draw_image("logo.png",(W//2-min(W*.34,300),25,min(W*.68,600),min(H*.27,180)))
    txt("A LITTLE LAKE. A BIG ADVENTURE.",W//2,H*.30,SMALL,GOLD,True)
    panel((W*.12,H*.40,W*.76,H*.48))
    txt("SAVED ADVENTURES",W//2,H*.44,FONT,GOLD,True)
    ordered=sorted(saves.items(),key=lambda p: p[1].get("updated", 0) if isinstance(p[1].get("updated", 0), (int, float)) else 0,reverse=True)
    y=H*.49
    if not ordered: txt("No saved adventures yet. Start a new game!",W//2,y,SMALL,WHITE,True)
    else:
        for sid,s in ordered[:3]:
            txt(f"{s.get('name','Fishing Trip')}   •   {s.get('coins',0)} coins   •   {len(s.get('fish',[]))} fish",W//2,y,SMALL,WHITE,True);y+=28
            if y>H*.66:break
    bw=min(230,W*.27); gap=18; total=bw*3+gap*2; x=(W-total)/2
    menu_y = H - 68
    button("NEW GAME",(x,menu_y,bw,52),("new",None))
    if ordered: button("CONTINUE",(x+bw+gap,menu_y,bw,52),("load",ordered[0][0]))
    button("QUIT",(x+2*(bw+gap),menu_y,bw,52),("quit",None))
def draw_game():
    screen.fill((24,65,78))
    # Use the supplied illustrated fishing-scene artwork as the actual world.
    scene_art = ["fishing_scene_01.png","fishing_scene_02.png","fishing_scene_03.png","fishing_scene_04.png"][state["location"]]
    if IMAGES.get(scene_art):
        draw_image(scene_art,(0,0,W,H))
    else:
        draw_image("scenery_cabin_shore.png",(0,0,W,H))
    # Compact, separated HUD regions prevent labels colliding on 3.5-inch screens.
    panel((8,7,W-16,48),(12,39,54))
    button("MENU",(13,12,72,38),("menu",None))
    hud_font = pygame.font.Font(None, max(16, min(21, W // 24)))
    txt("COINS "+str(state["coins"]),96,25,hud_font,WHITE)
    txt("FISH "+str(len(state["fish"])),220,25,hud_font,WHITE)
    # The boat name is deliberately kept short so it never runs off the right edge.
    boat_labels=["SHORE","ROWBOAT","MOTOR","EXPLORER"]
    txt(boat_labels[state["boat"]],W-12,25,hud_font,GOLD,False)

    # Place the player prominently on the bank and the owned boat on the water.
    boat_names=["","boat_rowboat.png","boat_motorboat_blue.png","boat_explorer.png"]
    boat_name=boat_names[state["boat"]]
    if boat_name:
        draw_image(boat_name,(W*.57,H*.43,W*.34,H*.30))
    player_name={"idle":"player_idle_01.png","cast":"player_cast.png","reel":"player_reel.png"}.get(anim,"player_idle_01.png")
    draw_image(player_name,(W*.25,H*.30,W*.24,H*.43))
    if bite:
        draw_image("bobber_red.png",(W*.70,H*.62,24,30))
        pygame.draw.circle(screen,(255,65,61),(int(W*.72),int(H*.60)),8)
        txt("BITE!",W*.72,H*.55,SMALL,(255,245,130),True)
    bottom_y=H-112
    # Keep the action panel opaque enough for legibility while allowing the scene to show.
    panel((W*.025,bottom_y,W*.95,104),(12,39,54))
    txt(PLACES[state["location"]][0],W*.5,bottom_y+16,SMALL,GOLD,True)
    msg_font=pygame.font.Font(None,max(16,min(21,W//23)))
    shown_status=status if len(status)<43 else status[:40]+"..."
    txt(shown_status,W*.5,bottom_y+37,msg_font,WHITE,True)
    bw=min(104,(W-48)/4);gap=8;total=bw*4+gap*3;x=(W-total)/2
    button("CAST",(x,bottom_y+54,bw,40),("cast",None))
    button("REEL",(x+bw+gap,bottom_y+54,bw,40),("reel",None),bite)
    button("BOATS",(x+2*(bw+gap),bottom_y+54,bw,40),("shop",None))
    button("JOURNAL",(x+3*(bw+gap),bottom_y+54,bw,40),("journal",None))
def draw_modal():
    if not modal:return
    overlay=pygame.Surface((W,H),pygame.SRCALPHA);overlay.fill((0,0,0,170));screen.blit(overlay,(0,0))
    r=pygame.Rect(*(int(round(v)) for v in (W*.12,H*.14,W*.76,H*.70)));panel(r,(24,66,80))
    button("CLOSE",(r.right-125,r.top+14,105,42),("close",None))
    if modal=="new":
        txt("NEW ADVENTURE",W//2,r.top+85,BIG,GOLD,True)
        txt("Enter a name in the terminal? Use the default name for now.",W//2,r.top+150,SMALL,WHITE,True)
        button("START FISHING",(W//2-130,r.bottom-95,260,55),("start",None))
    elif modal=="shop":
        txt("BOAT SHOP",W//2,r.top+60,BIG,GOLD,True)
        for i,(name,cost,rank) in enumerate(BOATS):
            y=r.top+125+i*70
            owned=state["boat"]>=i
            button(f"{name} — "+("OWNED" if owned else f"{cost} coins"),(r.left+35,y,r.width-70,52),("buy",i),not owned and state["coins"]>=cost)
        txt("Unlock new waters with better boats.",W//2,r.bottom-35,SMALL,WHITE,True)
    elif modal=="journal":
        txt("FISH JOURNAL",W//2,r.top+55,BIG,GOLD,True)
        counts={n:state["fish"].count(n) for n,_,_,_ in FISH}
        cols=3; cellw=(r.width-50)//cols
        for i,(name,val,chance,img) in enumerate(FISH):
            x=r.left+20+(i%cols)*cellw;y=r.top+110+(i//cols)*85
            draw_image(img,(x,y,58,42))
            txt(name,x+62,y+2,SMALL,WHITE)
            txt(f"{counts[name]} caught • {val} coins",x+62,y+27,SMALL,GOLD)
def handle(action):
    global scene,modal,state,status
    kind,val=action
    if kind=="quit": pygame.quit();raise SystemExit
    if kind=="new":modal="new"
    elif kind=="start":start_game()
    elif kind=="load":
        state=saves.get(val)
        if state:
            state=state.copy();state["id"]=val
            state.setdefault("name", "Fishing Trip")
            state.setdefault("coins", 0)
            state.setdefault("fish", [])
            state.setdefault("boat", 0)
            state.setdefault("location", 0)
            scene="game";status="Welcome back, "+state["name"]+"!"
    elif kind=="menu": save();scene="menu";modal=None
    elif kind=="close":modal=None
    elif kind=="cast":cast()
    elif kind=="reel":reel()
    elif kind=="shop":modal="shop"
    elif kind=="journal":modal="journal"
    elif kind=="buy":
        i=val;cost=BOATS[i][1]
        if state["coins"]>=cost and state["boat"]<i:
            state["coins"]-=cost;state["boat"]=i;save();status=BOATS[i][0]+" unlocked!"
    if kind=="menu": scene="menu"
def main():
    global bite,anim,hitboxes
    running=True
    while running:
        hitboxes=[]
        if scene=="menu":draw_menu()
        elif scene=="game":draw_game()
        draw_modal()
        for event in pygame.event.get():
            if event.type==pygame.QUIT:running=False
            elif event.type==pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE,pygame.K_BACKSPACE):
                    if modal: globals()["modal"]=None
                    elif scene=="game":save();globals()["scene"]="menu"
                    else:running=False
                elif scene=="game" and event.key==pygame.K_SPACE:
                    if bite:reel()
                    else:cast()
                elif scene=="menu" and event.key in (pygame.K_RETURN,pygame.K_SPACE):start_game()
            elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                for rect,action,enabled in reversed(hitboxes):
                    if rect.collidepoint(event.pos) and enabled:
                        handle(action);break
        if scene=="game" and bite_at and not bite and time.time()>=bite_at:
            bite=True;anim="idle";globals()["status"]="A fish is biting! Reel in now!"
        pygame.display.flip();clock.tick(30)
    save();pygame.quit()
def show_crash_screen(error_text):
    """Keep the Pygame window open and show the real error instead of vanishing."""
    screen.fill((35, 12, 18))
    title_font = pygame.font.Font(None, 34)
    body_font = pygame.font.Font(None, 20)
    screen.blit(title_font.render("PI FISHING HIT AN ERROR", True, (255, 220, 120)), (18, 18))
    screen.blit(body_font.render("The game has stopped. The error is shown below:", True, WHITE), (18, 55))
    lines = error_text.strip().splitlines()
    # Always show the actual exception message first; it is the key diagnostic.
    final_line = lines[-1] if lines else "Unknown error"
    y = 86
    wrapped = [final_line[i:i+48] for i in range(0, len(final_line), 48)] or ["Unknown error"]
    for line in wrapped[:2]:
        screen.blit(body_font.render(line, True, (255, 190, 190)), (18, y))
        y += 18
    y += 8
    screen.blit(body_font.render("Traceback:", True, GOLD), (18, y))
    y += 22
    for line in lines[-8:-1]:
        parts = [line[i:i+48] for i in range(0, len(line), 48)] or [""]
        for part in parts:
            if y > H - 48:
                break
            screen.blit(body_font.render(part, True, (255, 190, 190)), (18, y))
            y += 18
        if y > H - 48:
            break
    screen.blit(body_font.render("Press any key or touch to close this error screen.", True, GOLD), (18, H - 28))
    pygame.display.flip()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                waiting = False
        pygame.time.wait(50)

if __name__=="__main__":
    try:
        main()
    except Exception:
        error_text = traceback.format_exc()
        try:
            print(error_text, flush=True)
            show_crash_screen(error_text)
        except Exception:
            print(traceback.format_exc(), flush=True)
    finally:
        pygame.quit()
