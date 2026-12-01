import math, random, json, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
W,H=1000,1400
CX=500

def cr(pts, n=10, closed=False):
    P=list(pts)
    if closed: P=[P[-1]]+P+[P[0],P[1]]
    else: P=[P[0]]+P+[P[-1]]
    out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for k in range(n):
            t=k/n; t2=t*t; t3=t2*t
            x=0.5*((2*p1[0])+(-p0[0]+p2[0])*t+(2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2+(-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y=0.5*((2*p1[1])+(-p0[1]+p2[1])*t+(2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2+(-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            out.append((x,y))
    out.append(P[-2] if not closed else P[2])
    return out
def mir(pts): return [(2*CX-x,y) for x,y in pts]

E=[]            # (name, depth, points)
def add(name, depth, pts): E.append((name, depth, [(round(x,1),round(y,1)) for x,y in pts]))

# ---------------- face ----------------
face_r=[(500,214),(560,220),(606,248),(631,300),(640,360),(634,425),(618,485),(592,540),(556,584),(522,610),(500,616)]
face_curve=cr(face_r,10)
face_full=face_curve+mir(face_curve)[::-1]
add("face",1.0,face_full)
def hw(y):
    best=None
    for (x0,y0),(x1,y1) in zip(face_curve,face_curve[1:]):
        if (y0<=y<=y1) or (y1<=y<=y0):
            if y1==y0: continue
            t=(y-y0)/(y1-y0); x=x0+(x1-x0)*t
            best=max(best or 0,x-CX)
    return best or 0
# scan contours (horizontal) and meridians (vertical) give the hologram its 3D look
for y in range(236,600,16):
    h=hw(y)
    if h<30: continue
    pts=[]
    for k in range(-10,11):
        u=k/10; x=CX+u*h*0.98
        bulge=14*(1-u*u)
        pts.append((x,y+bulge*0.0+ (1-u*u)*7*(1 if y>400 else 0.4)))
    add("scan",1.0,pts)
for k in range(-5,6):
    if k==0: pass
    u=k/5.6
    pts=[]
    for y in range(226,612,14):
        h=hw(y)
        if h<20: continue
        pts.append((CX+u*h*0.97,y))
    if len(pts)>3: add("meridian",1.0,pts)

# ---------------- hair (behind and around the face) ----------------
hair_r=[(500,168),(585,176),(660,214),(704,280),(722,360),(724,440),(716,520),(728,610),(752,700),(770,790),(768,870)]
hc=cr(hair_r,10); add("hair_out",0.25,hc+mir(hc)[::-1])
inner_r=[(500,196),(572,206),(622,238),(646,290),(652,350),(650,420)]
ic=cr(inner_r,10); add("hair_in",0.5,ic+mir(ic)[::-1])
random.seed(7)
for i in range(11):
    t=i/10
    sx=CX+ (t-0.0)*118
    sy=206+ (t*30)
    ex=CX+ 205+ (t*60)
    pts=[(CX+4,196),(sx,sy+10),(CX+ 150+ t*50, 300+ t*40),(ex+ t*12,430+ t*60),(ex+ 10+ t*16, 560+ t*70),(ex+ 24+ t*10,700+ t*60),(ex+ 20+ t*6,800+ t*50)]
    c=cr(pts,8); add("strand",0.3,c); add("strand",0.3,mir(c))
# parting highlight
add("part",0.6,[(500,170),(497,196),(494,214)])

# ---------------- neck, shoulders, bust ----------------
neck_r=cr([(548,586),(542,640),(538,700),(542,745)],8)
add("neck",0.7,neck_r); add("neck",0.7,mir(neck_r))
sh_r=cr([(542,745),(600,762),(690,782),(780,818),(850,880),(890,960),(906,1060),(910,1200),(912,1340)],10)
add("shoulder",0.45,sh_r); add("shoulder",0.45,mir(sh_r))
collar_r=cr([(470,752),(520,792),(560,830),(610,868),(662,890)],8)
add("collar",0.6,cr([(540,752),(580,790),(640,820),(720,840)],8)); add("collar",0.6,mir(cr([(540,752),(580,790),(640,820),(720,840)],8)))
neckline=cr([(430,820),(470,880),(500,900),(530,880),(570,820)],8); add("neckline",0.8,neckline)
for yy in range(790,1330,24):
    # chest contours: curved cross-sections of the body
    half=170+ (yy-790)*0.45
    half=min(half,420)
    pts=[]
    for k in range(-10,11):
        u=k/10
        pts.append((CX+u*half, yy+ (1-u*u)*12))
    add("body",0.6,pts)
for k in range(-4,5):
    pts=[]
    for yy in range(800,1340,30):
        half=170+(yy-790)*0.45
        half=min(half,420)
        pts.append((CX+(k/4.3)*half,yy))
    add("bodyv",0.6,pts)

# ---------------- eyes, brows, nose, lips (open/closed pairs) ----------------
eye_y=398
def eye(sign):
    f=(lambda p:p) if sign>0 else mir
    inner=(534,eye_y+3); outer=(626,eye_y-4)
    upper_open=[inner,(558,eye_y-18),(588,eye_y-27),(614,eye_y-20),outer]
    lower=[inner,(560,eye_y+13),(590,eye_y+17),(612,eye_y+7),outer]
    upper_closed=[inner,(558,eye_y+4),(588,eye_y+9),(614,eye_y+4),outer]
    return f(cr(upper_open,8)), f(cr(lower,8)), f(cr(upper_closed,8))
for s,tag in ((1,"R"),(-1,"L")):
    uo,lo,uc=eye(s)
    add("lid_up_open_"+tag,1.0,uo); add("lid_low_"+tag,1.0,lo); add("lid_up_closed_"+tag,1.0,uc)
    # lashes on the upper lid
    lash=[]
    for i in range(3,len(uo)-6,5):
        x,y=uo[i]; dx=(x-CX)*0.07; lash.append([(x,y),(x+dx,y-8)])
    for l in lash: add("lash_"+tag,1.0,l)
    brow=cr([(528,350),(560,336),(598,331),(634,342)],8); brow= brow if s>0 else mir(brow)
    add("brow",1.0,brow)
    add("iris_center_"+tag,1.0,[((586 if s>0 else 2*CX-586),eye_y-4)])
add("nose",1.0,cr([(516,404),(512,446),(508,472),(520,490),(540,494)],8))
add("nose",1.0,mir(cr([(516,404),(512,446),(508,472),(520,490),(540,494)],8)))
add("nostril",1.0,cr([(522,496),(530,500),(540,497)],6)); add("nostril",1.0,mir(cr([(522,496),(530,500),(540,497)],6)))
# lips: upper, lower closed/open, mouth line closed/open  (same point counts so they can blend)
upper=cr([(452,550),(478,540),(500,531),(522,540),(548,550)],8)
upper=cr([(450,552),(476,538),(500,530),(524,538),(550,552)],8)
mouth_closed=cr([(450,552),(478,556),(500,558),(522,556),(550,552)],8)
mouth_open=cr([(450,552),(478,560),(500,562),(522,560),(550,552)],8)
lower_closed=cr([(450,552),(478,574),(500,580),(522,574),(550,552)],8)
lower_open=cr([(450,552),(478,598),(500,610),(522,598),(550,552)],8)
add("lip_up",1.0,upper); add("mouth_closed",1.0,mouth_closed); add("mouth_open",1.0,mouth_open)
add("lip_low_closed",1.0,lower_closed); add("lip_low_open",1.0,lower_open)
# cheek highlights and chin
add("cheek",1.0,cr([(560,470),(590,490),(612,480)],6)); add("cheek",1.0,mir(cr([(560,470),(590,490),(612,480)],6)))
add("chin",1.0,cr([(486,600),(500,606),(514,600)],6))
# earrings
add("earring",0.7,[(648,468),(650,486)]); add("earring",0.7,[(352,468),(350,486)])
json.dump(E,open('/home/claude/rose_geometry.json','w'))
print(len(E),"curves")

# ---------------- preview render ----------------
def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
VIOLET=(139,92,246); BLUE=(58,160,255); PINK=(255,111,181)
def col(y):
    if y<420: return lerp(VIOLET,BLUE,max(0,(y-160)/260))
    if y<900: return lerp(BLUE,BLUE,0)
    return lerp(BLUE,PINK,min(1,(y-900)/420))
def render(mouth=0.0, blink=0.0, yaw=0.0, path='/home/claude/rose_preview.png'):
    S=0.7
    base=Image.new('RGB',(int(W*S),int(H*S)),(4,5,18))
    glow=Image.new('RGB',base.size,(0,0,0)); g=ImageDraw.Draw(glow)
    names={n:(d,p) for n,d,p in E}
    def line(pts,depth,color,width,alpha=1.0):
        pts2=[((x+yaw*34*max(0,1-((x-CX)/170)**2)*depth)*S,y*S) for x,y in pts]
        c=tuple(int(v*alpha) for v in color)
        g.line(pts2,fill=c,width=width)
    for n,d,p in E:
        if n.startswith(('iris_center','lid_up_closed','mouth_open','lip_low_open','mouth_closed','lip_low_closed','lid_up_open')): continue
        cy_=sum(y for _,y in p)/len(p); c=col(cy_)
        a={'scan':0.35,'meridian':0.3,'strand':0.55,'hair_out':0.9,'hair_in':0.6,'body':0.28,'bodyv':0.22,'face':1.0}.get(n,0.9)
        line(p,d,c,2 if n in('face','hair_out','shoulder','neck') else 1,a)
    # blend lids / lips
    def blend(a,b,t): return [(x0+(x1-x0)*t,y0+(y1-y0)*t) for (x0,y0),(x1,y1) in zip(a,b)]
    for tag in "RL":
        up=blend(names["lid_up_open_"+tag][1],names["lid_up_closed_"+tag][1],blink)
        line(up,1.0,(180,215,255),2)
        ic=names["iris_center_"+tag][1][0]
        r=13
        if blink<0.6:
            g.ellipse([(ic[0]+yaw*30-r)*S,(ic[1]-r)*S,(ic[0]+yaw*30+r)*S,(ic[1]+r)*S],outline=(120,200,255),width=2)
            g.ellipse([(ic[0]+yaw*30-5)*S,(ic[1]-5)*S,(ic[0]+yaw*30+5)*S,(ic[1]+5)*S],fill=(230,245,255))
    lowl=blend(names["lip_low_closed"][1],names["lip_low_open"][1],mouth)
    mline=blend(names["mouth_closed"][1],names["mouth_open"][1],mouth)
    line(names["lip_up"][1],1.0,PINK,2); line(lowl,1.0,PINK,2); line(mline,1.0,(255,170,215),1)
    if mouth>0.15:
        pts=names["lip_up"][1]+lowl[::-1]
        g.polygon([((x+yaw*34*max(0,1-((x-CX)/170)**2))*S,y*S) for x,y in mline+lowl[::-1]],fill=(30,6,40))
    # particles
    random.seed(3)
    for _ in range(160):
        x=random.gauss(CX,230); y=random.gauss(520,330)
        g.ellipse([x*S-1,y*S-1,x*S+1,y*S+1],fill=lerp(BLUE,PINK,random.random()))
    blur=glow.filter(ImageFilter.GaussianBlur(6))
    img=ImageChops.add(ImageChops.add(base,glow),blur)
    d=ImageDraw.Draw(img)
    # platform
    for k in range(4):
        rx=(300-k*55)*S; ry=rx*0.16
        d.ellipse([CX*S-rx,1330*S-ry,CX*S+rx,1330*S+ry],outline=lerp(VIOLET,BLUE,k/3),width=2)
    img.save(path)
if len(sys.argv)>1 and sys.argv[1]=="all":
    render(0,0,0,'/home/claude/rose_preview.png'); render(0.8,0,0.5,'/home/claude/rose_preview2.png')
else:
    render(0,0,0,'/home/claude/rose_preview.png')
