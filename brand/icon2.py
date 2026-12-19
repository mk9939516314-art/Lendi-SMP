from PIL import Image, ImageDraw, ImageFilter, ImageChops
import math, os
S=512; N=8
def hexa(cx,cy,r,rot=30): return [(cx+r*math.cos(math.radians(rot+60*i)),cy+r*math.sin(math.radians(rot+60*i))) for i in range(6)]
def grad(size,c1,c2,diag=True):
    im=Image.new("RGB",size); p=im.load()
    for y in range(size[1]):
        for x in range(size[0]):
            t=((x+y)/(size[0]+size[1])) if diag else y/size[1]
            p[x,y]=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3))
    return im
def rr_mask(inset,rad,fill=255,base=None):
    m=base or Image.new("L",(S,S),0); ImageDraw.Draw(m).rounded_rectangle([inset,inset,S-inset,S-inset],rad,fill=fill); return m
GOLD=grad((S,S),(255,236,160),(190,110,25)); GOLD2=grad((S,S),(120,60,10),(255,214,110))
RUBY=grad((S,S),(255,120,120),(170,10,40),diag=False)
L=Image.new("L",(S,S),0); ld=ImageDraw.Draw(L)
ld.polygon([(160,118),(244,118),(244,314),(372,314),(372,394),(160,394)],fill=255)
ld.polygon([(340,128),(392,186),(340,244),(288,186)],fill=255)
def frame(k):
    t=k/N; pulse=0.55+0.45*math.sin(2*math.pi*t)
    img=Image.new("RGB",(S,S))
    bg=Image.new("RGB",(S,S)); px=bg.load()
    for y in range(S):
        for x in range(S):
            d=min(1,math.hypot(x-S/2,y-S*0.45)/(S*0.72)); px[x,y]=(int(70*(1-d)+8*d),int(10*(1-d)+3*d),int(34*(1-d)+14*d))
    img=bg
    # glow
    gl=Image.new("RGB",(S,S)); ImageDraw.Draw(gl).polygon(hexa(256,256,206),outline=(int(255*pulse),int(60*pulse),int(60*pulse)),width=34)
    img=ImageChops.add(img,gl.filter(ImageFilter.GaussianBlur(26)))
    # outer rounded square outline (premium border)
    om=rr_mask(6,70); im2=rr_mask(26,56,0,om.copy()) if False else None
    outer=Image.new("L",(S,S),0); ImageDraw.Draw(outer).rounded_rectangle([6,6,S-6,S-6],74,outline=255,width=22)
    img.paste(GOLD,(0,0),outer)
    inner=Image.new("L",(S,S),0); ImageDraw.Draw(inner).rounded_rectangle([34,34,S-34,S-34],54,outline=255,width=6)
    img.paste(GOLD2,(0,0),inner)
    # double hex frame
    for r1,r2,src in ((214,190,GOLD),(180,170,GOLD2)):
        m=Image.new("L",(S,S),0); d=ImageDraw.Draw(m); d.polygon(hexa(256,256,r1),fill=255); d.polygon(hexa(256,256,r2),fill=0); img.paste(src,(0,0),m)
    fill=Image.new("L",(S,S),0); ImageDraw.Draw(fill).polygon(hexa(256,256,168),fill=255)
    img.paste(Image.new("RGB",(S,S),(26,6,24)),(0,0),fill.point(lambda v:int(v*0.7)))
    # L: shadow, ruby, gold outline, highlight
    sh=L.filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(v*0.7)); img.paste(Image.new("RGB",(S,S)),(10,14),sh)
    big=L.filter(ImageFilter.MaxFilter(15)); ol=ImageChops.subtract(big,L)
    img.paste(GOLD,(0,0),ol)
    img.paste(RUBY,(0,0),L)
    facet=Image.new("L",(S,S),0); fd=ImageDraw.Draw(facet); fd.polygon([(160,118),(244,118),(200,260),(160,394)],fill=70); fd.polygon([(244,314),(372,314),(372,394),(200,394)],fill=60)
    img.paste(Image.new("RGB",(S,S),(255,255,255)),(0,0),ImageChops.multiply(facet,L))
    hl=ImageChops.subtract(L,L.filter(ImageFilter.MinFilter(11))); img.paste(Image.new("RGB",(S,S),(255,235,190)),(0,0),hl.point(lambda v:int(v*0.75)))
    # sparkles move with t
    d=ImageDraw.Draw(img)
    for i,(cx,cy,r) in enumerate([(110,128,15),(404,392,12),(414,118,10),(120,396,9)]):
        a=(math.sin(2*math.pi*(t+i*0.25))+1)/2; rr=r*(0.4+1.4*a)
        c=(255,int(225+30*a),int(170+60*a))
        d.polygon([(cx,cy-rr*2),(cx+rr*.35,cy-rr*.35),(cx+rr*2,cy),(cx+rr*.35,cy+rr*.35),(cx,cy+rr*2),(cx-rr*.35,cy+rr*.35),(cx-rr*2,cy),(cx-rr*.35,cy-rr*.35)],fill=c)
    # shine sweep across L
    sx=int(120+280*t); sw=Image.new("L",(S,S),0); ImageDraw.Draw(sw).polygon([(sx,100),(sx+40,100),(sx-30,420),(sx-70,420)],fill=110)
    img.paste(Image.new("RGB",(S,S),(255,255,255)),(0,0),ImageChops.multiply(sw.filter(ImageFilter.GaussianBlur(6)),L))
    return img
os.makedirs("brand/frames",exist_ok=True)
for k in range(N): frame(k).resize((64,64),Image.LANCZOS).save(f"brand/frames/f{k}.png")
frame(0).resize((64,64),Image.LANCZOS).save("brand/server-icon.png")
f=frame(3); f.resize((320,320),Image.LANCZOS).save("brand/preview.png")
