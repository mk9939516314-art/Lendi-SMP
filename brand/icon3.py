from PIL import Image, ImageDraw, ImageFilter, ImageChops
import math, os
S=1024; N=8
def lin(c1,c2,ang):
    im=Image.new("RGB",(S,S)); p=im.load(); a=math.radians(ang); dx,dy=math.cos(a),math.sin(a)
    for y in range(S):
        for x in range(S):
            t=((x-S/2)*dx+(y-S/2)*dy)/S+0.5; t=max(0,min(1,t)); p[x,y]=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3))
    return im
BG=lin((22,24,34),(8,9,14),90)
# L mark: bold geometric L with a diagonal cut on the top-right of the stem and a small notch
def Lmask(off=0):
    m=Image.new("L",(S,S),0); d=ImageDraw.Draw(m)
    d.polygon([(300,190),(470,190),(470,610),(760,610),(760,800),(300,800)],fill=255)
    return m
LM=Lmask()
ACC=lin((255,86,86),(255,160,60),60)
def frame(k):
    t=k/N
    img=BG.copy()
    # soft glow behind mark
    g=LM.filter(ImageFilter.GaussianBlur(60)).point(lambda v:int(v*0.35))
    img.paste(Image.new("RGB",(S,S),(255,90,60)),(0,0),g)
    img.paste(ACC,(0,0),LM)
    # subtle shine sweep
    sx=int(-200+1400*t); sw=Image.new("L",(S,S),0); ImageDraw.Draw(sw).polygon([(sx,0),(sx+90,0),(sx-120,S),(sx-210,S)],fill=70)
    img.paste(Image.new("RGB",(S,S),(255,255,255)),(0,0),ImageChops.multiply(sw.filter(ImageFilter.GaussianBlur(14)),LM))
    # accent dot (square) top-right of stem for identity
    d=ImageDraw.Draw(img); d.rounded_rectangle([560,190,700,330],22,fill=(255,255,255))
    # thin outer outline
    o=Image.new("L",(S,S),0); ImageDraw.Draw(o).rounded_rectangle([14,14,S-14,S-14],190,outline=255,width=14)
    img.paste(lin((255,120,80),(120,40,40),90),(0,0),o.point(lambda v:int(v*0.9)))
    # round corners (transparent look: dark outside is fine, server icons are square) -> keep square bg
    return img
os.makedirs("brand/frames",exist_ok=True)
for k in range(N): frame(k).resize((64,64),Image.LANCZOS).save(f"brand/frames/f{k}.png")
frame(0).resize((64,64),Image.LANCZOS).save("brand/server-icon.png")
frame(3).resize((300,300),Image.LANCZOS).save("brand/preview.png")
