import zipfile, random, json, collections
import numpy as np, maps
random.seed(7)
AIR = {"minecraft:air","minecraft:cave_air","minecraft:void_air","minecraft:structure_void","minecraft:barrier","minecraft:light"}
BAD = ("slab","stairs","fence","wall","leaves","glass_pane","ice","trapdoor","carpet","snow","water","lava","vine","cobweb","web","button","pressure","rail","torch","lantern","chain","bars","door","sign","banner","head","skull","flower","grass","fern","bush","sapling","mushroom","cactus","campfire","magma","bed","cauldron","chest","barrel","anvil","scaffolding","pane","kelp","seagrass","coral","moss_carpet","azalea","dripleaf","hopper","composter","lectern","bell","lever","tripwire","redstone","comparator","repeater","pot","candle","fire","portal","end_rod","amethyst","bamboo","vine","powder","slime","honey","soul_sand","mud","sculk")
def analyze(a, pal, name, ox, oy, oz, want):
    H,L,W = a.shape
    names = [ (pal[int(i)] if not isinstance(pal,dict) else pal[int(i)]).split("[")[0] for i in range(len(pal))] if not isinstance(pal,dict) else {k:v.split("[")[0] for k,v in pal.items()}
    get = (lambda i: names[int(i)])
    top = np.full((L,W),-1,dtype=int); top2 = np.full((L,W),-1,dtype=int); ok = np.zeros((L,W),dtype=bool)
    for z in range(L):
        for x in range(W):
            col = a[:,z,x]
            t2=-1; t=-1
            for y in range(H-1,-1,-1):
                n=get(col[y])
                if n in AIR: continue
                if t2<0: t2=y
                if "leaves" in n: continue
                t=y; break
            top[z,x]=t; top2[z,x]=t2
            if t>=0 and t==t2:
                n=get(col[t])
                ok[z,x] = not any(b in n for b in BAD)
    # flat 3x3 same height & ok
    good = np.zeros_like(ok)
    for z in range(3,L-3):
        for x in range(3,W-3):
            if not ok[z,x]: continue
            t=top[z,x]; s=True
            for dz in (-1,0,1):
                for dx in (-1,0,1):
                    if top[z+dz,x+dx]!=t or not ok[z+dz,x+dx]: s=False;break
                if not s:break
            good[z,x]=s
    # connected components over 'ok' cells with step<=1
    comp = -np.ones((L,W),dtype=int); cid=0; sizes=[]
    for z in range(L):
        for x in range(W):
            if ok[z,x] and comp[z,x]<0:
                q=collections.deque([(z,x)]); comp[z,x]=cid; n=0
                while q:
                    cz,cx=q.popleft(); n+=1
                    for dz,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                        nz,nx=cz+dz,cx+dx
                        if 0<=nz<L and 0<=nx<W and ok[nz,nx] and comp[nz,nx]<0 and abs(top[nz,nx]-top[cz,cx])<=1:
                            comp[nz,nx]=cid; q.append((nz,nx))
                sizes.append(n); cid+=1
    order = sorted(range(cid), key=lambda i:-sizes[i])
    print(name, "shape",a.shape,"components",[sizes[i] for i in order[:6]])
    arenas=[]
    for ci in order[:3]:
        cells=[(z,x) for z in range(L) for x in range(W) if good[z,x] and comp[z,x]==ci]
        if len(cells)<200: continue
        tries=0
        while len([r for r in arenas if r["comp"]==ci])<want and tries<4000:
            tries+=1
            A=random.choice(cells); B=random.choice(cells)
            d=((A[0]-B[0])**2+(A[1]-B[1])**2)**.5
            if not (28<=d<=60) or abs(top[A]-top[B])>8: continue
            # not too close to previous spawns
            if any(abs(A[1]-r["a"][0])+abs(A[0]-r["a"][2])<12 for r in arenas): continue
            import math
            def P(c): return [ox+c[1]+.5, oy+int(top[c])+1.0, oz+c[0]+.5]
            ya=math.degrees(math.atan2(-(B[1]-A[1]),(B[0]-A[0]))) 
            arenas.append({"comp":ci,"a":P(A),"b":P(B),"yawa":round((math.degrees(math.atan2(-(B[1]-A[1]),(B[0]-A[0])))),1),"yawb":round((math.degrees(math.atan2(-(A[1]-B[1]),(A[0]-B[0])))),1)})
    return arenas, (comp,top,sizes,order,good,ox,oy,oz)
out={"world":"duels","arenas":[],"practice":[]}
a,p = maps.sponge("assets/arena.schem")
ar,info = analyze(a,p,"bundle",0,64,0,3)
zf=zipfile.ZipFile("assets/ffa.zip"); open("/tmp/ffa.litematic","wb").write(zf.read([n for n in zf.namelist() if n.endswith(".litematic")][0]))
arr,pal,pos = next(iter(maps.litematic("/tmp/ffa.litematic")))
ar2,info2 = analyze(arr,pal,"nature",400,64,0,3)
for i,r in enumerate(ar): out["arenas"].append({"name":f"bundle{i+1}",**{k:r[k] for k in ("a","b","yawa","yawb")}})
for i,r in enumerate(ar2): out["arenas"].append({"name":f"nature{i+1}",**{k:r[k] for k in ("a","b","yawa","yawb")}})
# practice: bot spots near each arena A
for r in out["arenas"]: out["practice"].append({"name":r["name"],"player":r["a"],"yaw":r["yawa"],"bots":[[r["b"][0]+dx,r["b"][1],r["b"][2]+dz] for dx,dz in ((0,0),(3,0),(-3,0),(0,3),(0,-3))]})
json.dump(out,open("duel-arenas.json","w"),indent=1)
print(json.dumps(out)[:1500])
