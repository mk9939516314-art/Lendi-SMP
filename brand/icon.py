from PIL import Image, ImageDraw, ImageFilter
import math
S=512
img=Image.new("RGB",(S,S))
px=img.load()
for y in range(S):
    for x in range(S):
        d=math.hypot(x-S/2,y-S*0.45)/(S*0.75)
        t=min(1,d)
        px[x,y]=(int(60*(1-t)+10*t),int(8*(1-t)+4*t),int(24*(1-t)+16*t))
# glow layer
glow=Image.new("RGB",(S,S),(0,0,0)); g=ImageDraw.Draw(glow)
def hexa(cx,cy,r,rot=30):
    return [(cx+r*math.cos(math.radians(rot+60*i)),cy+r*math.sin(math.radians(rot+60*i))) for i in range(6)]
g.polygon(hexa(256,256,200),outline=(255,70,70),width=26)
glow=glow.filter(ImageFilter.GaussianBlur(22))
from PIL import ImageChops
img=ImageChops.add(img,glow)
d=ImageDraw.Draw(img)
# gold gradient hexagon frame
frame=Image.new("RGB",(S,S)); fp=frame.load()
for y in range(S):
    for x in range(S):
        t=(x+y)/(2*S); fp[x,y]=(int(255*(1-t)+200*t),int(214*(1-t)+120*t),int(110*(1-t)+30*t))
mask=Image.new("L",(S,S),0); m=ImageDraw.Draw(mask)
m.polygon(hexa(256,256,205),fill=255); m.polygon(hexa(256,256,183),fill=0)
img.paste(frame,(0,0),mask)
# inner hex fill
inner=Image.new("L",(S,S),0); ImageDraw.Draw(inner).polygon(hexa(256,256,176),fill=255)
dark=Image.new("RGB",(S,S),(22,6,20)); img.paste(dark,(0,0),inner.point(lambda v:v*0.55))
# letter L with ruby gradient + crown peaks
L=Image.new("L",(S,S),0); l=ImageDraw.Draw(L)
l.polygon([(168,130),(238,130),(238,320),(366,320),(366,382),(168,382)],fill=255)
# diamond accent top right
l.polygon([(330,150),(372,196),(330,242),(288,196)],fill=255)
rub=Image.new("RGB",(S,S)); rp=rub.load()
for y in range(S):
    for x in range(S):
        t=y/S; rp[x,y]=(int(255*(1-t)+190*t),int(90*(1-t)+20*t),int(90*(1-t)+50*t))
sh=L.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.6))
img.paste(Image.new("RGB",(S,S),(0,0,0)),(8,10),sh)
img.paste(rub,(0,0),L)
# highlight edge
edge=ImageChops.subtract(L,L.filter(ImageFilter.MinFilter(9)))
img.paste(Image.new("RGB",(S,S),(255,225,170)),(0,0),edge.point(lambda v:int(v*0.8)))
# sparkles
for (cx,cy,r) in [(120,120,16),(400,380,12),(410,120,9)]:
    d.polygon([(cx,cy-r*2),(cx+r*0.4,cy-r*0.4),(cx+r*2,cy),(cx+r*0.4,cy+r*0.4),(cx,cy+r*2),(cx-r*0.4,cy+r*0.4),(cx-r*2,cy),(cx-r*0.4,cy-r*0.4)],fill=(255,240,200))
img.resize((64,64),Image.LANCZOS).save("brand/server-icon.png")
img.resize((256,256),Image.LANCZOS).save("brand/preview.png")
